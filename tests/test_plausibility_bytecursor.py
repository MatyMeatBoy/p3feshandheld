"""tools/plausibility_audit.py: a byte-pointer local built from a raw sum and dereferenced through a pointer cast (the byte_cursor check)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import plausibility_audit as P  # noqa: E402


def sites(body):
    return P.byte_cursor_sites("void f(void)\n{\n" + body + "\n}\n")


class Cursor(unittest.TestCase):
    def test_the_btlmain_pattern(self):
        body = """    u32 offset;
    u8* entry;
    u32 value;
    offset = (index & 0xffff) * 0x1c;
    entry = iGpffffb710 + 8;
    entry += offset;
    value = *(u32*)entry;"""
        found = sites(body)
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0][0], "entry")
        self.assertIn("+ 8", found[0][1])

    def test_a_scaled_index_and_a_member_access_through_the_cast(self):
        self.assertEqual(len(sites("    u8* p;\n    p = base + i * 0x14;\n    ((Rec*)p)->x = 1;")), 1)
        self.assertEqual(len(sites("    u8* p;\n    p = base + (i << 6);\n    ((Rec*)p)[0].x = 1;")), 1)

    def test_a_cast_base_and_a_dereference_with_an_offset(self):
        self.assertEqual(len(sites("    u8* p;\n    p = (u8*)obj + 0x20;\n    *(u16*)(p + 2) = 0;")), 1)

    def test_other_byte_pointer_declarations(self):
        self.assertEqual(len(sites("    char* p;\n    p = name + 4;\n    v = *(u32*)p;")), 1)
        self.assertEqual(len(sites("    void* p;\n    p = block + 0x10;\n    v = *(u32*)p;")), 1)
        self.assertEqual(len(sites("    const u8* p;\n    p = block + 0x10;\n    v = *(const u32*)p;")), 1)

    def test_a_cursor_that_is_never_dereferenced_is_clean(self):
        self.assertEqual(sites("    u8* p;\n    p = base + 8;\n    use(p);"), [])

    def test_a_plain_alias_is_clean(self):
        self.assertEqual(sites("    u8* p;\n    p = base;\n    v = *(u32*)p;"), [])
        self.assertEqual(sites("    u8* p;\n    p = base + i;\n    v = *(u32*)p;"), [])

    def test_a_cursor_that_is_reset_to_a_plain_value_is_clean(self):
        self.assertEqual(sites("    u8* p;\n    p = base + 8;\n    p = other;\n    v = *(u32*)p;"), [])

    def test_a_typed_pointer_local_is_not_a_byte_cursor(self):
        self.assertEqual(sites("    Rec* p;\n    p = base + 8;\n    v = *(u32*)p;"), [])

    def test_a_dereference_before_the_assignment_is_clean(self):
        self.assertEqual(sites("    u8* p;\n    v = *(u32*)p;\n    p = base + 8;"), [])


class Allowlist(unittest.TestCase):
    def test_an_allowlisted_function_counts_zero_and_is_marked_used(self):
        P.BYTE_CURSOR_USED.clear()
        body = "void f(void)\n{\n    u8* p;\n    p = data + 0x10;\n    v = *(s32*)p;\n}\n"
        saved = P._byte_cursor_allowlist
        P._byte_cursor_allowlist = lambda: {("src/x.c", "0016c2f0"): "runtime blob"}
        try:
            self.assertEqual(P.byte_cursor_count(body, "src/x.c", "0016C2F0"), 0)
            self.assertIn(("src/x.c", "0016c2f0"), P.BYTE_CURSOR_USED)
            self.assertEqual(P.byte_cursor_stale(), [])
            self.assertEqual(P.byte_cursor_count(body, "src/y.c", "0016c2f0"), 1)
        finally:
            P._byte_cursor_allowlist = saved

    def test_a_stale_line_is_reported_once_the_tree_was_scanned(self):
        P.BYTE_CURSOR_USED.clear()
        saved, scanned = P._byte_cursor_allowlist, P.BYTE_CURSOR_SCANNED
        P._byte_cursor_allowlist = lambda: {("src/x.c", "0016c2f0"): "runtime blob"}
        try:
            P.BYTE_CURSOR_SCANNED = False
            self.assertEqual(P.byte_cursor_stale(), [])
            P.BYTE_CURSOR_SCANNED = True
            self.assertEqual(P.byte_cursor_stale(), [("src/x.c", "0016c2f0")])
        finally:
            P._byte_cursor_allowlist, P.BYTE_CURSOR_SCANNED = saved, scanned


if __name__ == "__main__":
    unittest.main()
