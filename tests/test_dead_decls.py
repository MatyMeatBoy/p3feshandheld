import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

import dead_decls as D  # noqa: E402


def dead(**texts):
    return D.dead_in_texts({k: v.replace("@", "\n") for k, v in texts.items()})


class DeadDecls(unittest.TestCase):
    def test_unused_extern_is_dead(self):
        self.assertEqual(dead(a="extern u32 DAT_007ce5d8;@void f(void) {}@"), {"a": [0]})

    def test_used_extern_is_live(self):
        self.assertEqual(dead(a="extern u32 DAT_007ce5d8;@void f(void) { DAT_007ce5d8 = 1; }@"), {})

    def test_return_of_a_placeholder_is_a_use_not_a_declaration(self):
        self.assertEqual(dead(a="extern const char D_006799FC[];@const char* f(void) {@    return D_006799FC;@}@"), {})

    def test_tentative_definition_and_dims_and_attribute(self):
        text = "u32 DAT_006af180;@extern HCdvd* D_00867EF8 __attribute__((section(\".bss\")));@extern s32 D_006a7290[8];@"
        self.assertEqual(dead(a=text), {"a": [0, 1, 2]})

    def test_use_in_another_file_of_the_unit_keeps_every_declaration(self):
        got = dead(a="extern u8 D_007CE5D8;@", b="extern u8 D_007CE5D8;@void g(void) { D_007CE5D8 = 0; }@")
        self.assertEqual(got, {})

    def test_declarations_in_two_files_with_no_use_are_both_dead(self):
        got = dead(a="extern u8 D_007CE5D8;@", b="extern u8 D_007CE5D8;@")
        self.assertEqual(got, {"a": [0], "b": [0]})

    def test_a_comment_is_not_a_use(self):
        self.assertEqual(dead(a="extern u8 D_007CE5D8;@// D_007CE5D8 is not read here@/* nor D_007CE5D8 */@"), {"a": [0]})

    def test_gp_spelling(self):
        self.assertEqual(dead(a="extern u8* iGpffffb734;@"), {"a": [0]})

    def test_several_declarators_or_initializer_use_are_left(self):
        self.assertEqual(dead(a="extern s32 D_00000001, D_00000002;@"), {})
        self.assertEqual(dead(a="extern u32 D_007CE5D8;@u32* p = &D_007CE5D8;@"), {})

    def test_header_macro_use_blocks(self):
        got = D.dead_in_texts({"a": "extern u8 D_007CE5D8;\n"}, frozenset({"D_007CE5D8"}))
        self.assertEqual(got, {})

    def test_drop_lines_keeps_the_rest(self):
        self.assertEqual(D.drop_lines("a\nb\nc\n", [1]), "a\nc\n")


if __name__ == "__main__":
    unittest.main()
