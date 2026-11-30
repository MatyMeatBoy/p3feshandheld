"""tools/decl_census.py: one function, many declarations."""
from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("p3_decl_census", REPO / "tools" / "decl_census.py")
assert SPEC is not None and SPEC.loader is not None
dc = importlib.util.module_from_spec(SPEC)
sys.modules["p3_decl_census"] = dc   # @dataclass looks its module up
SPEC.loader.exec_module(dc)

TYPE_H = """\
typedef unsigned char u8;
typedef signed short s16;
typedef unsigned short u16;
typedef unsigned int u32;
typedef signed int s32;
typedef float f32;
typedef struct Model Model;
typedef struct { f32 x; } Vec;
typedef void (*Callback)(int);
"""


def make_td() -> "dc.Typedefs":
    td = dc.Typedefs()
    clean = dc.protos.strip_trivia(TYPE_H)
    for start, end, _item, _kind in dc.protos.top_level_items(TYPE_H, clean):
        td.collect(clean[start:end])
    return td


class ParseTest(unittest.TestCase):
    def setUp(self):
        self.td = make_td()

    def parse(self, text: str, is_def: bool = False):
        return dc.parse_function(text, is_def, self.td)

    def test_parameter_names_do_not_count_as_types(self):
        a = self.parse("extern u32 f(u8* p, s16 slot, Model* model);")
        b = self.parse("u32 f(u8*, s16, Model*);")
        self.assertEqual(a.sig.key(), b.sig.key())
        self.assertEqual([p.name for p in a.sig.params], ["p", "slot", "model"])
        self.assertEqual([p.name for p in b.sig.params], [None, None, None])

    def test_typedef_spelling_is_one_type(self):
        a = self.parse("u32 f(s32 a);")
        b = self.parse("unsigned int f(int);")
        self.assertEqual(a.sig.key(), b.sig.key())

    def test_widths_and_signedness_differ(self):
        kinds, details = dc.compare(self.parse("u16 f(s16 a);").sig, self.parse("u32 f(s32 a);").sig)
        self.assertEqual(kinds, ["return", "param_types"])
        self.assertTrue(any("width" in d for d in details))
        kinds, details = dc.compare(self.parse("void f(u32 a);").sig, self.parse("void f(s32 a);").sig)
        self.assertEqual(kinds, ["param_types"])
        self.assertIn("sign", details[0])

    def test_const_is_not_a_conflict(self):
        a = self.parse("void f(const char* s, u8 * const p);")
        b = self.parse("void f(char* s, u8* p);")
        self.assertEqual(dc.compare(a.sig, b.sig), ([], []))

    def test_void_against_value_return(self):
        kinds, details = dc.compare(self.parse("u32 f(void)", True).sig, self.parse("void f(void);").sig)
        self.assertEqual(kinds, ["return"])
        self.assertIn("void_vs_value", details[0])

    def test_knr_against_prototype(self):
        knr = self.parse("int f();")
        proto = self.parse("int f(int a);")
        self.assertTrue(knr.sig.knr and not proto.sig.knr)
        self.assertEqual(dc.compare(proto.sig, knr.sig)[0], ["knr"])
        self.assertEqual(dc.compare(knr.sig, proto.sig)[0], ["knr"])
        self.assertFalse(self.parse("int f(void);").sig.knr)

    def test_parameter_count(self):
        kinds, details = dc.compare(self.parse("void f(int a, int b);").sig, self.parse("void f(int a);").sig)
        self.assertEqual(kinds, ["param_count"])
        self.assertIn("1 parameters vs 2", details[0])

    def test_pointer_pointee_and_pointer_against_integer(self):
        kinds, details = dc.compare(self.parse("void f(Model* m);").sig, self.parse("void f(u32* m);").sig)
        self.assertEqual((kinds, "pointee" in details[0]), (["param_types"], True))
        kinds, details = dc.compare(self.parse("void f(Model* m);").sig, self.parse("void f(u32 m);").sig)
        self.assertIn("ptr_vs_int", details[0])
        kinds, details = dc.compare(self.parse("void f(Model* m);").sig, self.parse("void f(void* m);").sig)
        self.assertIn("void_ptr", details[0])

    def test_function_pointer_parameter(self):
        a = self.parse("void f(int (*cmp)(const void*, const void*), u32 n);")
        b = self.parse("void f(int (*)(const void*, const void*), u32);")
        self.assertEqual(a.sig.key(), b.sig.key())
        self.assertEqual(a.sig.params[0].name, "cmp")
        c = self.parse("void f(Callback cb, u32 n);")
        self.assertEqual(c.sig.params[0].name, "cb")
        self.assertEqual(dc.type_class(c.sig.params[0].key), "ptr")

    def test_array_parameter_is_a_pointer(self):
        a = self.parse("void f(u8 buf[], u32 n);")
        b = self.parse("void f(u8* buf, u32 n);")
        self.assertEqual(a.sig.key(), b.sig.key())

    def test_struct_tag_is_not_a_parameter_name(self):
        a = self.parse("void f(struct Foo* p, struct Bar);")
        self.assertEqual([p.name for p in a.sig.params], ["p", None])
        self.assertEqual(a.sig.params[1].key, "struct Bar")

    def test_variadic_and_return_pointer(self):
        a = self.parse("int sprintf(char* buffer, const char* fmt, ...);")
        self.assertTrue(a.sig.variadic)
        self.assertEqual(len(a.sig.params), 2)
        b = self.parse("Model* g(u32 id);")
        self.assertEqual(b.sig.ret_key, "Model*".replace("Model", "struct Model"))

    def test_ghidra_parameter_names_are_cosmetic(self):
        kinds, _ = dc.compare(self.parse("void f(u32 slot);").sig, self.parse("void f(u32 param_1);").sig)
        self.assertEqual(kinds, ["ghidra_names"])

    def test_not_functions(self):
        for text in ("u32 table[4] = {1, 2};", "void (*gHook)(int);", "u32 x = foo(1);",
                     "typedef int (*Cb)(int);", "INCLUDE_ASM(path, name);", "if (x) y();"):
            self.assertIsNone(self.parse(text), text)

    def test_definition_header(self):
        d = self.parse("static u16 helper(s16 pcId)", True)
        self.assertTrue(d.static)
        self.assertEqual((d.name, d.sig.ret_key), ("helper", "unsigned short"))


