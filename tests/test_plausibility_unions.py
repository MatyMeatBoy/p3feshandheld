"""tools/plausibility_audit.py --unions: a union that overlays one field's bytes under two types."""
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import plausibility_audit as P  # noqa: E402

PRELUDE = ("typedef struct Foo Foo;\n"
           "typedef struct Bar { u32 a; Foo* p; } Bar;\n"
           "typedef float f32;\n")


def kinds(body, tagged=False):
    """The kinds the unions in BODY are flagged with (tagged=True: the exempt ones instead)."""
    rows = P.union_findings_in(PRELUDE + body)
    return sorted({r["kind"] for r in rows if bool(r["tagged"]) == tagged})


class IntegerAndPointer(unittest.TestCase):
    def test_an_integer_handle_array_over_a_pointer_array(self):
        self.assertEqual(kinds("typedef struct S {\n"
                               "    union { u32 effectFormations[60]; Foo* effectFormationStates[60]; };\n"
                               "} S;\n"), ["int_ptr"])

    def test_scalars_and_function_pointers(self):
        for body in ("union { s32 handle; u8* pointer; } manager;",
                     "union { u32 word; void* pointer; } w;",
                     "union { s32 value; s32 (*callback)(u8* source); } constructor;",
                     "typedef union U { u16 half; Foo* object; } U;",
                     "union Tag { int id; Foo* model; };"):
            self.assertIn("int_ptr", kinds(body), body)

    def test_an_integer_inside_a_struct_member_still_shares_the_bytes(self):
        self.assertEqual(kinds("union { struct { u32 id; u32 pad; } header; Foo* object; } u;"), ["int_ptr"])

    def test_a_pointer_member_over_a_byte_array(self):
        self.assertIn("int_ptr", kinds("union { Foo* object; u8 raw[8]; } u;"))

    def test_pointers_of_two_types_and_disjoint_bytes_are_not_flagged(self):
        self.assertEqual(kinds("union { Foo* a; Bar* b; } u;"), [])
        self.assertEqual(kinds("union { struct { u32 id; } a; struct { u32 pad; Foo* p; } b; } u;"), [])
        self.assertEqual(kinds("union { struct { u32 id; Foo* p; } a; struct { u32 id; Foo* p; } b; } u;"), [])


class WideIntegers(unittest.TestCase):
    def test_u64_over_narrower_members(self):
        for body in ("union { u16 v[4]; u64 packed; } d;",
                     "union { f32 f[2]; u64 u; } d;",
                     "union { u64 uid; s32 frame; u16 id; } value;",
                     "union { s64 raw; s16 values[4]; } d;",
                     "union { u64 d[2]; u32 w[4]; } d;",
                     "typedef union CampBits { u64 u; f32 f[2]; } CampBits;"):
            self.assertIn("wide_int", kinds(body), body)

    def test_a_64_bit_integer_over_a_struct_of_narrower_fields(self):
        self.assertIn("wide_int", kinds("union { u64 ll; struct { u32 low; u32 high; } s; } nn;"))

    def test_a_128_bit_integer_over_floats(self):
        self.assertIn("wide_int", kinds("union { f32 lanes[4]; u_long128 quad; } scale;"))

    def test_the_same_layout_spelled_twice_is_one_view(self):
        # Quad is an overlay by itself; the union that holds two spellings of the same Quads adds no dual view
        rows = P.union_findings_in(PRELUDE + "typedef union Quad { struct { f32 x; f32 y; f32 z; f32 w; } els; u_long128 q; } Quad;\n"
                                   "union { struct { Quad a; Quad b; }; Quad both[2]; } pair;")
        self.assertEqual([r for r in rows if r["name"] != "Quad"], [])
        self.assertIn("wide_int", kinds("union { struct { f32 x; f32 y; f32 z; f32 w; } els; u_long128 q; } d;"))

    def test_a_u64_over_u64_pointers_and_narrow_pairs_are_not_wide(self):
        self.assertEqual(kinds("union { u64 a; u64 b; } d;"), [])
        self.assertEqual(kinds("union { u64 a; struct { u64 x; } b; } d;"), [])
        self.assertEqual(kinds("union { u32 w; u16 h[2]; } d;"), [])
        self.assertEqual(kinds("struct { u64 a; u32 b; } d;"), [])


