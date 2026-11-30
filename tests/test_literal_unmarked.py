#!/usr/bin/env python3
"""tools/literal_audit.py --unmarked: every string a compiled unit defines exists in retail's image.

The fixtures reuse test_literal_audit's relocatable ELF builder."""

import sys
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "tools"))
import literal_audit as L  # noqa: E402
import verify  # noqa: E402
from test_literal_audit import Elf, GP, R32, SHF_ALLOC, SHF_EXEC_ALLOC  # noqa: E402

RODATA = SHF_ALLOC            # allocated, read-only, PROGBITS (the default type)


def unit_object(strings=(), tables=(), relocs=()):
    """An object with a .text, a .rodata holding `strings` (each NUL-terminated, 4-aligned like the compiler's pool) and
    `tables` raw byte blobs after them; `relocs` are (offset, symbol name) words overwritten by a relocation."""
    elf = Elf()
    elf.section(".text", b"\0" * 8, flags=SHF_EXEC_ALLOC, align=16)
    data = bytearray()
    for text in strings:
        data += text + b"\0"
        data += bytes(-len(data) % 4)
    for blob in tables:
        data += blob
    sec = elf.section(".rodata", bytes(data), flags=RODATA, align=4)
    for n, (offset, name) in enumerate(relocs):
        sym = elf.symbol(name, 0)
        elf.rel(sec, offset, R32, sym)
    return verify.ObjectFile.from_bytes(elf.build())


def image_of(*chunks):
    return L.IMAGE_JOIN.join(chunks)


class ObjectStrings(unittest.TestCase):
    def test_a_pooled_string_is_found_with_its_offset(self):
        obj = unit_object(strings=[b"hello", b"world!"])
        self.assertEqual([(s, o, d) for s, o, _n, d in L.object_strings(obj)],
                         [(".rodata", 0, b"hello"), (".rodata", 8, b"world!")])

    def test_a_run_shorter_than_the_minimum_is_not_a_string(self):
        self.assertEqual(L.object_strings(unit_object(strings=[b"ab"])), [])

    def test_a_run_without_a_terminator_is_not_a_string(self):
        self.assertEqual(L.object_strings(unit_object(tables=[b"abcdef"])), [])

    def test_binary_table_bytes_are_not_strings(self):
        self.assertEqual(L.object_strings(unit_object(tables=[bytes([0, 1, 2, 3, 0xFF, 0xFE, 0, 0, 5, 0, 0, 0])])), [])

    def test_shift_jis_text_is_a_string(self):
        data = "テスト".encode("shift_jis")
        (found,) = L.object_strings(unit_object(strings=[data]))
        self.assertEqual(found[3], data)

    def test_a_relocated_word_ends_a_run(self):
        # the in-place addend 0x00434241 reads as "ABC\0", but a relocation owns those bytes
        obj = unit_object(tables=[b"ABC\0"], relocs=[(0, "gThing")])
        self.assertEqual(L.object_strings(obj), [])

    def test_a_double_in_front_of_a_string_is_not_part_of_it(self):
        # ee-gcc pools `.rodata`: an 8-byte double then the string, no symbols; the string's start is a referenced offset
        elf = Elf()
        text = elf.section(".text", b"\0" * 8, flags=SHF_EXEC_ALLOC, align=16)
        double = bytes([0x99] * 6 + [0xE9, 0x3F])
        data = elf.section(".rodata", double + b"mwPlySfdStart\0\0\0", flags=RODATA, align=4)
        sec_sym = elf.symbol(".rodata", data, 0, 0, kind=3)
        elf.rel(text, 0, 5, sec_sym)           # a HI16 against .rodata; the addend 8 is the string's start
        obj = verify.ObjectFile.from_bytes(elf.build())
        with mock.patch.object(L, "referenced_offsets", return_value={data: {0, 8}}):
            self.assertEqual([(o, d) for _s, o, _n, d in L.object_strings(obj)], [(8, b"mwPlySfdStart")])

    def test_float_pools_are_not_text(self):
        elf = Elf()
        elf.section(".text", b"\0" * 8, flags=SHF_EXEC_ALLOC, align=16)
        elf.section(".lit8", b"abcdef\0\0", flags=RODATA, align=8)
        self.assertEqual(L.object_strings(verify.ObjectFile.from_bytes(elf.build())), [])

    def test_the_symbol_covering_the_offset_names_the_string(self):
        elf = Elf()
        elf.section(".text", b"\0" * 8, flags=SHF_EXEC_ALLOC, align=16)
        data = elf.section(".rodata", b"abcd\0\0\0\0wxyz1\0\0\0", flags=RODATA, align=4)
        elf.symbol("sName", data, 8, 6)
        obj = verify.ObjectFile.from_bytes(elf.build())
        names = {o: n for _s, o, n, _d in L.object_strings(obj)}
        self.assertEqual(names, {0: ".rodata", 8: "sName"})


