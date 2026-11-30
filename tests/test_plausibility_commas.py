"""tools/plausibility_audit.py: comma expressions in a MATCH body (the comma_expr check)."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import plausibility_audit as P  # noqa: E402

TYPES = {"u32", "u8", "PathCopy", "Foo"}


def commas(body):
    """The comma operators of the statements BODY, wrapped in a function: [(where, ...)]."""
    return P.comma_operators("void f(int a, int b)\n{\n" + body + "\n}\n", TYPES.__contains__)


def wheres(body):
    return [w for _line, w, _src in commas(body)]


class Comma(unittest.TestCase):
    def test_a_comma_operator_in_grouping_parentheses(self):
        for body in ("(a = x, b = y);",
                     "x = (a = 1, b = 2);",
                     "if ((t = p->a, t < n)) { y = 1; }",
                     "while ((c = f(), c != 0)) { }",
                     "x = c ? (a, b) : d;",
                     "int x = (a, b);",
                     "(void)(a, b);",
                     "x = (u32)(a, b);",
                     "x = (struct Foo *)(a, b);",
                     "x = (unsigned char)(a, b);",
                     "x = (0, p->q).field;",
                     "x = f((a, b), c);",
                     "for (i = 0; (a, b); i++) { }",
                     "for (i = (a, b); i < n; i++) { }",
                     "x = ((a, b));"):
            self.assertEqual(wheres(body), ["group"], body)

    def test_a_comma_operator_in_a_condition_an_index_or_a_return(self):
        self.assertEqual(wheres("if (a, b) { x = 1; }"), ["condition"])
        self.assertEqual(wheres("while (c = f(), c != 0) { }"), ["condition"])
        self.assertEqual(wheres("switch (a, b) { }"), ["condition"])
        self.assertEqual(wheres("x = y[i, j];"), ["index"])
        self.assertEqual(wheres("return a, b;"), ["return"])
        self.assertEqual(wheres("return (a, b);"), ["group"])

    def test_a_comma_operator_in_an_expression_statement(self):
        for body in ("a = 1, b = 2;",
                     "f(a), g(b);",
                     "if (c) a = 1, b = 2;",
                     "if (c) { x = 1; } else a = 1, b = 2;",
                     "do a = 1, b = 2; while (c);",
                     "do { a = 1, b = 2; } while (c);",
                     "for (;;) a = 1, b = 2;",
                     "lbl: a = 1, b = 2;",
                     "switch (a) { case 1: x = 1, y = 2; break; }",
                     "x = c ? a, b : d;",
                     "(void)a, b;",
                     "*p++ = 1, *q++ = 2;",
                     "x = 1; y = 2, z = 3;"):
            self.assertEqual(wheres(body), ["expression"], body)

    def test_every_comma_of_a_chain_is_counted(self):
        self.assertEqual(wheres("a = 1, b = 2, c = 3;"), ["expression", "expression"])
        self.assertEqual(wheres("x = (a = 1, b = 2, c = 3);"), ["group", "group"])
        self.assertEqual(wheres("x = (a, b) + (c, d);"), ["group", "group"])

    def test_call_arguments_are_not_comma_operators(self):
        for body in ("f(a, b);",
                     "g(f(a, b), c);",
                     "x = f(a, b) ? c : d;",
                     "(*fp)(a, b);",
                     "(fp)(a, b);",
                     "tab[i](a, b);",
                     "obj->fn(a, b);",
                     "x = obj.fn(a, b, c)[1];",
                     "f(a, b)(c, d);",
                     "((void (*)(int, int))p)(1, 2);",
                     "x = (T *)f(a, b);",
                     "x = (void (*)(int, int))p;",
                     "x = (struct Foo *)g(a, b);",
                     "__asm__(\"lq $2, 0(%1)\" : \"=r\"(x), \"=r\"(y) : \"r\"(z));",
                     "__asm__ volatile (\"sync.l\" : : : \"memory\");",
                     "if (f(a, b)) { }",
                     "while (f(a, b) != 0) { }",
                     "FOO(a, b);",
                     "x = g(sizeof(struct Foo), 2);"):
            self.assertEqual(wheres(body), [], body)

    def test_for_header_commas_are_allowed_in_every_clause(self):
        for body in ("for (i = 0, j = n; i < j; i++, j--) { }",
                     "for (i = 0, j = n; ; ) { }",
                     "for (; ; i++, j--) { }",
                     "for (i = f(a, b), j = 0; i < g(a, b); i++, j += 2) { x = 1; }",
                     "for (;;) { }"):
            self.assertEqual(wheres(body), [], body)
        self.assertEqual(wheres("for (i = 0, j = n; i < j; i++, j--) a = 1, b = 2;"), ["expression"])

    def test_declarations_initialisers_and_enums_are_allowed(self):
        for body in ("int a = 1, b = 2;",
                     "int a, b;",
                     "unsigned int a, b = 3;",
                     "u32 a = f(1, 2), b = g(3, 4);",
                     "T *p, *q;",
                     "T *p = f(a, b), *q;",
                     "Foo x, y;",
                     "static const int tab[] = {1, 2, 3}, n = 3;",
                     "struct { u32 x; u32 y; } *src, *dst;",
                     "int a[3] = {1, 2, 3};",
                     "Foo f = {1, {2, 3}, 4};",
                     "Foo f = { .a = 1, .b = 2 };",
                     "enum { A, B, C } e;",
                     "enum Mode { Idle, Run = 4, Stop } m;",
                     "char *names[] = { \"a, b\", \"c\" };",
                     "x = (Foo){1, 2};",
                     "register int i, j;",
                     "extern int a, b;",
                     "typedef char* (*PathCopy)(char* dest, const char* source);",
                     "static char prefix[8], name[8];",
                     "const char *s = \"x\", *t = \"y\";"):
            self.assertEqual(wheres(body), [], body)

    def test_a_group_inside_a_declaration_is_still_flagged(self):
        self.assertEqual(wheres("int a = 1, b = (c, d);"), ["group"])
        self.assertEqual(wheres("int a[2] = {1, 2};"), [])                # an initialiser list: braces, not parens
        self.assertEqual(wheres("int a[2] = {(1, 2), 3};"), ["group"])
        self.assertEqual(wheres("int a = (1, 2), b = 3;"), ["group"])

    def test_strings_chars_comments_and_preprocessor_lines_are_not_code(self):
        for body in ('puts("a, b, c");',
                     "x = ',';",
                     "x = '\\'' + ',';",
                     'puts("a \\" , b");',
                     "/* a, b */ x = 1; // c, d",
                     "x = 1; /* (a, b) */",
                     "#define SWAP(a, b) (t = a, a = b, b = t)\n x = 1;",
                     "#if A, B\n x = 1;\n#endif",
                     "x = 1; // if (a, b) return a, b;"):
            self.assertEqual(wheres(body), [], body)

    def test_function_heads_and_file_scope_are_not_bodies(self):
        self.assertEqual(P.comma_operators("int g(int a, int b, int c);\nint x, y;\n"
                                           "void h(int a, int b)\n{\n    f(a, b);\n}\n"), [])
        self.assertEqual(P.comma_operators("K_R(a, b)\nint a, b;\n{\n    f(a, b);\n}\n"), [])
        self.assertEqual(P.comma_operators("Foo tab[2] = { {1, 2}, {3, 4} };\n"), [])

    def test_the_line_and_source_are_reported(self):
        found = P.comma_operators("void f(void)\n{\n    int x;\n    x = (a = 1, b = 2);\n}\n")
        self.assertEqual(found[0][0], 4)
        self.assertIn("a = 1", found[0][2])

    def test_an_unknown_name_in_parentheses_before_a_call_is_a_call(self):
        self.assertEqual(wheres("(obj_fn)(a, b);"), [])
        self.assertEqual(wheres("x = (Foo)(a, b);"), ["group"])         # a known typedef: a cast of a comma expression


class Macros(unittest.TestCase):
    def test_first_party_macro_expansions_are_checked(self):
        hits = P.comma_macro_hits("#define SWAP(a, b) (t = a, a = b, b = t)\n"
                                  "#define PEEK(p) ((t = *(p), t) + 1)\n"
                                  "#define STEP(x) a = (x), b = (x)\n"
                                  "#define BLOCK(x) do { a = (x), b = 1; } while (0)\n")
        self.assertEqual(hits, {"SWAP": 2, "PEEK": 1, "STEP": 1, "BLOCK": 1})

    def test_argument_lists_initialisers_and_object_like_lists_are_not_flagged(self):
        self.assertEqual(P.comma_macro_hits("#define CALL(f, a, b) f(a, b)\n"
                                            "#define INIT { 1, 2, 3 }\n"
                                            "#define TABLE { {0, 1}, {2, 3} }\n"
                                            "#define PAIR 1, 2\n"
                                            "#define MAX(a, b) ((a) > (b) ? (a) : (b))\n"
                                            "#define DECL int a, b\n"), {})

    def test_a_use_of_a_comma_macro_in_a_body_counts(self):
        macros = {"SWAP": 2}
        self.assertEqual(P.comma_macro_uses("x = 1; SWAP(a, b); y = 2;", macros), 2)
        self.assertEqual(P.comma_macro_uses("x = SWAPPED(a, b);", macros), 0)
        self.assertEqual(P.comma_macro_uses("x = 1;", macros), 0)
        self.assertEqual(P.comma_macro_uses("x = SWAP(a, b);", {}), 0)


class Scan(unittest.TestCase):
    def scan(self, source):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "x.c"
            path.write_text(source)
            return P.scan(path)

    def test_a_marked_body_reports_comma_expr(self):
        found = self.scan("// FUN_00312c70\n"
                             "int hook(int a, int b)\n{\n    int t;\n    if ((t = a, t < b)) { return 1; }\n    return 0;\n}\n"
                             "// FUN_00312d40\n"
                             "int clean(int a, int b)\n{\n    int t, u = 1;\n    for (t = 0, u = 1; t < a; t++, u++) { f(t, u); }\n    return g(a, b);\n}\n")
        self.assertEqual(found["00312c70"], {"comma_expr": 1})
        self.assertEqual(found["00312d40"], {})

    def test_a_comma_macro_used_in_a_body_reports_comma_expr(self):
        found = self.scan("#define SEQ(a, b) (a, b)\n"
                             "// FUN_00312c70\n"
                             "int hook(int a, int b)\n{\n    return SEQ(a, b);\n}\n")
        self.assertEqual(found["00312c70"], {"comma_expr": 1})

    def test_an_unmarked_helper_is_checked_like_a_body(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "x.c"
            path.write_text("static int pick(int a, int b)\n{\n    return (a = b, a);\n}\n"
                            "// FUN_00312c70\nint clean(void)\n{\n    return 0;\n}\n")
            # preamble_helpers keys on the repository-relative path; use the file's own parent as the root
            P_REPO = P.REPO
            try:
                P.REPO = Path(td)
                helpers = P.preamble_helpers(path)
            finally:
                P.REPO = P_REPO
        self.assertEqual(helpers, {"inline:x.c:pick": {"comma_expr": 1}})

    def test_a_grandfathered_function_cannot_hide_a_comma(self):
        flagged = {"00312c70": ("src/x.c", {"raw_offset": 2, "comma_expr": 1}),
                   "00312d40": ("src/x.c", {"raw_offset": 1})}
        new = P.ungrandfathered(flagged, {"00312c70", "00312d40"})
        self.assertEqual(sorted(new), ["00312c70"])
        self.assertEqual(sorted(P.ungrandfathered(flagged, {"00312d40"})), ["00312c70"])
        self.assertEqual(sorted(P.ungrandfathered(flagged, set())), ["00312c70", "00312d40"])


if __name__ == "__main__":
    unittest.main()