class SignedTwins(unittest.TestCase):
    def test_same_width_signed_and_unsigned_views(self):
        for body in ("union { s32 signedValue; u32 value; } recordCount;",
                     "union { s16 a[2]; u16 b[2]; } d;",
                     "union { u8 value; s8 signedValue; } face;",
                     "typedef union U { u32 u; s32 s; f32 f; } U;",
                     "union { s32 i; unsigned int u; } d;",
                     "union { signed char s; unsigned char u; } d;"):
            self.assertIn("sign_twin", kinds(body), body)

    def test_different_widths_other_kinds_and_plain_char_are_not_twins(self):
        for body in ("union { s32 i; u16 h; } d;",
                     "union { s32 i; f32 f; } d;",
                     "union { u32 a; u32 b; } d;",
                     "union { s16 a; s16 b; } d;",
                     "union { char c; u8 u; } d;",
                     "union { u8 raw[4]; u32 word; } d;",
                     "union { s32 a; struct { s32 x; } b; } d;"):
            self.assertEqual(kinds(body), [], body)

    def test_the_twin_inside_per_command_payload_structs_is_found_too(self):
        self.assertEqual(kinds("union { struct { s16 a; } x; struct { u16 b; } y; } u;"), ["sign_twin"])


class TaggedExemption(unittest.TestCase):
    def test_a_tag_on_the_opening_line_exempts_the_union(self):
        for body in ("union { /* tagged: kind */\n    struct { s16 a; } x;\n    struct { u16 b; } y;\n} u;",
                     "union /* tagged: node.kind */ {\n    s32 i;\n    u32 u;\n} u;",
                     "union\n{ /* tagged: state */\n    u32 handle;\n    Foo* object;\n} u;",
                     "union /* tagged: kind */\n{\n    u32 handle;\n    Foo* object;\n} u;",
                     "typedef union /*tagged:kind*/ U { u32 value; s32 signedValue; } U;",
                     "union { /*  tagged:  cmd  */ u64 uid; s32 frame; } v;"):
            self.assertEqual(kinds(body), [], body)
            self.assertTrue(kinds(body, tagged=True), body)
        rows = P.union_findings_in(PRELUDE + "union { /* tagged: kind */ u32 a; s32 b; } u;")
        self.assertEqual(rows[0]["tagged"], "kind")

    def test_a_tag_that_names_no_field_or_sits_elsewhere_does_not_exempt(self):
        for body in ("union {\n    u32 a;\n    s32 b; /* tagged: kind */\n} u;",
                     "/* tagged: kind */\nunion {\n    u32 a;\n    s32 b;\n} u;",
                     "union { /* tagged: */ u32 a; s32 b; } u;",
                     "union { /* tagged: none */ u32 a; s32 b; } u;",
                     "union { // tagged: kind\n    u32 a;\n    s32 b;\n} u;",
                     "union { /* tag: kind */ u32 a; s32 b; } u;"):
            self.assertEqual(kinds(body), ["sign_twin"], body)

    def test_each_union_needs_its_own_tag(self):
        body = ("union { /* tagged: kind */\n"
                "    struct { union { s32 i; u32 u; } inner; } a;\n"
                "    struct { u32 pad; } b;\n"
                "} u;")
        self.assertEqual(kinds(body), ["sign_twin"])       # the inner union is a dual view of its own
        self.assertEqual(kinds(body.replace("union { s32", "union { /* tagged: mode */ s32")), [])