class Findings(unittest.TestCase):
    def test_a_string_in_retail_is_clean(self):
        obj = unit_object(strings=[b"error: bad file"])
        self.assertEqual(L.unmarked_findings(obj, image_of(b"xx error: bad file\0 yy"), "src/a.c", allowed={}), [])

    def test_a_string_retail_does_not_hold_is_reported(self):
        obj = unit_object(strings=[b"P4 only message", b"kept"])
        found = L.unmarked_findings(obj, image_of(b"kept\0"), "src/a.c", allowed={})
        self.assertEqual([f["text"] for f in found], ["P4 only message"])
        self.assertEqual(found[0]["offset"], 0)
        self.assertEqual(L.unmarked_line("src/a.c", found[0]),
                         'src/a.c .rodata+0x0 .rodata: string "P4 only message" is not in the retail image')

    def test_a_suffix_merged_tail_counts_as_present(self):
        obj = unit_object(strings=[b"file.afs"])
        self.assertEqual(L.unmarked_findings(obj, image_of(b"sound/file.afs\0"), "u.c", allowed={}), [])

    def test_a_prefix_of_a_retail_string_is_not_present(self):
        obj = unit_object(strings=[b"sound/file"])
        self.assertEqual(len(L.unmarked_findings(obj, image_of(b"sound/file.afs\0"), "u.c", allowed={})), 1)

    def test_a_string_does_not_match_across_the_segment_join(self):
        obj = unit_object(strings=[b"abcdef"])
        self.assertEqual(len(L.unmarked_findings(obj, image_of(b"abc", b"def\0"), "u.c", allowed={})), 1)

    def test_an_allowlisted_string_is_skipped_and_recorded(self):
        obj = unit_object(strings=[b"debug only"])
        used = set()
        allowed = {("src/a.c", "debug only"): "reviewed"}
        self.assertEqual(L.unmarked_findings(obj, b"", "src/a.c", allowed=allowed, used=used), [])
        self.assertEqual(used, {("src/a.c", "debug only")})
        # another unit's identical string is not covered
        self.assertEqual(len(L.unmarked_findings(obj, b"", "src/b.c", allowed=allowed, used=used)), 1)

    def test_special_characters_are_matched_by_their_escaped_form(self):
        obj = unit_object(strings=[b'say "hi"\n'])
        (found,) = L.unmarked_findings(obj, b"", "u.c", allowed={})
        self.assertEqual(found["text"], 'say \\"hi\\"\\n')
        self.assertEqual(L.unmarked_findings(obj, b"", "u.c", allowed={("u.c", 'say \\"hi\\"\\n'): "r"}), [])


class Allowlist(unittest.TestCase):
    def test_the_file_is_parsed_into_unit_text_reason(self):
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "allow.txt"
            path.write_text("# comment\nsrc\\x.c | a | b | c\n\nsrc/y.c | text | why\n", encoding="utf-8")
            with mock.patch.object(L, "UNMARKED_ALLOWLIST", path):
                rows = L._unmarked_allowlist()
        self.assertEqual(rows, {("src/x.c", "a"): "b | c", ("src/y.c", "text"): "why"})


class RetailImage(unittest.TestCase):
    def test_every_loadable_segment_is_searchable(self):
        retail = mock.Mock()
        retail.data = b"0123456789abcdef"
        retail.segs = [(0x1000, 2, 4), (0x2000, 10, 4)]
        self.assertEqual(L.retail_image(retail), b"2345" + L.IMAGE_JOIN + b"abcd")


if __name__ == "__main__":
    unittest.main()
