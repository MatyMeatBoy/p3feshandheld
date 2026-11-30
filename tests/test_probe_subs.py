#!/usr/bin/env python3
"""tools/probe_subs.py: spec normalisation, expansion and edit application."""

import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

import probe_subs as P  # noqa: E402

REGION = "int f(int x) {\n    return x + 1;\n}"
UNIT = "/* header */\nextern int g(int);\n\n" + REGION + "\n\nint h(void) { return 0; }\n"


class NormaliseTests(unittest.TestCase):
    def test_pair_shorthand(self):
        groups = P.normalise({"g": {"v": ["a", "b"]}})
        self.assertEqual(groups["g"]["v"], [("function", "a", "b")])

    def test_edit_list_and_file_edit(self):
        groups = P.normalise({"g": {"v": [["a", "b"], {"file": ["p", "q"]}]}})
        self.assertEqual(groups["g"]["v"], [("function", "a", "b"), ("file", "p", "q")])

    def test_anonymous_group_variant(self):
        groups = P.normalise({"g": [["a", "b"]]})
        self.assertEqual(groups["g"]["variant"], [("function", "a", "b")])

    def test_rejects_empty_old(self):
        with self.assertRaises(P.SpecError):
            P.normalise({"g": {"v": ["", "b"]}})

    def test_rejects_string_variant(self):
        with self.assertRaises(P.SpecError):
            P.normalise({"g": {"v": "a=>b"}})

    def test_rejects_unknown_edit_key(self):
        with self.assertRaises(P.SpecError):
            P.normalise({"g": {"v": [{"region": ["a", "b"]}]}})

    def test_rejects_empty_spec(self):
        with self.assertRaises(P.SpecError):
            P.normalise({})


class ExpandTests(unittest.TestCase):
    def setUp(self):
        self.groups = P.normalise({
            "a": {"a1": ["x", "1"], "a2": ["x", "2"]},
            "b": {"b1": ["y", "3"]},
        })

    def test_independent_labels(self):
        labels = [label for label, _ in P.expand(self.groups)]
        self.assertEqual(labels, ["a:a1", "a:a2", "b:b1"])

    def test_product_is_cartesian(self):
        labels = [label for label, _ in P.expand(self.groups, product=True)]
        self.assertEqual(labels, ["a:a1+b:b1", "a:a2+b:b1"])

    def test_product_cap(self):
        self.assertEqual(len(P.expand(self.groups, product=True, cap=1)), 1)

    def test_product_merges_edits_in_group_order(self):
        variants = dict(P.expand(self.groups, product=True))
        self.assertEqual([e[1] for e in variants["a:a1+b:b1"]], ["x", "y"])


class ApplyTests(unittest.TestCase):
    def test_function_edit_touches_region_only(self):
        unit = P.apply_edits(REGION, UNIT, [("function", "x + 1", "x + 2")])
        self.assertIn("int f(int x) {\n    return x + 2;\n}", unit)
        self.assertIn("int h(void) { return 0; }", unit)

    def test_file_edit_touches_unit(self):
        edits = [("file", "extern int g(int);", "extern int g(long);")]
        self.assertIn("extern int g(long);", P.apply_edits(REGION, UNIT, edits))

    def test_missing_function_text_raises(self):
        with self.assertRaises(P.SpecError):
            P.apply_edits(REGION, UNIT, [("function", "not here", "x")])

    def test_missing_file_text_raises(self):
        with self.assertRaises(P.SpecError):
            P.apply_edits(REGION, UNIT, [("file", "not here", "x")])


CRLF = chr(13) + chr(10)
CRLF_UNIT = CRLF.join([
    "/* header */",
    "extern int g(int);",
    "",
    "// FUN_00001000 NONMATCHING",
    "int f(int x)",
    "{",
    "    // Residual: the index is added after the base.",
    "    return x + 1;",
    "}",
    "",
    "int h(void) { return 0; }",
    "",
])


class LineEndingTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "unit.c"
        self.path.write_bytes(CRLF_UNIT.encode("latin-1"))

    def tearDown(self):
        self.tmp.cleanup()

    def test_write_unit_keeps_one_cr_per_line(self):
        P.write_unit(self.path, CRLF_UNIT)
        raw = self.path.read_bytes()
        self.assertNotIn((chr(13) + CRLF).encode(), raw)
        self.assertEqual(raw.count(CRLF.encode()), raw.count(chr(10).encode()))
        self.assertEqual(raw.decode("latin-1"), CRLF_UNIT)

    def test_write_unit_does_not_invent_a_cr_on_lf_text(self):
        P.write_unit(self.path, chr(10).join(["int f(void) {", "    return 0;", "}", ""]))
        self.assertNotIn(chr(13).encode(), self.path.read_bytes())


class ApplyPragmaTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "unit.c"
        self.path.write_bytes(CRLF_UNIT.encode("latin-1"))
        self.site = P.L.find_function(self.path, addr=0x1000)

    def tearDown(self):
        self.tmp.cleanup()

    def test_wraps_the_function_and_drops_the_demotion(self):
        text = P.apply_pragma_unit(self.site, [("opt_lifetimes", "on")], nd_before=7)
        lines = text.split(CRLF)
        start = lines.index("// FUN_00001000")
        self.assertEqual(lines[start - 3],
                         "/* measured: default nd 7 -> nd 0 with opt_lifetimes on. */")
        self.assertEqual(lines[start - 2], "#pragma push")
        self.assertEqual(lines[start - 1], "#pragma opt_lifetimes on")
        self.assertIn("#pragma pop", lines)
        self.assertIn("#pragma opt_lifetimes reset", lines)
        self.assertNotIn("// FUN_00001000 NONMATCHING", lines)
        self.assertFalse([line for line in lines if "Residual" in line])

    def test_keeps_the_marker_and_residual_on_request(self):
        text = P.apply_pragma_unit(self.site, [("opt_propagation", "off")], nd_before=17,
                                   keep_marker=True)
        self.assertIn("// FUN_00001000 NONMATCHING", text)
        self.assertIn("// Residual: the index is added after the base.", text)

    def test_resets_every_knob_and_only_that_function(self):
        text = P.apply_pragma_unit(
            self.site, [("opt_lifetimes", "on"), ("opt_common_subs", "off")], nd_before=5)
        self.assertIn("#pragma opt_lifetimes reset", text)
        self.assertIn("#pragma opt_common_subs reset", text)
        self.assertTrue(text.rstrip(CRLF).endswith("int h(void) { return 0; }"))

    def test_preserves_crlf(self):
        text = P.apply_pragma_unit(self.site, [("opt_lifetimes", "on")], nd_before=7)
        self.assertEqual(text.count(chr(10)), text.count(CRLF))


@unittest.skipIf(not (os.environ.get("P3_MWCC") or (Path(__file__).resolve().parents[1] / "tools" / "verify_config.local.json").is_file()), "needs the CodeWarrior compiler (P3_MWCC or tools/verify_config.local.json)")
class KnobLabelTests(unittest.TestCase):
    def test_single_and_pair(self):
        self.assertEqual(P.parse_knob_label("opt_lifetimes=on"), [("opt_lifetimes", "on")])
        self.assertEqual(P.parse_knob_label("opt_lifetimes=on+opt_common_subs=off"),
                         [("opt_lifetimes", "on"), ("opt_common_subs", "off")])

    def test_rejects_spec_labels_and_illegal_knobs(self):
        self.assertIsNone(P.parse_knob_label("spelling:slot"))
        self.assertIsNone(P.parse_knob_label("opt_lifetimes=sideways"))


BRACKETED_UNIT = chr(10).join([
    "/* header */",
    "extern int g(int);",
    "",
    "#pragma optimization_level 3",
    "/* measured: default nd 9 -> nd 0 with opt_rebuildconditionals off plus no_branch_likely on. */",
    "#pragma push",
    "#pragma opt_rebuildconditionals off",
    "#pragma no_branch_likely on",
    "// FUN_00001000 NONMATCHING",
    "int f(int x)",
    "{",
    "    // Residual: the index is added after the base.",
    "    return x + 1;",
    "}",
    "#pragma pop",
    "#pragma opt_rebuildconditionals reset",
    "#pragma no_branch_likely reset",
    "",
    "int h(void) { return 0; }",
    "",
])