class ReadingTheSource(unittest.TestCase):
    def test_unions_are_found_everywhere_a_declaration_can_be(self):
        for body in ("typedef union { s32 i; u32 u; } U;",
                     "typedef union U { s32 i; u32 u; } U;",
                     "struct S { union { s32 i; u32 u; }; };",
                     "struct S { union { s32 i; u32 u; } v; };",
                     "void f(void) { union { s32 i; u32 u; } v; v.i = 1; }",
                     "union U { s32 i; u32 u; };\nunion U gU;",
                     "static union { s32 i; u32 u; } gOnly;"):
            self.assertEqual(kinds(body), ["sign_twin"], body)

    def test_comments_strings_and_preprocessor_lines_are_not_code(self):
        for body in ("/* union { s32 i; u32 u; } v; */",
                     "// union { s32 i; u32 u; } v;\n",
                     'const char* s = "union { s32 i; u32 u; } v;";\n',
                     "#define V union { s32 i; u32 u; } v\n",
                     "char c = '{';\nint x;"):
            self.assertEqual(kinds(body), [], body)

    def test_the_layout_follows_typedefs_arrays_macros_and_nested_structs(self):
        self.assertEqual(kinds("#define N 4\n"
                               "typedef s32 Handle;\n"
                               "union { Handle h[N]; Foo* p[N]; } u;"), ["int_ptr"])
        self.assertEqual(kinds("typedef struct Pair { u16 a; u16 b; } Pair;\n"
                               "union { Pair pair; Foo* p; } u;"), ["int_ptr"])
        self.assertEqual(kinds("typedef struct Pad { u32 pad; Foo* p; } Pad;\n"
                               "union { Pad a; struct { u32 id; } b; } u;"), [])        # disjoint bytes
        self.assertEqual(kinds("union { u8 pad[sizeof(Bar)]; struct { u32 id; } head; } u;"), [])
        self.assertEqual(kinds("enum E { A, B, C };\nunion { enum E e; Foo* p; } u;"), ["int_ptr"])

    def test_bitfields_and_unknown_types_do_not_break_the_scan(self):
        self.assertEqual(kinds("union { struct { u32 a : 4; u32 b : 28; } bits; u32 word; } u;"), [])
        self.assertEqual(kinds("union { Unknown a; Foo* p; } u;"), [])
        self.assertEqual(kinds("union { struct { u32 a : 4; u32 b : 28; } bits; Foo* p; } u;"), ["int_ptr"])


class TheGate(unittest.TestCase):
    def test_the_gate_fails_on_an_unexempted_first_party_finding(self):
        rows = [dict(file="include/x.h", line=3, name="U", kind="sign_twin", a="i", b="u",
                     text="32-bit sint i over 32-bit uint u", vendor=False, tagged=None)]
        with mock.patch.object(P, "union_findings", return_value=rows):
            self.assertEqual(P.union_gate(), 1)
        rows[0]["tagged"] = "kind"
        with mock.patch.object(P, "union_findings", return_value=rows):
            self.assertEqual(P.union_gate(), 0)

    def test_vendor_trees_are_not_part_of_the_gate(self):
        for path in ("src/rw/rwcore.c", "src/cri/cri_adx.c", "src/sce/loadfile.c", "src/lib/x.c"):
            self.assertTrue(path.startswith(P.THIRD_PARTY), path)
        for header in ("rw/rwplcore.h", "cri/adx.h", "sce/eetypes.h"):
            self.assertTrue(P._is_vendor_header(header), header)
        self.assertFalse(P._is_vendor_header("Battle/battle.h"))
        # libgcc's own DWunion and the compat header the SDK trees share are vendor code too
        self.assertTrue(P._is_vendor_header("mw_harvest_compat.h"))
        self.assertEqual(P.UNION_VENDOR_FILES, ("src/_divdi3.c", "src/_moddi3.c"))
        first_party = {r["file"] for r in P.union_findings()}
        self.assertFalse(first_party & set(P.UNION_VENDOR_FILES))
        self.assertTrue({r["file"] for r in P.union_findings(vendor=True)} & set(P.UNION_VENDOR_FILES))

    def test_the_first_party_tree_has_no_unexempted_union(self):
        rows = [r for r in P.union_findings() if not r["tagged"]]
        self.assertFalse(rows, "\n".join(f"{r['file']}:{r['line']} {r['name']} {r['kind']}" for r in rows[:20]))

    def test_the_union_flag_joins_the_function_gate(self):
        with mock.patch.object(P, "claimed_flagged", return_value={}), \
                mock.patch.object(P, "union2_gate", return_value=0) as union2_gate, \
                mock.patch.object(P, "union_gate", return_value=1) as union_gate:
            self.assertEqual(P.gate(unions=True), 1)
            union_gate.assert_called_once()
            union2_gate.assert_called_once()           # --unions carries the second pass
            self.assertEqual(P.gate(unions=False), 0)