class CensusTest(unittest.TestCase):
    def build(self, files: dict[str, str], symbols: str = "", report: dict | None = None):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        files = {"include/type.h": TYPE_H, **files}
        for rel, text in files.items():
            p = root / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(text.encode("latin-1"))
        (root / "config").mkdir()
        (root / "config" / "symbol_addrs.txt").write_text(symbols)
        rp = None
        if report is not None:
            rp = root / "report.json"
            rp.write_text(json.dumps(report))
        census = dc.Census(root, rp)
        census.scan()
        return census, census.build()

    def entry(self, data: dict, addr: str):
        for e in data["conflicts"] + data["vendor"]:
            if e["addr"] == addr:
                return e
        self.fail(f"no conflict entry for {addr}")

    SYMS = ("datGetMaxHp = 0x0016C5F0; // type:func\n"
            "func_0016c5f0 = 0x0016C5F0; // type:func\n"
            "mdlGetMatrix = 0x00318D10; // type:func\n")

    def test_definition_is_the_reference_and_units_are_counted(self):
        files = {
            "src/g_data.c": '#include "type.h"\n// FUN_0016c5f0\nu16 datGetMaxHp(s16 pcId)\n{\n    return 1;\n}\n',
            "src/a.c": '#include "type.h"\nextern u32 datGetMaxHp(s16 pcId);\nvoid a(void) { datGetMaxHp(1); }\n',
            "src/b.c": '#include "type.h"\nextern u16 datGetMaxHp(s16 pcId);\nvoid b(void) { datGetMaxHp(1); }\n',
        }
        _c, data = self.build(files, self.SYMS, {"results": [
            {"file": "src\\g_data.c", "addr": "0016c5f0", "status": "MATCH"}]})
        e = self.entry(data, "0016c5f0")
        self.assertEqual(e["kinds"], ["return"])
        self.assertEqual(e["conflicting_units"], ["src/a.c"])
        self.assertEqual(e["definition"]["status"], "MATCH")
        self.assertEqual(e["definition"]["proto"], "u16 datGetMaxHp(s16 pcId)")
        self.assertEqual(e["reference"]["source"], "definition")
        self.assertEqual(data["totals"]["first_party"]["conflicting_addresses"], 1)

    def test_two_spellings_of_one_address_are_one_function(self):
        files = {
            "src/g_data.c": '#include "type.h"\n// FUN_0016c5f0\nu16 datGetMaxHp(s16 pcId)\n{\n    return 1;\n}\n',
            "src/a.c": '#include "type.h"\nu16 func_0016c5f0(s16 id);\nvoid a(void) { func_0016c5f0(1); }\n',
        }
        _c, data = self.build(files, self.SYMS)
        e = self.entry(data, "0016c5f0")
        self.assertIn("names", e["kinds"])
        self.assertEqual(e["names"], ["datGetMaxHp", "func_0016c5f0"])
        self.assertEqual(e["conflicting_units"], ["src/a.c"])
        self.assertEqual(e["config_names"], ["datGetMaxHp", "func_0016c5f0"])

    def test_header_declaration_counts_for_every_including_unit(self):
        files = {
            "include/x.h": '#include "type.h"\nvoid mdlGetMatrix(u8* m, u32 k, u32* out);\n',
            "src/m.c": '#include "x.h"\n// FUN_00318d10\nu32 mdlGetMatrix(u8* mdl, u32 slot, Vec* out)\n{\n    return 0;\n}\n',
            "src/n1.c": '#include "x.h"\nvoid n1(void) {}\n',
            "src/n2.c": '#include "x.h"\nvoid n2(void) {}\n',
            "src/n3.c": "void n3(void) {}\n",
        }
        _c, data = self.build(files, self.SYMS)
        e = self.entry(data, "00318d10")
        self.assertEqual(e["kinds"], ["return", "param_types"])
        self.assertEqual(e["conflicting_units"], ["src/m.c", "src/n1.c", "src/n2.c"])

    def test_ghidra_names_alone_are_cosmetic(self):
        files = {
            "src/g_data.c": '#include "type.h"\n// FUN_0016c5f0\nu16 datGetMaxHp(s16 pcId)\n{\n    return 1;\n}\n',
            "src/a.c": '#include "type.h"\nu16 datGetMaxHp(s16 param_1);\n',
        }
        _c, data = self.build(files, self.SYMS)
        self.assertEqual(data["conflicts"], [])
        self.assertEqual([c["addr"] for c in data["cosmetic"]], ["0016c5f0"])

    def test_block_scope_extern_is_a_declaration(self):
        files = {
            "src/g_data.c": '#include "type.h"\n// FUN_0016c5f0\nu16 datGetMaxHp(s16 pcId)\n{\n    return 1;\n}\n',
            "src/k.c": '#include "type.h"\nu32 K_Cmd(void)\n{\n    extern u32 datGetMaxHp(s16 pcId);\n'
                       '    return datGetMaxHp(1);\n}\n',
        }
        _c, data = self.build(files, self.SYMS)
        e = self.entry(data, "0016c5f0")
        decl = [g for g in e["declarations"] if g["kinds"]][0]
        self.assertTrue(decl["block_scope"])
        self.assertEqual(e["kinds"], ["return"])

    def test_asm_only_function_has_no_definition_and_a_header_wins(self):
        files = {
            "include/x.h": '#include "type.h"\nu32 mdlGetMatrix(u8* mdl, u32 slot, Vec* out);\n',
            "src/m.c": '#include "x.h"\n// FUN_00318d10 NONMATCHING\nINCLUDE_ASM("m", mdlGetMatrix);\n',
            "src/a.c": '#include "type.h"\nextern u32 mdlGetMatrix(u8*, u32, u32*);\n',
            "src/b.c": '#include "type.h"\nextern u32 mdlGetMatrix(u8*, u32, u32*);\n',
        }
        _c, data = self.build(files, self.SYMS)
        e = self.entry(data, "00318d10")
        self.assertTrue(e["asm_only"])
        self.assertEqual(e["definition"]["status"], "NONMATCHING")
        self.assertEqual(e["reference"]["proto"], "u32 mdlGetMatrix(u8* mdl, u32 slot, Vec* out)")
        self.assertEqual(e["conflicting_units"], ["src/a.c", "src/b.c"])

    def test_typed_alias_suffix_is_a_second_name(self):
        files = {
            "src/g_data.c": '#include "type.h"\n// FUN_0016c5f0\nu16 datGetMaxHp(s16 pcId)\n{\n    return 1;\n}\n',
            "src/a.c": '#include "type.h"\nextern u16 datGetMaxHp_y2(s16);\n',
        }
        _c, data = self.build(files, self.SYMS)
        e = self.entry(data, "0016c5f0")
        self.assertIn("names", e["kinds"])
        self.assertIn("datGetMaxHp_y2", e["names"])

    def test_pragma_alias_is_a_second_name(self):
        files = {
            "src/g_data.c": '#include "type.h"\n// FUN_0016c5f0\nu16 datGetMaxHp(s16 pcId)\n{\n    return 1;\n}\n',
            "src/a.c": '#include "type.h"\n#pragma alias hpMax datGetMaxHp\nu16 hpMax(s16 id);\n',
        }
        _c, data = self.build(files, self.SYMS)
        e = self.entry(data, "0016c5f0")
        self.assertIn("hpMax", e["names"])
        self.assertIn("names", e["kinds"])

    def test_parts_belong_to_their_unit(self):
        files = {
            "src/g_data.c": '#include "type.h"\n// FUN_0016c5f0\nu16 datGetMaxHp(s16 pcId)\n{\n    return 1;\n}\n',
            "src/unit.c": '#include "type.h"\n#include "../src/_part.c"\n',
            "src/_part.c": "extern u32 datGetMaxHp(s16 pcId);\n",
        }
        c, data = self.build(files, self.SYMS)
        e = self.entry(data, "0016c5f0")
        self.assertEqual(e["conflicting_units"], ["src/unit.c"])
        self.assertNotIn("src/_part.c", c.unit_of.values())

    def test_fcl_is_skipped_and_vendor_is_apart(self):
        files = {
            "src/g_data.c": '#include "type.h"\n// FUN_0016c5f0\nu16 datGetMaxHp(s16 pcId)\n{\n    return 1;\n}\n',
            "src/Event/Fcl/f.c": "extern u32 datGetMaxHp(s16 pcId);\n",
            "src/rw/rw.c": '#include "type.h"\n// FUN_00318d10\nu32 mdlGetMatrix(u8* a)\n{\n    return 0;\n}\n',
            "src/v.c": '#include "type.h"\nextern u32 mdlGetMatrix(u32 a);\n',
        }
        _c, data = self.build(files, self.SYMS)
        self.assertEqual(data["conflicts"], [])
        self.assertEqual([e["addr"] for e in data["vendor"]], ["00318d10"])

    def test_marker_disagreeing_with_symbol_is_a_warning(self):
        files = {"src/g_data.c": '#include "type.h"\n// FUN_0016c5f1\nu16 datGetMaxHp(s16 pcId)\n{\n    return 1;\n}\n'}
        _c, data = self.build(files, self.SYMS)
        self.assertTrue(any("0016c5f1" in w for w in data["meta"]["warnings"]))

    def test_comments_and_strings_do_not_declare(self):
        files = {
            "src/g_data.c": '#include "type.h"\n// FUN_0016c5f0\nu16 datGetMaxHp(s16 pcId)\n{\n    return 1;\n}\n',
            "src/a.c": '#include "type.h"\n/* extern u32 datGetMaxHp(s16 pcId); */\n'
                       'const char* s = "u32 datGetMaxHp(void);";\n// u32 datGetMaxHp(void);\n',
        }
        _c, data = self.build(files, self.SYMS)
        self.assertEqual(data["conflicts"], [])

    def test_crlf_and_line_numbers(self):
        files = {
            "src/g_data.c": '#include "type.h"\r\n// FUN_0016c5f0\r\nu16 datGetMaxHp(s16 pcId)\r\n{\r\n    return 1;\r\n}\r\n',
            "src/a.c": '#include "type.h"\r\n\r\nextern u32 datGetMaxHp(s16 pcId);\r\n',
        }
        _c, data = self.build(files, self.SYMS)
        e = self.entry(data, "0016c5f0")
        bad = [g for g in e["declarations"] if g["kinds"]][0]
        self.assertEqual(bad["files"], ["src/a.c:3"])
        self.assertEqual(e["definition"]["line"], 3)

    def test_newest_report_prefers_the_highest_merged_number(self):
        with tempfile.TemporaryDirectory() as d:
            b = Path(d) / "build"
            b.mkdir()
            for n in ("merged9.json", "merged10.json", "full.json"):
                (b / n).write_text("{}")
            self.assertEqual(dc.newest_report(Path(d)).name, "merged10.json")
            (b / "merged10.json").unlink()
            (b / "merged9.json").unlink()
            self.assertEqual(dc.newest_report(Path(d)).name, "full.json")


if __name__ == "__main__":
    unittest.main()