class ExistingBracketTests(unittest.TestCase):
    """--apply inside an existing `#pragma push … pop` bracket must not nest another."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "unit.c"
        self.path.write_bytes(BRACKETED_UNIT.encode("latin-1"))

    def tearDown(self):
        self.tmp.cleanup()

    def site(self, addr=0x1000):
        return P.L.find_function(self.path, addr=addr)

    def test_detects_the_bracket(self):
        site = self.site()
        push, knobs, measured = P.existing_bracket(list(site.lines), P.marker_line(site))
        self.assertEqual(site.lines[push], "#pragma push")
        self.assertEqual([site.lines[i] for i in knobs],
                         ["#pragma opt_rebuildconditionals off", "#pragma no_branch_likely on"])
        self.assertEqual(site.lines[measured],
                         "/* measured: default nd 9 -> nd 0 with opt_rebuildconditionals off "
                         "plus no_branch_likely on. */")

    def test_plain_function_has_no_bracket(self):
        plain = BRACKETED_UNIT.replace("#pragma push" + chr(10), "")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "plain.c"
            path.write_bytes(plain.encode("latin-1"))
            site = P.L.find_function(path, addr=0x1000)
            self.assertIsNone(P.existing_bracket(list(site.lines), P.marker_line(site)))

    def test_adds_the_knob_inside_the_existing_bracket(self):
        text = P.apply_pragma_unit(self.site(), [("opt_lifetimes", "on")], nd_before=5)
        self.assertEqual(text.count("#pragma push"), 1)
        self.assertEqual(text.count("#pragma pop"), 1)
        lines = text.split(chr(10))
        start = lines.index("// FUN_00001000")
        self.assertEqual(lines[start - 1], "#pragma opt_lifetimes on")
        self.assertEqual(lines[start - 2], "#pragma no_branch_likely on")
        self.assertEqual(lines[start - 3], "#pragma opt_rebuildconditionals off")
        self.assertIn("#pragma opt_lifetimes reset", lines)
        self.assertLess(lines.index("#pragma pop"), lines.index("#pragma opt_lifetimes reset"))

    def test_extends_the_measured_comment(self):
        text = P.apply_pragma_unit(self.site(), [("opt_lifetimes", "on")], nd_before=5)
        self.assertIn("/* measured: default nd 9 -> nd 0 with opt_rebuildconditionals off "
                      "plus no_branch_likely on + opt_lifetimes on. */", text)
        self.assertEqual(text.count("/* measured:"), 1)

    def test_marker_and_residual_still_dropped(self):
        text = P.apply_pragma_unit(self.site(), [("opt_lifetimes", "on")], nd_before=5)
        self.assertNotIn("NONMATCHING", text)
        self.assertNotIn("Residual:", text)
        self.assertTrue(text.rstrip(chr(10)).endswith("int h(void) { return 0; }"))

    def test_bracket_without_comment_gets_one(self):
        unit = BRACKETED_UNIT.replace(
            "/* measured: default nd 9 -> nd 0 with opt_rebuildconditionals off "
            "plus no_branch_likely on. */" + chr(10), "")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "unit.c"
            path.write_bytes(unit.encode("latin-1"))
            site = P.L.find_function(path, addr=0x1000)
            text = P.apply_pragma_unit(site, [("opt_lifetimes", "on")], nd_before=5)
        self.assertEqual(text.count("#pragma push"), 1)
        self.assertIn("/* measured: default nd 5 -> nd 0 with opt_lifetimes on. */", text)
        self.assertLess(text.index("/* measured:"), text.index("#pragma push"))

    def test_keep_marker_still_nests_nothing(self):
        text = P.apply_pragma_unit(self.site(), [("opt_lifetimes", "on")], nd_before=5,
                                   keep_marker=True)
        self.assertEqual(text.count("#pragma push"), 1)
        self.assertEqual(text.count("#pragma pop"), 1)
        self.assertIn("// FUN_00001000 NONMATCHING", text)

    def test_crlf_unit_stays_balanced(self):
        crlf = (chr(13) + chr(10)).join(BRACKETED_UNIT.split(chr(10)))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "unit.c"
            path.write_bytes(crlf.encode("latin-1"))
            site = P.L.find_function(path, addr=0x1000)
            text = P.apply_pragma_unit(site, [("opt_lifetimes", "on")], nd_before=5)
        self.assertEqual(text.count(chr(13) + chr(10)), text.count(chr(10)))
        self.assertEqual(text.count("#pragma push"), 1)
        self.assertEqual(text.count("#pragma pop"), 1)


if __name__ == "__main__":
    unittest.main()


ASM_REGION = "\n".join([
    "void f(int *p)",
    "{",
    "    u32 a;",
    "    u32 b;",
    '    __asm__ volatile (',
    '        "lw %0, 0(%1)\n"',
    '        : "=&r" (a) : "r" (p) : "memory"',
    "    );",
    '    __asm__ volatile (',
    '        "lw %0, 4(%1)\n"',
    '        : "=r" (b) : "r" (p) : "memory"',
    "    );",
    '    __asm__ volatile (',
    '        "sw %0, 0(%1)\n"',
    '        : : "r" (b), "r" (&a) : "memory"',
    "    );",
    "    a = b;",
    "}",
])


class AsmOperandTests(unittest.TestCase):
    def setUp(self):
        self.variants = dict(P.asm_operand_variants(ASM_REGION))

    def test_finds_each_statement(self):
        self.assertEqual(len(P._asm_statements(ASM_REGION)), 3)

    def test_parses_operands(self):
        stmt = P._asm_statements(ASM_REGION)[0]["text"]
        _template, outputs, inputs, clobbers = P._asm_parts(stmt)
        self.assertEqual(outputs, [("=&r", "a")])
        self.assertEqual(inputs, [("r", "p")])
        self.assertIn("memory", clobbers)

    def test_clobber_normal_drops_early_marker(self):
        text = self.variants["asm1_clobber_normal"]
        self.assertIn(': "=r" (a)', text)
        self.assertNotIn('"=&r" (a)', text)

    def test_clobber_early_adds_marker(self):
        text = self.variants["asm2_clobber_early"]
        self.assertIn(': "=&r" (b)', text)

    def test_staged_address_input_gets_pointer_temp(self):
        text = self.variants["asm3_stage2"]
        self.assertIn("void * a_staged;", text)
        self.assertIn("a_staged = &a;", text)
        self.assertIn('"r" (a_staged)', text)

    def test_templates_are_untouched(self):
        for text in self.variants.values():
            self.assertEqual(text.count('"lw %0'), ASM_REGION.count('"lw %0'))
            self.assertEqual(text.count('"sw %0'), ASM_REGION.count('"sw %0'))

    def test_shared_needs_a_dead_second_output(self):
        # `b` is read by the third statement, so no shared-scratch variant is offered
        self.assertFalse([k for k in self.variants if k.endswith("_shared")])

    def test_shared_when_second_output_is_dead(self):
        region = ASM_REGION.replace('"r" (b), "r" (&a)', '"r" (a), "r" (&a)')
        region = region.replace("    a = b;", "    a = a;")
        labels = [label for label, _ in P.asm_operand_variants(region)]
        self.assertIn("asm1_2_shared", labels)

    def test_high_level_entries_are_prefixed(self):
        class FakeSite:
            region = ASM_REGION
            addr = 0x00325C10

            @staticmethod
            def splice(replacement):
                return replacement

        cands = P.asm_candidates(FakeSite())
        self.assertTrue(cands)
        self.assertTrue(all(label.startswith("asm:asm") for label in cands))


if __name__ == "__main__":
    unittest.main()
