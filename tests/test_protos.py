"""tools/protos.py: the canonical-prototype pass for a unity build."""
from __future__ import annotations

import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("p3_protos", REPO / "tools" / "protos.py")
assert SPEC is not None and SPEC.loader is not None
protos = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(protos)


def run_tool(unit_text: str, part_text: str):
    """Run protos.py on a scratch unit/part pair; returns (unit_text, part_text, result)."""
    with tempfile.TemporaryDirectory() as d:
        unit = Path(d) / "unit.c"
        part = Path(d) / "p.c"
        unit.write_text(unit_text)
        part.write_text(part_text)
        result = subprocess.run([sys.executable, str(REPO / "tools" / "protos.py"),
                                 str(unit), str(part)], capture_output=True, text=True)
        return unit.read_text(), part.read_text(), result


class TokenizerTest(unittest.TestCase):
    def test_comments_strings_and_directives_do_not_split_items(self):
        src = (
            "/* a ; and a { in a comment */\n"
            "#define MAC(a, b) \\\n"
            "    do { f(a); } while (0)\n"
            "int a;\n"
            "int b;\n"
        )
        items = [protos.strip_trivia(i[2]) for i in protos.top_level_items(src) if i[3] == "stmt"]
        self.assertEqual([i.strip() for i in items], ["int a;", "int b;"])
        sig = [protos.definition_signature("u32 f(s32 x)\n{\n}\n")]
        self.assertEqual(sig, [("f", "u32 f(s32 x);")])

    def test_a_multi_line_define_never_counts_as_code(self):
        src = ("#define DEFAULTS { \\\n"
               "    1, 2, 3 \\\n"
               "}\n"
               "int a;\n")
        items = [i for i in protos.top_level_items(src)]
        self.assertEqual(len(items), 1)
        self.assertEqual(protos.strip_trivia(items[0][2]).strip(), "int a;")

    def test_crlf_macro_continuations_are_blanked(self):
        src = ("#define DEFAULTS { " + chr(92) + chr(13) + chr(10)
               + "    1, 2 " + chr(92) + chr(13) + chr(10)
               + "}" + chr(13) + chr(10)
               + "int a;" + chr(13) + chr(10))
        items = list(protos.top_level_items(src))
        self.assertEqual(len(items), 1)
        self.assertEqual(protos.strip_trivia(items[0][2]).strip(), "int a;")


class PlacementTest(unittest.TestCase):
    def test_block_goes_before_the_first_definition_not_after_the_includes(self):
        unit = (
            "#include \"a.h\"\n"
            "typedef u32 word;\n"
            "u32 first(void)\n{\n    return helper();\n}\n"
            "#include \"parts/p.c\"\n"
        )
        part = "u32 helper(void);\nu32 helper(void)\n{\n    return 1;\n}\n"
        text, _part, _run = run_tool(unit, part)
        block_at = text.index(protos.MARK)
        first_def = text.index("u32 first(void)\n{")
        self.assertLess(block_at, first_def, "the block must precede the first definition")
        self.assertIn("u32 helper(void);", text[block_at:first_def])
    def test_a_type_defined_in_a_part_is_declared_where_the_block_sits(self):
        """The real Fcl case: the definition lives in a part and names a type that part typedefs."""
        unit = '#include "a.h"\nu32 first(void)\n{\n    return helper(0);\n}\n'
        part = ('typedef struct FclWork FclWork;\n'
                'struct FclWork { u32 mode; };\n'
                'u32 helper(FclWork *work);\n'
                'u32 helper(FclWork *work)\n{\n    return work->mode;\n}\n')
        text, _part, run = run_tool(unit, part)
        if run.returncode != 0:
            # refusing is the other correct outcome: the tool must never write a block whose types
            # are not declared where it sits
            self.assertIn("FclWork", run.stderr)
            return
        block_at = text.index(protos.MARK)
        self.assertIn("FclWork", text[block_at:text.index(protos.END)],
                      "the type the prototype names must be declared in the block")

    def test_a_struct_body_typedef_in_a_part_moves_into_the_block(self):
        """A one-line `typedef struct X X;` is a statement; a full body is a block item, and the
        real Fcl unit needs both (FclParticleSet names FclParticle)."""
        unit = '#include "a.h"\nu32 first(void)\n{\n    return helper(0);\n}\n'
        part = ('typedef struct FclParticle {\n    u32 life;\n} FclParticle;\n'
                'typedef struct FclParticleSet {\n    FclParticle *items;\n} FclParticleSet;\n'
                'u32 helper(FclParticleSet *set)\n{\n    return set->items->life;\n}\n'
                'u32 other(FclParticle *particle)\n{\n    return particle->life;\n}\n')
        text, _part, run = run_tool(unit, part)
        self.assertEqual(run.returncode, 0, run.stderr)
        block = text[text.index(protos.MARK):text.index(protos.END)]
        self.assertIn('typedef struct FclParticle {', block)
        self.assertIn('typedef struct FclParticleSet {', block)
        self.assertLess(block.index('} FclParticle;'), block.index('typedef struct FclParticleSet'),
                        'a dependency must be declared before the type that names it')
        self.assertNotIn('typedef struct FclParticle {', _part,
                         'the definition moved out of the part')

    def test_a_struct_body_typedef_that_two_parts_repeat_is_deduplicated(self):
        unit = '#include "a.h"\nu32 first(void)\n{\n    return 0;\n}\n'
        part = ('typedef struct FcmWork {\n    u32 mode;\n} FcmWork;\n'
                'u32 helper(FcmWork *work)\n{\n    return work->mode;\n}\n')
        with tempfile.TemporaryDirectory() as d:
            u = Path(d) / 'unit.c'
            p1 = Path(d) / 'p1.c'
            p2 = Path(d) / 'p2.c'
            u.write_text(unit)
            p1.write_text(part)
            p2.write_text(part.replace('helper', 'helper2'))
            run = subprocess.run([sys.executable, str(REPO / 'tools' / 'protos.py'),
                                  str(u), str(p1), str(p2)], capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            text = u.read_text()
            block = text[text.index(protos.MARK):text.index(protos.END)]
            self.assertEqual(block.count('typedef struct FcmWork {'), 1)
            self.assertNotIn('typedef struct FcmWork {', p1.read_text() + p2.read_text())

    def test_a_function_pointer_typedef_is_a_typedef(self):
        """`typedef int (*code)();` is repeated in every part of the Fcl unit and the declarator
        ends in ')', so the typedef-name regex alone cannot see it."""
        self.assertEqual(protos.typedef_keys('typedef int (*code)();'), {'code'})
        self.assertEqual(protos.typedef_keys('typedef int (*code)(...);'), {'code'})
        self.assertEqual(protos.typedef_keys('typedef u32 word;'), {'word'})