class SecondPassFindings(unittest.TestCase):
    """--unions2: float_int, float_ptr and int_width dual views, used through two members by a MATCH function; and the
    `tagged:` comment checked against the enclosing struct and the function."""

    SCALARS = "typedef float f32;\ntypedef unsigned int u32;\ntypedef unsigned char u8;\ntypedef unsigned short u16;\n"

    def problems(self, body, functions="", tagged=None):
        rows = P.union2_findings_in(self.SCALARS + body + "\n" + functions)
        return sorted({p for r in rows for p in r["problems"]}), rows

    def test_a_float_over_an_integer_reached_through_both_is_a_finding(self):
        found, rows = self.problems("typedef union { f32 value; u32 bits; } Word;\n",
                                    "// FUN_00100000\nu32 f(Word w) { w.value = 1.0f; return w.bits; }\n")
        self.assertEqual(found, ["dual_access"])
        self.assertIn("float_int", rows[0]["kinds"])
        self.assertEqual(rows[0]["functions"][0]["function"], "f")

    def test_an_integer_over_its_halves_is_int_width(self):
        found, rows = self.problems("typedef union { u32 word; u16 halves[2]; } Pair;\n",
                                    "// FUN_00100000\nu16 f(Pair* p) { p->word = 0; return p->halves[1]; }\n")
        self.assertEqual(found, ["dual_access"])
        self.assertIn("int_width", rows[0]["kinds"])

    def test_a_float_over_a_pointer_is_float_ptr(self):
        found, rows = self.problems("typedef union { f32 packed; const char* text; } Label;\n",
                                    "// FUN_00100000\nvoid f(Label* l) { l->packed = 1.0f; g(l->text); }\n")
        self.assertEqual(found, ["dual_access"])
        self.assertIn("float_ptr", rows[0]["kinds"])

    def test_one_member_used_or_a_function_that_is_not_a_match_is_not_a_finding(self):
        body = "typedef union { f32 value; u32 bits; } Word;\n"
        self.assertEqual(self.problems(body, "// FUN_00100000\nu32 f(Word w) { return w.bits; }\n")[0], [])
        self.assertEqual(self.problems(body, "// FUN_00100000 NONMATCHING\nu32 f(Word w) { w.value = 1.0f; return w.bits; }\n")[0], [])
        self.assertEqual(self.problems(body, "")[0], [])

    def test_a_union_over_one_type_is_not_a_dual_view(self):
        found, _ = self.problems("typedef union { u32 a; u32 b; } Same;\n",
                                 "// FUN_00100000\nu32 f(Same s) { s.a = 1; return s.b; }\n")
        self.assertEqual(found, [])

    def test_two_spellings_of_one_layout_are_one_view_even_over_an_overlay_type(self):
        body = ("typedef union { struct { f32 x; f32 y; f32 z; f32 w; } els; u32 q[4]; } Quad;\n"
                "typedef union { struct { Quad a; Quad b; } named; Quad both[2]; } Pair;\n")
        _, rows = self.problems(body, "// FUN_00100000\nvoid f(Pair* p) { p->named.a.els.x = 0; p->both[1].q[0] = 1; }\n")
        self.assertEqual(rows, [])

    def test_a_tag_counts_when_the_enclosing_struct_has_the_field_and_the_function_reads_it(self):
        body = ("typedef struct Node {\n    u32 kind;\n    union { /* tagged: kind */ f32 value; u32 bits; } v;\n} Node;\n")
        good = "// FUN_00100000\nu32 f(Node* n) { if (n->kind == 1) { return n->v.bits; } n->v.value = 0.0f; return 0; }\n"
        self.assertEqual(self.problems(body, good)[0], [])
        unread = "// FUN_00100000\nu32 f(Node* n) { n->v.value = 0.0f; return n->v.bits; }\n"
        self.assertEqual(self.problems(body, unread)[0], ["tag_unread"])

    def test_a_tag_naming_a_field_the_struct_does_not_have_is_a_finding(self):
        body = ("typedef struct Node {\n    u32 kind;\n    union { /* tagged: mode */ f32 value; u32 bits; } v;\n} Node;\n")
        found, _ = self.problems(body, "")
        self.assertEqual(found, ["tag_field"])

    def test_a_union_local_to_a_function_has_no_enclosing_struct_for_a_tag(self):
        text = ("// FUN_00100000\nu32 f(void) {\n    union { /* tagged: mode */ f32 value; u32 bits; } v;\n"
                "    v.value = 1.0f; return v.bits;\n}\n")
        found, _ = self.problems("", text)
        self.assertEqual(found, ["tag_field", "tag_unread"])

    def test_a_named_union_is_checked_against_the_structs_that_hold_it(self):
        body = ("typedef union { /* tagged: kind */ f32 value; u32 bits; } Payload;\n"
                "typedef struct Holder { u32 kind; Payload p; } Holder;\n")
        self.assertEqual(self.problems(body, "")[0], [])
        body = body.replace("u32 kind;", "u32 other;")
        self.assertEqual(self.problems(body, "")[0], ["tag_field"])

    def test_a_held_union_is_reached_through_its_holder_not_through_a_name_another_type_shares(self):
        body = ("typedef union { f32 value; u32 bits; } Payload;\n"
                "typedef struct Holder { u32 kind; Payload data; } Holder;\n"
                "typedef struct Other { f32 value; u32 bits; } Other;\n")
        other = "// FUN_00100000\nu32 f(Other* o) { o->value = 1.0f; return o->bits; }\n"
        self.assertEqual(self.problems(body, other)[0], [])
        held = "// FUN_00100000\nu32 f(Holder* h) { h->data.value = 1.0f; return h->data.bits; }\n"
        self.assertEqual(self.problems(body, held)[0], ["dual_access"])

    def test_one_letter_members_are_not_matched_by_name(self):
        body = "typedef union { f32 a; u32 b; } Word;\n"
        self.assertEqual(self.problems(body, "// FUN_00100000\nu32 f(Word w) { w.a = 1.0f; return w.b; }\n")[0], [])

    def test_a_tag_may_live_in_a_struct_that_holds_the_payload_type_further_out(self):
        body = ("typedef union Payload {\n"
                "    struct { u32 a; union { /* tagged: kind */ f32 value; u32 bits; } slot; } first;\n"
                "    u32 raw[4];\n"
                "} Payload;\n"
                "typedef struct Node { u32 kind; Payload payload; } Node;\n")
        self.assertEqual(self.problems(body, "")[0], [])
        self.assertEqual(self.problems(body.replace("u32 kind;", "u32 other;"), "")[0], ["tag_field"])

    PACKED = " /* packed: lw/sw .word at 0x100010; lb .kind at 0x100020 */"

    def test_a_packed_word_is_exempt_only_with_evidence_and_only_when_that_is_all_the_union_holds(self):
        colour = "typedef struct RwRGBA { u8 red; u8 green; u8 blue; u8 alpha; } RwRGBA;\n"
        use = "// FUN_00100000\nu32 f(K* k) { k->word = 0; return k->%s; }\n"
        exempt = (("u32 word; RwRGBA rgba;", "rgba.red"), ("u32 word; u8 rgba[4];", "rgba[0]"), ("RwRGBA rgba; u32 word;", "rgba.red"),
                  ("u32 word; struct { u8 r, g, b, a; } rgba;", "rgba.r"),
                  ("s16 word; struct { s8 kind; s8 sub; } fields;", "fields.kind"),        # a 16-bit key
                  ("u16 word; u8 fields[2];", "fields[0]"),
                  ("u32 word; struct { s8 moveType; u8 pad; s16 id; } fields;", "fields.id"),    # a selector with a halfword field
                  ("u32 word; struct { u16 a; u16 b; } fields;", "fields.a"))
        for members, field in exempt:
            found, _ = self.problems(colour + "typedef union K%s { %s } K;\n" % (self.PACKED, members), use % field)
            self.assertEqual(found, [], members)
            found, _ = self.problems(colour + "typedef union K { %s } K;\n" % members, use % field)       # no comment: a finding
            self.assertEqual(found, ["dual_access"], members)
        found, _ = self.problems(colour + "typedef union K /* packed: lw at 0x100010 */ { u32 word; RwRGBA rgba; } K;\n",
                                 use % "rgba.red")                                                      # one address is not evidence
        self.assertEqual(found, ["dual_access"])
        found, _ = self.problems(colour + "typedef union K /* packed: the word and its channels */ { u32 word; RwRGBA rgba; } K;\n",
                                 use % "rgba.red")
        self.assertEqual(found, ["dual_access"])
        for members, field in (("u32 word; RwRGBA rgba; f32 packed;", "rgba.red"),                   # a float member
                               ("u32 word; RwRGBA rgba; u16 half[2];", "rgba.red"),                  # a third member
                               ("u32 word; u16 rgba[1];", "rgba[0]"),                                # the view leaves bytes out
                               ("f32 word; RwRGBA rgba;", "rgba.red"),                               # the word is a float
                               ("u32 word; struct { u16 a; f32 b; } fields;", "fields.a"),           # a float field
                               ("u32 word; struct { u8 a; u8 b; } fields;", "fields.a"),             # two bytes of four
                               ("u32 word; struct { u8 a; u16 b; u8 c; } fields;", "fields.b")):     # fields tile 6 bytes
            found, _ = self.problems(colour + "typedef union K%s { %s } K;\n" % (self.PACKED, members), use % field)
            self.assertNotEqual(found, [], members)

    def test_a_tag_may_be_a_path_into_a_member_struct(self):
        body = ("typedef struct Base { u32 resTypeId; } Base;\n"
                "typedef struct Holder {\n    Base base;\n    union { /* tagged: base.resTypeId|idKind */ f32 value; u32 bits; } v;\n} Holder;\n")
        self.assertEqual(self.problems(body, "")[0], [])
        use = "// FUN_00100000\nu32 f(Holder* h, u32 idKind) { if (idKind > 3) { return h->v.bits; } h->v.value = 0.0f; return 0; }\n"
        self.assertEqual(self.problems(body, use)[0], [])                   # the alias `idKind` is read
        bare = "// FUN_00100000\nu32 f(Holder* h) { h->v.value = 0.0f; return h->v.bits; }\n"
        self.assertEqual(self.problems(body, bare)[0], ["tag_unread"])
        wrong = body.replace("base.resTypeId", "base.missing")
        self.assertEqual(self.problems(wrong, "")[0], ["tag_field"])

    def test_the_owner_shares(self):
        self.assertEqual(P.union2_owner("src/Kosaka/k_vpad.c"), "kosaka-event-main")
        self.assertEqual(P.union2_owner("src/Event/Fcl/fclMisc.c"), "kosaka-event-main")
        self.assertEqual(P.union2_owner("include/Main/Social/sfl_result.h"), "kosaka-event-main")
        self.assertEqual(P.union2_owner("src/Main/Battle/Result/br_root.c"), "yajima-handlers")
        self.assertEqual(P.union2_owner("src/Yajima/y_misc.c"), "yajima-handlers")
        self.assertEqual(P.union2_owner("src/Event/mt_evtMenu.c"), "yajima-handlers")
        self.assertEqual(P.union2_owner("src/Kernel/h_fileSetup.c"), "yajima-handlers")
        self.assertEqual(P.union2_owner("src/Battle/btlMain.c"), "other")
        self.assertEqual(P.union2_owner("src/Graphics/Model/mdlEffect.c"), "other")

    def test_the_flag_joins_the_function_gate(self):
        with mock.patch.object(P, "claimed_flagged", return_value={}), \
                mock.patch.object(P, "union2_gate", return_value=1) as union2_gate:
            self.assertEqual(P.gate(unions2=True), 1)
            union2_gate.assert_called_once()
            self.assertEqual(P.gate(unions2=False), 0)

    def test_the_first_party_tree_has_no_second_pass_finding(self):
        rows = P.union2_findings()
        self.assertFalse(rows, "\n".join(f"{r['file']}:{r['line']} {r['name']} {'+'.join(r['problems'])}" for r in rows[:20]))

    def test_the_gate_fails_only_when_asked_to(self):
        rows = [dict(file="a.c", line=1, name="U", kinds=["float_int"], members=["a", "b"], tagged=None,
                     problems=["dual_access"], example="a / b: x", owner="other", functions=[])]
        with mock.patch.object(P, "union2_findings", return_value=rows):
            self.assertEqual(P.union2_gate(), 0)
            self.assertEqual(P.union2_gate(gate=True), 1)
        with mock.patch.object(P, "union2_findings", return_value=[]):
            self.assertEqual(P.union2_gate(gate=True), 0)


if __name__ == "__main__":
    unittest.main()
