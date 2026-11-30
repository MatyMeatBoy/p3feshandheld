"""tools/plausibility_audit.py: raw offsets on globals, steering casts and raw addresses."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import plausibility_audit as P  # noqa: E402


def hits(text):
    return {k for k, p in P.PATTERNS.items() if p.search(text)}


class RawOffsetOnGlobals(unittest.TestCase):
    def test_address_of_a_global_plus_a_constant(self):
        for text in ("x = (u8 *)&gGlobalWork + 0x12a;",
                     "((s16*)((u8*)&gGlobalWork + 0x12a))[i] = 0;",
                     "*(float*)((u8*)gTab[2].name + 0x10)",
                     "(u8 *)gArr + 0x40",
                     "(void *)&D_007E2680 + 0x10",
                     "(char *)gObj->field + 0x8"):
            self.assertIn("raw_offset", hits(text), text)

    def test_plain_pointer_arithmetic_is_not_a_raw_offset(self):
        for text in ("memcpy((u8*)dst + n, src, 4);",
                     "f(a, (u8*)&g + i * 4);",
                     "(int*)p + 1;",
                     "y = (u8*)&gObj;",
                     "((u8*)&g)[3]"):
            self.assertNotIn("raw_offset", hits(text), text)


class IntegerPointerSums(unittest.TestCase):
    def test_integer_sums_are_flat_cursors(self):
        for text in ("entry = (Entry *)(offset + (s32)table);",
                     "data = (u8*)(ctx->pos + (s32)ctx->stream);",
                     "x = ((Row *)(i * 8 + (u32)rows))->f;",
                     "p = (T *)((u32)base + off);"):
            self.assertIn("flat_cursor", hits(text), text)

    def test_index_first_sum_with_measured_addu_order_note_is_allowed(self):
        text = "entry = (Entry *)(offset + (s32)table); /* addu order: &table[slot] and slot + table nd 1 */"
        self.assertNotIn("flat_cursor", hits(text))
        # the base-first spelling is never excused: the typed form reproduces it
        self.assertIn("flat_cursor", hits("p = (T *)((u32)base + off); /* addu order: */"))

    def test_note_survives_comment_blanking_in_the_function_extent(self):
        line = "entry = (Entry *)(offset + (s32)table); /* addu order: &table[slot] nd 1 */"
        blanked = P._blank_comments(line, strings=False)
        self.assertEqual(len(blanked), len(line))
        self.assertNotIn("flat_cursor", hits(blanked))
        self.assertNotIn("table[slot]", blanked)
        # a // comment or a note on another line does not excuse the sum
        for text in ("entry = (Entry *)(offset + (s32)table); // addu order: x",
                     "/* addu order: x */\nentry = (Entry *)(offset + (s32)table);"):
            self.assertIn("flat_cursor", hits(P._blank_comments(text, strings=False)), text)


class OffsetView(unittest.TestCase):
    def test_offset_named_members_are_flagged(self):
        text = "union U {\n    struct { u8 unk_00[0x4]; s8 b04; s16 h06; } vb04_h06;\n    struct { s32 w00; } vw00;\n};\n"
        self.assertEqual([(2, "vb04_h06"), (3, "vw00")], P.offset_view_hits(text))

    def test_named_kind_members_are_allowed(self):
        text = "union U { struct { s16 x; } kindCamera; Foo view; } payload;\n"
        self.assertEqual([], P.offset_view_hits(text))


class SelfCastMacro(unittest.TestCase):
    def test_self_recalling_cast_macro_is_flagged(self):
        text = "#define RwV3dNormalize(o,i) RwV3dNormalize((RwV3d *)(o),(RwV3d *)(i))\n"
        self.assertEqual([(1, "RwV3dNormalize")], P.self_castmacro_hits(text))
        text = "#define RwCameraEndUpdate(p) RwCameraEndUpdate((RwCamera *)(u32)(p))\n"
        self.assertEqual(1, len(P.self_castmacro_hits(text)))

    def test_plain_macros_are_allowed(self):
        for text in ("#define MAX(a,b) ((a) > (b) ? (a) : (b))\n",
                     "#define GET(p) helperGet((Work *)(p))\n",
                     "#define F(x) F(x)\n"):
            self.assertEqual([], P.self_castmacro_hits(text), text)


class OffsetIndex(unittest.TestCase):
    def test_byte_offset_spelled_as_index_is_flagged(self):
        for text in ("x = work[0x2a5c / 4];", "w[0xb8/4] = 0;", "h[0x10 / sizeof(u16)] = 1;"):
            self.assertIn("offset_index", hits(text), text)

    def test_plain_indexes_are_allowed(self):
        for text in ("x = work[i / 4];", "x = table[0x10];", "x = rows[count / 2];"):
            self.assertNotIn("offset_index", hits(text), text)


class SharedExitGoto(unittest.TestCase):
    def test_plain_goto_is_flagged(self):
        self.assertIn("goto", hits("if (x) goto done;"))

    def test_noted_shared_exit_goto_is_allowed(self):
        line = "            goto done; /* shared exit: early return nd 35, flag nd 83 */"
        self.assertNotIn("goto", hits(P._blank_comments(line, strings=False)))
        # a // note or a note on another line does not excuse it
        for text in ("goto done; // shared exit: x", "/* shared exit: x */\ngoto done;"):
            self.assertIn("goto", hits(P._blank_comments(text, strings=False)), text)


class DirectJumpGoto(unittest.TestCase):
    """A reviewed direct jump: `goto L; /* direct jump: ... */` with (file, function, L) in config/goto_allowlist.txt."""

    NOTE = " /* direct jump: retail 0x00100040 -> 0x00100100; structured forms measured: a flag 6 edits */"

    def gotos(self, jump_lines, addr="00100000", listed=(("00100000", "into"),), other_file=False):
        source = chr(10).join(["// FUN_" + addr, "void f(int a)", "{", "    if (a) {"] + jump_lines +
                              ["    }", "    g();", "into:", "    h();", "other:", "    k();", "}", ""])
        with tempfile.TemporaryDirectory(dir=P.REPO / "build") as td:
            path = Path(td) / "x.c"
            path.write_text(source)
            rel = "src/elsewhere.c" if other_file else path.relative_to(P.REPO).as_posix()
            P._GOTO_CACHE["allow"] = {(rel, a, label) for a, label in listed}
            try:
                return P.scan(path)[addr].get("goto", 0)
            finally:
                _ = P._GOTO_CACHE.pop("allow", None)

    def test_a_listed_jump_with_its_note_is_not_counted(self):
        self.assertEqual(self.gotos(["        goto into;" + self.NOTE]), 0)

    def test_an_unlisted_function_or_file_still_fails(self):
        self.assertEqual(self.gotos(["        goto into;" + self.NOTE], addr="00100010"), 1)
        self.assertEqual(self.gotos(["        goto into;" + self.NOTE], other_file=True), 1)
        self.assertEqual(self.gotos(["        goto into;" + self.NOTE], listed=()), 1)

    def test_a_missing_or_misplaced_note_still_fails(self):
        for lines in (["        goto into;"],
                      ["        goto into; // direct jump: x"],
                      ["        /* direct jump: x */", "        goto into;"],
                      ["        goto into; g(); /* direct jump: x */"],
                      ["        goto into; /* measured, a direct jump */"]):
            self.assertEqual(self.gotos(lines), 1, lines)

    def test_a_second_label_that_is_not_listed_still_fails(self):
        lines = ["        if (a > 1) {", "            goto other;" + self.NOTE, "        }", "        goto into;" + self.NOTE]
        self.assertEqual(self.gotos(lines), 1)
        self.assertEqual(self.gotos(lines, listed=(("00100000", "into"), ("00100000", "other"))), 0)

    def test_an_entry_reviews_one_site_not_the_label(self):
        one = "        goto into;" + self.NOTE
        self.assertEqual(self.gotos([one]), 0)
        self.assertEqual(self.gotos([one, "        if (a > 2) goto into;" + self.NOTE]), 1)
        self.assertEqual(self.gotos([one, one, one]), 2)

    def test_a_shared_exit_goto_beside_it_is_unaffected(self):
        lines = ["        if (a > 1) {", "            goto other; /* shared exit: break nd 3; direct jump: retail x */", "        }",
                 "        goto into;" + self.NOTE]
        self.assertEqual(self.gotos(lines), 0)
        self.assertEqual(self.gotos(lines, listed=()), 1)

    def test_an_unmarked_helper_gets_no_exception(self):
        source = chr(10).join(["static inline void helper(int a)", "{", "    if (a) {", "        goto into;" + self.NOTE, "    }",
                              "    g();", "into:", "    h();", "}", ""])
        with tempfile.TemporaryDirectory(dir=P.REPO / "build") as td:
            path = Path(td) / "x.c"
            path.write_text(source)
            rel = path.relative_to(P.REPO).as_posix()
            P._GOTO_CACHE["allow"] = {(rel, "inline:%s:helper" % rel, "into"), (rel, "helper", "into")}
            try:
                self.assertEqual(P.preamble_helpers(path)["inline:%s:helper" % rel].get("goto"), 1)
            finally:
                _ = P._GOTO_CACHE.pop("allow", None)

    def test_the_checked_in_list_names_real_gotos(self):
        _ = P._GOTO_CACHE.pop("allow", None)
        for rel, addr, label in sorted(P._goto_allowlist()):
            text = dict((a, P.function_extent(w)) for a, _line, w in P.bodies(P.REPO / rel)).get(addr, "")
            self.assertTrue(any(m.group(1) == label for m in P.DIRECT_JUMP.finditer(text)), (rel, addr, label))


class FixedRegisterIdiomHelpers(unittest.TestCase):
    HELPER = ('static __inline void unpack(const u32 *p)\n{\n'
              '    __asm__ volatile("lw $2, 0(%0)\\n pextlb $2, $0, $2\\n qmtc2.ni $2, $vf10"\n'
              '                     : : "r"(p) : "$2", "$vf10");\n}\n')

    def test_unmarked_helper_naming_a_gpr_is_flagged(self):
        self.assertFalse(P._fixed_idiom_helper(self.HELPER, 0, len(self.HELPER)))

    def test_marked_helper_with_scratch_gpr_only_is_allowed(self):
        text = "/* fixed-register idiom: retail colour unpack at 0033a2a0; C operands floor nd 66 */\n" + self.HELPER
        start = text.index("static")
        self.assertTrue(P._fixed_idiom_helper(text, start, len(text)))

    def test_marked_helper_touching_the_stack_is_still_flagged(self):
        helper = self.HELPER.replace('qmtc2.ni $2, $vf10', 'sw $2, 0x40($sp)')
        text = "/* fixed-register idiom: x */\n" + helper
        self.assertFalse(P._fixed_idiom_helper(text, text.index("static"), len(text)))

    def test_marker_on_a_previous_definition_does_not_carry_over(self):
        text = "/* fixed-register idiom: x */\nstatic __inline void other(void)\n{\n}\n" + self.HELPER
        start = text.index("static __inline void unpack")
        self.assertFalse(P._fixed_idiom_helper(text, start, len(text)))


class SteeringCasts(unittest.TestCase):
    def test_a_pointer_cast_straight_onto_a_byte_pointer_cast(self):
        for text in ("*(float**)(u8*)DAT_009571bc_abs",
                     "(T *)(u8 *)&x",
                     "(T*)((u8*)x)",
                     "(char *)(u8 *)buf",
                     "(RwV3d*)(void*)p"):
            self.assertIn("steer_cast", hits(text), text)

    def test_pointer_to_integer_and_plain_byte_casts_are_not_steering(self):
        for text in ("x = (u32)(u8*)p;",
                     "y = (u8*)&gObj;",
                     "(RwV3d*)p",
                     "foo((u8*)a, (T*)b)",
                     "sizeof(u8 *)"):
            self.assertNotIn("steer_cast", hits(text), text)


class Scan(unittest.TestCase):
    def test_a_marked_body_reports_the_new_constructs(self):
        source = ("// FUN_00312c70\n"
                  "void hook(void)\n{\n    scale(*(float**)(u8*)gScale);\n}\n"
                  "// FUN_00312d40\n"
                  "void clean(void)\n{\n    scale(gScale.scale);\n}\n")
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "x.c"
            path.write_text(source)
            found = P.scan(path)
        self.assertEqual(found["00312c70"], {"steer_cast": 1})
        self.assertEqual(found["00312d40"], {})


class RawAddress(unittest.TestCase):
    """--rawaddr: addresses written as numbers, and byte offsets over typed objects."""

    PRELUDE = (
        "typedef struct HObj { int a; int b; } HObj;\n"
        "extern HObj gObj;\n"
        "extern HObj gObjs[4];\n"
        "extern u8 gBytes[64];\n"
        "extern char gName[16];\n"
        "extern u32 gAddr;\n"
        "typedef struct HHold { u8 data[32]; void* opaque; int count; } HHold;\n"
        "#define PTR32(addr) ((u32*)(addr))\n"
        "#define U32(addr) (*PTR32(addr))\n"
        "#define FIELD(p, o) (*(u32*)((u8*)(p) + (o)))\n"
        "#define GLOBAL_ADDR 0x0083aa98\n"
        "typedef struct Field { int a; int b; } Field;\n"
        "typedef struct FieldNode { struct FieldNode* next; } FieldNode;\n"
        "Field* K_Field_Get(void);\n"
        "u8* K_Bytes(void);\n"
        "void* K_Void(void);\n"
        "u32 K_Addr(void);\n"
        "int y;\n")

    def kinds(self, body):
        source = (self.PRELUDE + "// FUN_00100000\nvoid f(HObj* obj, void* buf, HHold* hold, int n)\n{\n"
                  + body + "\n}\n")
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "x.c"
            path.write_text(source)
            found = P.scan(path, rawaddr=True)["00100000"]
        return {k: v for k, v in found.items() if k in P.RAWADDR_KINDS}

    def test_a_deref_of_a_cast_address_constant(self):
        for body in ("int x = *(u32*)0x0083aa98;",
                     "*(u32 *)(0x0083aa98) = 1;",
                     "int x = ((HObj*)0x0083aa98)[2].a;",
                     "int x = ((HObj*)0x0083aa98)->b;",
                     "int x = *(volatile u32*)0xA0100000;",
                     "int x = *(u32*)(u32)0x0083aa98;"):
            self.assertEqual(self.kinds(body), {"literal_deref": 1}, body)

    def test_a_nested_cast_reports_the_expression_once(self):
        self.assertEqual(self.kinds("int x = *(u32*)(u8*)0x0083aa98;"), {"literal_deref": 1})

    def test_a_macro_that_casts_its_parameter_is_looked_through(self):
        self.assertEqual(self.kinds("int x = U32(0x0083a730);"), {"literal_deref": 1})
        self.assertEqual(self.kinds("U32(0x0083a730) = 5;"), {"literal_deref": 1})
        self.assertEqual(self.kinds("int x = *(u32*)GLOBAL_ADDR;"), {"literal_deref": 1})

    def test_a_raw_offset_the_macros_hide_is_flagged(self):
        self.assertEqual(self.kinds("int x = U32(gBytes + 4);"), {"macro_raw": 1})
        self.assertIn("macro_raw", self.kinds("int x = FIELD(obj, 8);"))

    def test_a_pointer_from_a_literal_that_is_not_dereferenced_there(self):
        self.assertEqual(self.kinds("HObj* p = (HObj*)0x0083a730;"), {"literal_ptr": 1})
        self.assertEqual(self.kinds("g((void*)0x00957100);"), {"literal_ptr": 1})

    def test_hardware_registers_small_numbers_and_variables_are_not_raw_addresses(self):
        for body in ("*(volatile u32*)0x1000f000 = 4;",
                     "*(volatile u32*)0x800747a8 = 4;",
                     "void* p = (void*)0;",
                     "void* p = (void*)-1;",
                     "int x = *(u32*)gAddr;",
                     "int k = sizeof(u32*) + 0x0083aa98;",
                     "int x = (u32)0x0083aa98;"):
            self.assertEqual(self.kinds(body), {}, body)

    def test_a_byte_offset_over_a_typed_object(self):
        for body in ("u8* p = (u8*)&gObj + 4;",
                     "u8* p = (u8*)gObjs + 8;",
                     "u8* p = (u8*)obj + 0x10;",
                     "u8* p = (u8*)obj + n;",
                     "u8* p = (char*)&gObjs[1] - 4;",
                     "u8* p = (u8*)hold + sizeof(HHold);",
                     "u8* p = (u8*)((obj)) + 4;"):
            self.assertEqual(self.kinds(body), {"byte_offset": 1}, body)

    def test_byte_buffers_opaque_pointers_and_element_arithmetic_are_not_byte_offsets(self):
        for body in ("u8* p = (u8*)gBytes + 4;",
                     "u8* p = (u8*)gName + 4;",
                     "u8* p = (u8*)buf + 4;",
                     "u8* p = (u8*)hold->data + 4;",
                     "u8* p = (u8*)hold->opaque + n;",
                     "u8* p = (u8*)(obj + 1);",
                     "u8* p = (u8*)&gObj;",
                     "u8* p = (u8*)gAddr + 4;",
                     "int d = (u8*)obj - (u8*)&gObj;"):
            self.assertNotIn("byte_offset", self.kinds(body), body)

    def test_a_byte_offset_off_a_call_result(self):
        for body in ("u8* p = (u8*)K_Field_Get() + 0x44;",
                     "u8* p = (u8*)K_Field_Get() - y * 0x100;",
                     "u8* p = (u8*)K_Addr() + 4;",
                     "u8* p = (char*)K_Field_Get() + 0x10;",
                     "u8* p = (u8*)K_Field_Get()->next + 8;"):
            self.assertEqual(self.kinds(body), {"call_offset": 1}, body)

    def test_byte_pointer_and_void_callees_are_not_byte_offsets(self):
        for body in ("u8* p = (u8*)K_Bytes() + 4;",
                     "u8* p = (u8*)K_Void() + 4;",
                     "u8* p = (u8*)K_Field_Get();",
                     "HObj* o = K_Field_Get();",
                     "u8* p = (u8*)obj + 4;"):
            self.assertNotIn("call_offset", self.kinds(body), body)

    def test_an_accessor_that_returns_a_byte_view_of_a_typed_object(self):
        self.assertEqual(self.accessor("u8* gView(void)\n{\n    return (u8*)gObj;\n}\n"),
                         {"byte_view": 1})
        self.assertEqual(self.accessor("u8* gView(void)\n{\n    return (u8*)gName;\n}\n"),
                         {})
        self.assertEqual(self.accessor("u8* gView(void)\n{\n    return (u8*)gBytes;\n}\n"),
                         {})

    def test_a_caller_of_a_byte_view_accessor(self):
        ret = {"K_Field_Get": ("Field", 1)}
        self.assertEqual(P._call_offset_suspect("gBtlView", ret, {"gBtlView": "gBtl"}), "byte_view")
        self.assertEqual(P._call_offset_suspect("K_Bytes", {"K_Bytes": ("u8", 1)}, {}), None)
        self.assertEqual(P._call_offset_suspect("K_Void", {"K_Void": ("void", 1)}, {}), None)
        self.assertEqual(P._call_offset_suspect("K_Addr", {"K_Addr": ("u32", 0)}, {}), "call_offset")
        self.assertEqual(P._call_offset_suspect("K_Field_Get", ret, {}), "call_offset")
        self.assertEqual(P._call_offset_suspect("Unknown", {}, {}), "call_offset")

    def accessor(self, body):
        source = self.PRELUDE + "// FUN_00100000\n" + body
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "x.c"
            path.write_text(source)
            found = P.scan(path, rawaddr=True)["00100000"]
        return {k: v for k, v in found.items() if k in P.RAWADDR_KINDS}

    def test_the_default_scan_does_not_see_them_without_the_flag(self):
        source = self.PRELUDE + "// FUN_00100000\nvoid f(void)\n{\n    int x = U32(0x0083a730);\n}\n"
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "x.c"
            path.write_text(source)
            self.assertEqual(P.scan(path)["00100000"], {})
            self.assertEqual(P.scan(path, rawaddr=True)["00100000"], {"literal_deref": 1})
class SelfCallCastMacros(unittest.TestCase):
    """`#define F(...) ((T (*)(...))F)(__VA_ARGS__)`: a per-call ABI cast in macro form."""

    def test_a_self_call_cast_macro_is_recognised(self):
        for name, body in (("FUN_003c3e80", "((u32 (*)(...))FUN_003c3e80)(__VA_ARGS__)"),
                           ("FUN_003c3f40", "((u8 * (*)(...))FUN_003c3f40)(__VA_ARGS__)"),
                           ("fmGslContPopNode", "((int * (*)(...))fmGslContPopNode)((a), (b))"),
                           ("Work_Fetch", "((s32 (*)(void *))Work_Fetch)(w)")):
            text = "#define %s(...) %s" % (name, body)
            self.assertTrue(P.self_call_cast_macros(text), body)

    def test_a_plain_alias_or_a_forwarding_macro_is_not_flagged(self):
        for text in ("#define FUN_003c3e80 FUN_003c3e80_a",
                     "#define USE(p) ((T *)(p))->field",
                     "#define FUN_003c3e80(a) Other(a)",
                     "#define F(x) ((u32 (*)(...))Other)(x)"):
            self.assertFalse(P.self_call_cast_macros(text), text)


class TypePuns(unittest.TestCase):
    """--puns: `*(T *)&lvalue` and byte-stride `table[i * 0xNN]`, with narrow type exemptions."""

    def sites(self, text, decls=None):
        return [snip for _off, snip in P.pun_sites(P._blank_comments(text), decls or {})]

    def test_a_view_of_an_object_as_another_type_is_flagged(self):
        for text in ("x = *(u64 *)&axis.xy;",
                     "*(float *)&posBuf = fx;",
                     "first = *(MdlScalarSample *)&DAT_007ce530;",
                     "*(u32 *)&((PscModel *)panel)->mode = 0;",
                     "*(u16 *)&packet->id == id"):
            self.assertTrue(self.sites(text), text)

    def test_the_rwrgba_packed_word_idiom_is_exempt(self):
        # a view AS RwRGBA, whatever the source
        for text in ("menu->packedColor = *(RwRGBA *)packed;", "c = *(const RwRGBA *)&row->inner;"):
            self.assertFalse(self.sites(text), text)
        # a 32-bit view of an lvalue declared RwRGBA, in the body or in the visible declarations
        self.assertFalse(self.sites("RwRGBA tint; *(u32 *)&tint = pack();"))
        self.assertFalse(self.sites("*(u32 *)&cfg->palette[1] = w;", {"palette": {"RwRGBA"}}))
        # ... but not when the name is declared as something else, and not for other view types
        self.assertTrue(self.sites("*(u32 *)&tint = pack();", {"tint": {"RwRGBA", "f32"}}))
        self.assertTrue(self.sites("RwRGBA tint; *(f32 *)&tint = x;"))

    def test_qword_transfers_are_exempt_and_nothing_else_by_type(self):
        for text in ("*snap = *(u_long128 *)&p->position;", "*(long128 *)out = *(long128 *)&slot->position;"):
            self.assertFalse(self.sites(text), text)
        for ctype in ("s32", "u16", "f32", "VoiceSlots", "struct Vec3"):
            self.assertTrue(self.sites("a = *(%s *)&b;" % ctype), ctype)

    def test_byte_stride_indexing_needs_an_element_typed_array(self):
        self.assertTrue(self.sites("*(u16 *)&base[idx * 0x14] = id;", {"base": {"u8*"}}))
        self.assertTrue(self.sites("x = table[i * 0x2c];"))                       # undeclared: flagged
        self.assertFalse(self.sites("n = path[x + y * 0x10].next;", {"path": {"YPathNode"}}))
        self.assertTrue(self.sites("n = path[x + y * 0x10].next;", {"path": {"YPathNode", "char"}}))

    def test_an_array_size_declaration_is_no_access(self):
        self.assertFalse(self.sites("static u8 sRecords[0x34 * 0x100];"))
        self.assertTrue(self.sites("x = sRecords[i * 0x34];", {"sRecords": {"u8"}}))

    def test_the_allowlist_excuses_one_site_in_one_function_only(self):
        P._PUN_CACHE["allow"] = [("src/a.c", "00100000", P._pun_norm("*0x10]"))]
        try:
            self.assertTrue(P.pun_allowed("src/a.c", "00100000", "path[x + y * 0x10]"))
            self.assertFalse(P.pun_allowed("src/a.c", "00100010", "path[x + y * 0x10]"))
            self.assertFalse(P.pun_allowed("src/b.c", "00100000", "path[x + y * 0x10]"))
            self.assertFalse(P.pun_allowed("src/a.c", "00100000", "*(u32 *)&x"))
        finally:
            _ = P._PUN_CACHE.pop("allow", None)

    def test_a_pun_is_never_grandfathered(self):
        flagged = {"00100000": ("src/a.c", {"pun": 1}), "00100010": ("src/a.c", {"raw_offset": 1})}
        left = P.ungrandfathered(flagged, {"00100000", "00100010"})
        self.assertEqual(set(left), {"00100000"})

    def test_scan_counts_the_pun_only_with_the_flag(self):
        source = chr(10).join(["// FUN_00100000", "void f(void)", "{", "    float a;", "    *(u32 *)&a = 0;", "}", ""])
        with tempfile.TemporaryDirectory(dir=P.REPO / "build") as td:
            path = Path(td) / "x.c"
            path.write_text(source)
            self.assertNotIn("pun", P.scan(path)["00100000"])
            self.assertEqual(P.scan(path, puns=True)["00100000"].get("pun"), 1)


class PointerLaundering(unittest.TestCase):
    """--launder: pointers held, computed or passed through integers."""

    def sites(self, text):
        return [snip for _off, snip in P.launder_sites(P._blank_comments(text))]

    def test_an_address_through_an_integer_is_flagged(self):
        for text in ("x = (uintptr_t)p;",
                     "r = (int)(uintptr_t)&table[i];",
                     "func((u32)(uintptr_t)node->next, 1);",
                     "p = (u8*)(uintptr_t)word;",
                     "handle = (s32)&work->track;",
                     "h = (u32)&gTable;"):
            self.assertTrue(self.sites(text), text)

    def test_an_address_that_is_only_masked_or_reduced_is_exempt(self):
        for text in ("if (((u32)p & 0xf) != 0) return;",
                     "n = (uintptr_t)p % 16;",
                     "k = (u32)&x >> 4;",
                     "a = 0x3f & (uintptr_t)p;"):
            self.assertFalse(self.sites(text), text)

    def test_ordinary_integer_and_pointer_casts_are_not_laundering(self):
        for text in ("x = (int)f;", "p = (u8*)q;", "n = (s32)count;", "v = (u32)(a + b);", "if (x && &y) f();"):
            self.assertFalse(self.sites(text), text)

    def test_the_allowlist_excuses_one_site_in_one_function_only(self):
        P._LAUNDER_CACHE["allow"] = [("src/a.c", "00100000", P._pun_norm("(uintptr_t)src"))]
        try:
            self.assertTrue(P.launder_allowed("src/a.c", "00100000", "(uintptr_t)src"))
            self.assertFalse(P.launder_allowed("src/a.c", "00100010", "(uintptr_t)src"))
            self.assertFalse(P.launder_allowed("src/b.c", "00100000", "(uintptr_t)src"))
            self.assertFalse(P.launder_allowed("src/a.c", "00100000", "(uintptr_t)dst"))
        finally:
            _ = P._LAUNDER_CACHE.pop("allow", None)

    def test_laundering_is_never_grandfathered(self):
        flagged = {"00100000": ("src/a.c", {"launder": 1}), "00100010": ("src/a.c", {"raw_offset": 1})}
        self.assertEqual(set(P.ungrandfathered(flagged, {"00100000", "00100010"})), {"00100000"})

    def test_scan_counts_the_cast_only_with_the_flag(self):
        source = chr(10).join(["// FUN_00100000", "void f(int* p)", "{", "    int a;", "    a = (int)(uintptr_t)p;", "}", ""])
        with tempfile.TemporaryDirectory(dir=P.REPO / "build") as td:
            path = Path(td) / "x.c"
            path.write_text(source)
            self.assertNotIn("launder", P.scan(path)["00100000"])
            self.assertEqual(P.scan(path, launder=True)["00100000"].get("launder"), 1)


class RwDeviceSlotLocals(unittest.TestCase):
    """--rwslots (report only): a local pointing at an rwGlobals.device member."""

    def sites(self, text):
        return [(local, member) for _line, local, member in P.rwslot_sites(P._blank_comments(text))]

    def test_assignment_and_initialiser(self):
        text = "\n".join([
            "void f(void) {",
            "    RwRenderStateSetFunc* const setState = &rwGlobals.device.setRenderState;",
            "    drawTriangle = &rwGlobals.device.fpIm2DRenderTriangle;",
            "}",
            ""])
        self.assertEqual(self.sites(text), [("setState", "setRenderState"), ("drawTriangle", "fpIm2DRenderTriangle")])

    def test_memFuncs_slots_are_sites(self):
        text = "\n".join([
            "void f(void) {",
            "    allocate = &rwGlobals.memFuncs.RwMalloc;",
            "    release = &rwGlobals.memFuncs.RwFree;",
            "    copy = &rwGlobals.stringCopy;",
            "}",
            ""])
        self.assertEqual(self.sites(text), [("allocate", "RwMalloc"), ("release", "RwFree")])

    def test_macro_call_value_read_and_comment_are_not_sites(self):
        text = "\n".join([
            "void f(void) {",
            "    RwRenderStateSet(rwRENDERSTATEZTESTENABLE, NULL);",
            "    z = rwGlobals.device.zBufferNear;",
            "    // setState = &rwGlobals.device.setRenderState;",
            "}",
            ""])
        self.assertEqual(self.sites(text), [])

    def test_line_numbers(self):
        text = "\n".join(["", "", "    s = &rwGlobals.device.setRenderState;", ""])
        self.assertEqual(P.rwslot_sites(text), [(3, "s", "setRenderState")])

    def aliases(self, text):
        return [(name, member) for _line, name, member in P.rwslot_alias_sites(P._blank_comments(text))]

    def test_second_names_inside_rwGlobals(self):
        text = "\n".join([
            "extern RwIm2DRenderPrimitiveFunction D_009600A0_abs[];",
            "extern void (*DAT_0096017c_abs)(void*);",
            "f32 z = DAT_00960088;",
            ""])
        self.assertEqual(self.aliases(text), [("D_009600A0_abs", "rwGlobals.device.fpIm2DRenderPrimitive"),
                                              ("DAT_0096017c_abs", "rwGlobals.memFuncs.RwFree"),
                                              ("DAT_00960088", "rwGlobals.device.zBufferNear")])

    def test_addresses_outside_rwGlobals_are_not_second_names(self):
        text = "\n".join(["extern u32 DAT_00968500;", "extern u32 DAT_0096019c;", "extern u32 D_0096006C;", "x = 0x00960090;", ""])
        self.assertEqual(self.aliases(text), [])

    def test_member_names(self):
        self.assertEqual(P.rwglobals_member(0x00960090), "rwGlobals.device.setRenderState")
        self.assertEqual(P.rwglobals_member(0x00960070), "rwGlobals.currCamera")
        self.assertEqual(P.rwglobals_member(0x0096007A), "rwGlobals+0xa")
        self.assertIsNone(P.rwglobals_member(0x0096019C))


class RwSlotGate(unittest.TestCase):
    """--rwslots --gate: a site in a MATCH function or a file-scope second name fails unless allowlisted."""

    LOCALS = [dict(file="a.c", function="00100000", status="MATCH", line=3, local="s", member="setRenderState"),
              dict(file="a.c", function="00100100", status="NONMATCHING", line=9, local="t", member="setRenderState")]
    ALIASES = [dict(file="a.c", function="file scope", status="-", line=1, name="D_0096009C", member="x")]

    def test_unlisted_match_site_and_file_scope_name_fail(self):
        new, stale = P.rwslot_gate_rows(self.LOCALS, self.ALIASES, {})
        self.assertEqual([k for k, _line in new], [("a.c", "00100000", "s"), ("a.c", "file scope", "D_0096009C")])
        self.assertEqual(stale, [])

    def test_allowlisted_sites_pass_and_a_gone_site_is_stale(self):
        allow = {("a.c", "00100000", "s"): "measured: nd 3", ("a.c", "file scope", "D_0096009C"): "pending",
                 ("a.c", "00100200", "u"): "pending"}
        new, stale = P.rwslot_gate_rows(self.LOCALS, self.ALIASES, allow)
        self.assertEqual(new, [])
        self.assertEqual(stale, [("a.c", "00100200", "u")])

    def test_nonmatching_function_is_not_gated(self):
        new, _stale = P.rwslot_gate_rows(self.LOCALS[1:], [], {})
        self.assertEqual(new, [])


if __name__ == "__main__":
    unittest.main()
