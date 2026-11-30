#!/usr/bin/env python3
"""tools/literal_audit.py: the data a MATCH function reads is retail's data.

The fixtures are real relocatable ELF32 objects (built below, parsed by verify.ObjectFile) so the
section/symbol/relocation handling under test is the code the audit runs on a compiled unit."""

import json
import struct
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import literal_audit as L  # noqa: E402
import verify  # noqa: E402

GP = 0x007D2CF0
HI16, LO16, GPREL16, LITERAL, R32 = 5, 6, 7, 8, 2
STT_OBJECT, STT_FUNC, STT_SECTION = 1, 2, 3
SHT_PROGBITS, SHT_NOBITS = 1, 8
SHF_WRITE_ALLOC = 0x3
SHF_ALLOC = 0x2
SHF_EXEC_ALLOC = 0x6
FUNC_ADDR = 0x00200000


class Elf:
    """A minimal little-endian ELF32 relocatable object (what mwcc/ee-gcc write, in shape)."""

    def __init__(self):
        self.sections = []      # [name, type, flags, data, align]
        self.symbols = [dict(name="", value=0, size=0, info=0, shndx=0)]
        self.rels = {}          # section idx -> [(offset, rtype, symbol idx)]

    def section(self, name, data, kind=SHT_PROGBITS, flags=SHF_WRITE_ALLOC, align=4, size=None):
        self.sections.append([name, kind, flags, bytes(data), align, len(data) if size is None else size])
        return len(self.sections)  # index 0 is the null section

    def symbol(self, name, shndx, value=0, size=0, kind=STT_OBJECT, bind=0):
        self.symbols.append(dict(name=name, value=value, size=size, info=(bind << 4) | kind, shndx=shndx))
        return len(self.symbols) - 1

    def rel(self, section, offset, rtype, symbol):
        self.rels.setdefault(section, []).append((offset, rtype, symbol))

    def build(self):
        names = bytearray(b"\0")

        def name_offset(text):
            offset = len(names)
            names.extend(text.encode() + b"\0")
            return offset

        headers, blobs = [], []  # (header fields without offset), data
        for name, kind, flags, data, align, size in self.sections:
            headers.append([name_offset(name), kind, flags, 0, None, size, 0, 0, align, 0])
            blobs.append(b"" if kind == SHT_NOBITS else data)
        strtab = bytearray(b"\0")
        symtab = bytearray()
        for symbol in self.symbols:
            offset = len(strtab)
            if symbol["name"]:
                strtab.extend(symbol["name"].encode() + b"\0")
            else:
                offset = 0
            symtab += struct.pack("<IIIBBH", offset, symbol["value"], symbol["size"],
                                  symbol["info"], 0, symbol["shndx"])
        n = len(self.sections)
        symtab_idx, strtab_idx, shstr_idx = n + 1, n + 2, n + 3
        headers.append([name_offset(".symtab"), 2, 0, 0, None, len(symtab), strtab_idx, 0, 4, 16])
        blobs.append(bytes(symtab))
        headers.append([name_offset(".strtab"), 3, 0, 0, None, len(strtab), 0, 0, 1, 0])
        blobs.append(bytes(strtab))
        shstr_header = [name_offset(".shstrtab"), 3, 0, 0, None, 0, 0, 0, 1, 0]
        headers.append(shstr_header)
        blobs.append(None)
        for section, relocs in sorted(self.rels.items()):
            data = b"".join(struct.pack("<II", off, (sym << 8) | rtype) for off, rtype, sym in relocs)
            headers.append([name_offset(".rel" + self.sections[section - 1][0]), 9, 0, 0, None,
                            len(data), symtab_idx, section, 4, 8])
            blobs.append(data)
        blobs[shstr_idx - 1] = bytes(names)
        shstr_header[5] = len(names)

        out = bytearray(52)
        offsets = []
        for blob in blobs:
            while len(out) % 4:
                out.append(0)
            offsets.append(len(out))
            out += blob
        while len(out) % 4:
            out.append(0)
        shoff = len(out)
        out += bytes(40)  # the null section header
        for header, offset in zip(headers, offsets):
            header[4] = offset
            out += struct.pack("<IIIIIIIIII", *header)
        out[0:16] = b"\x7fELF\x01\x01\x01" + bytes(9)
        struct.pack_into("<HHIIIIIHHHHHH", out, 16, 1, 8, 1, 0, 0, shoff, 0, 52, 0, 0, 40,
                         len(headers) + 1, shstr_idx)
        return bytes(out)


class Retail:
    """bytes_at over fixed ranges, with RetailElf's ValueError for anything unmapped."""

    def __init__(self, **ranges):
        self.ranges = {int(k.split("_")[1], 16): v for k, v in ranges.items()}

    def bytes_at(self, addr, size):
        for start, payload in self.ranges.items():
            if start <= addr and addr + size <= start + len(payload):
                return payload[addr - start:addr - start + size]
        raise ValueError(f"address {addr:#x}+{size:#x} not in any PT_LOAD segment")


def word(opcode_high, imm):
    return struct.pack("<I", (opcode_high << 16) | (imm & 0xFFFF))


def gp_imm(address):
    return (address - GP) & 0xFFFF


def build_object(retail_ranges, ours_words, retail_words, setup):
    """One function `f` (ours_words / retail_words are its instruction words) plus whatever
    `setup(elf, text_section, f_symbol)` adds; returns (obj, retail, row-ish info)."""
    elf = Elf()
    body = b"".join(ours_words)
    text = elf.section(".text", body, flags=SHF_EXEC_ALLOC, align=16)
    f_sym = elf.symbol("f", text, 0, len(body), kind=STT_FUNC, bind=1)
    setup(elf, text, f_sym)
    obj = verify.ObjectFile.from_bytes(elf.build())
    retail = Retail(code_200000=b"".join(retail_words) + bytes(16), **retail_ranges)
    return obj, retail


def audit(obj, retail, follow=True):
    return L.audit_function(obj, "f", FUNC_ADDR, retail, GP, follow)


def gp_string_case(ours, retail_bytes, addend=0, sym_size=None, dest=0x7CB000):
    """`addiu $a0, $gp, @1+addend` against a .sdata string; retail has retail_bytes at `dest`."""
    ours_words = [word(0x2784, addend), word(0, 0)]
    retail_words = [word(0x2784, gp_imm(dest + addend)), word(0, 0)]

    def setup(elf, text, f_sym):
        data = elf.section(".sdata", ours, flags=0x10000003, align=4)
        sym = elf.symbol("@1", data, 0, len(ours) if sym_size is None else sym_size)
        elf.rel(text, 0, GPREL16, sym)

    return build_object({f"data_{dest:x}": retail_bytes}, ours_words, retail_words, setup)


class StringLiteralTests(unittest.TestCase):
    def test_a_matching_string_is_clean(self):
        obj, retail = gp_string_case(b"hello\0", b"hello\0")
        result = audit(obj, retail)
        self.assertEqual(result["findings"], [])
        self.assertEqual(len(result["references"]), 1)

    def test_a_wrong_string_is_found_with_its_offset(self):
        obj, retail = gp_string_case(b"ROUNDUP MES\0", b"ROUNDUP_MES\0")
        (finding,) = audit(obj, retail)["findings"]
        self.assertEqual(finding["literal"], "@1")
        self.assertEqual(finding["offset"], 7)
        self.assertEqual(finding["count"], 1)
        line = L.describe(finding)
        self.assertIn("literal @1 differs at +0x7", line)
        self.assertIn('ours "ROUNDUP MES"', line)
        self.assertIn('retail "ROUNDUP_MES"', line)

    def test_a_longer_retail_string_is_shown_whole(self):
        obj, retail = gp_string_case(b"range is 0\0", b"range is 0 \0 trailing")
        (finding,) = audit(obj, retail)["findings"]
        self.assertEqual(finding["offset"], 10)
        self.assertIn('retail "range is 0 "', L.describe(finding))

    def test_a_reference_into_the_middle_compares_from_the_symbol_start(self):
        # `@1 + 4` in ours; retail's instruction reaches dest + 4. The literal starts at dest.
        ours = b"abcdEFGH\0"
        obj, retail = gp_string_case(ours, b"abcdEFGH\0", addend=4)
        result = audit(obj, retail)
        self.assertEqual(result["findings"], [])
        (ref,) = result["references"]
        self.assertEqual(ref.retail_start, 0x7CB000)
        self.assertEqual(ref.retail_addr, 0x7CB004)

        obj, retail = gp_string_case(ours, b"abXdEFGH\0", addend=4)
        (finding,) = audit(obj, retail)["findings"]
        self.assertEqual(finding["offset"], 2)  # a byte before the addend is still the literal's

    def test_a_negative_addend_is_followed_back_to_the_symbol_start(self):
        # `f(@1 - 4)`: a table accessed one element early (an index folded into the addend)
        ours = b"\1\0\0\0\2\0\0\0"
        obj, retail = gp_string_case(ours, ours, addend=-4)
        result = audit(obj, retail)
        self.assertEqual(result["findings"], [])
        self.assertEqual(result["references"][0].retail_addr, 0x7CB000 - 4)
        self.assertEqual(result["references"][0].retail_start, 0x7CB000)

    def test_non_text_bytes_are_shown_as_hex_around_the_difference(self):
        obj, retail = gp_string_case(bytes(range(1, 9)), bytes([1, 2, 3, 4, 5, 6, 7, 0x77]))
        (finding,) = audit(obj, retail)["findings"]
        self.assertEqual(finding["offset"], 7)
        self.assertIn("ours 0x0405060708@+0x3 retail 0x0405060777@+0x3", L.describe(finding))

    def test_a_symbol_without_a_size_ends_at_its_string_terminator(self):
        obj, retail = gp_string_case(b"one\0two\0", b"one\0TWO\0", sym_size=0)
        self.assertEqual(audit(obj, retail)["findings"], [])  # "two" is another literal

    def test_a_sized_symbol_ends_where_it_says(self):
        obj, retail = gp_string_case(b"one\0two\0", b"one\0TWO\0", sym_size=8)
        (finding,) = audit(obj, retail)["findings"]
        self.assertEqual(finding["offset"], 4)

    def test_retail_memory_the_file_does_not_hold(self):
        obj, retail = gp_string_case(b"abc\0", b"abc\0")
        retail.ranges.pop(0x7CB000)
        (finding,) = audit(obj, retail)["findings"]
        self.assertTrue(finding["unmapped"])
        self.assertIn("retail has no bytes at 0x7cb000", L.describe(finding))
        # an all-zero literal over unmapped memory is not a difference
        obj, retail = gp_string_case(b"\0\0\0\0", b"\0\0\0\0")
        retail.ranges.pop(0x7CB000)
        self.assertEqual(audit(obj, retail)["findings"], [])


class HiLoTests(unittest.TestCase):
    def table_case(self, ours, retail_bytes, lo_addend=0, hi_addend=0, dest=0x5D7000):
        """lui/addiu on a .data symbol `tbl` (HI16/LO16), retail's table at `dest`."""
        target = dest + lo_addend
        hi = ((target + 0x8000) >> 16) & 0xFFFF
        ours_words = [word(0x3C04, hi_addend), word(0x2484, lo_addend), word(0, 0)]
        retail_words = [word(0x3C04, hi), word(0x2484, target & 0xFFFF), word(0, 0)]

        def setup(elf, text, f_sym):
            data = elf.section(".data", ours, align=4)
            sym = elf.symbol("tbl", data, 0, len(ours), bind=1)
            elf.rel(text, 0, HI16, sym)
            elf.rel(text, 4, LO16, sym)

        return build_object({f"data_{dest:x}": retail_bytes}, ours_words, retail_words, setup)

    def test_matching_data(self):
        obj, retail = self.table_case(b"\1\0\0\0\2\0\0\0", b"\1\0\0\0\2\0\0\0")
        result = audit(obj, retail)
        self.assertEqual(result["findings"], [])
        self.assertEqual(result["references"][0].retail_start, 0x5D7000)

    def test_a_wrong_table_entry(self):
        obj, retail = self.table_case(b"\1\0\0\0\2\0\0\0", b"\1\0\0\0\3\0\0\0")
        (finding,) = audit(obj, retail)["findings"]
        self.assertEqual((finding["literal"], finding["offset"]), ("tbl", 4))

    def test_the_lo_addend_selects_a_position_inside_the_table(self):
        ours = bytes(range(32))
        obj, retail = self.table_case(ours, ours, lo_addend=8)
        result = audit(obj, retail)
        self.assertEqual(result["findings"], [])
        self.assertEqual(result["references"][0].retail_start, 0x5D7000)

    def test_a_carry_into_the_high_half(self):
        # the table sits at 0x5D8000 + 0x10: retail's %lo is negative and its %hi is 0x5e
        ours = bytes(range(32))
        obj, retail = self.table_case(ours, ours, lo_addend=0x10, dest=0x5D8000)
        result = audit(obj, retail)
        self.assertEqual(result["findings"], [])
        self.assertEqual(result["references"][0].retail_start, 0x5D8000)

    def test_hoisted_hi16_follows_relocation_order(self):
        # fmGslCont's initializer issues the LUIs first, but the relocations
        # still list each HI16 with its LO16. The second base makes the two
        # member offsets lie on opposite sides of the signed-low carry.
        ours_words = [word(0x3C03, 0), word(0x3C02, 0),
                      word(0x8C67, 0x1C), word(0x8C44, 0x18)]
        ours = bytes(range(32))

        def setup(elf, text, f_sym):
            data = elf.section(".data", ours)
            sym = elf.symbol("state", data, 0, len(ours))
            for offset, kind in ((0, HI16), (8, LO16), (4, HI16), (12, LO16)):
                elf.rel(text, offset, kind, sym)

        for base in (0x95AEA0, 0x957FE4):
            with self.subTest(base=hex(base)):
                first, second = base + 0x1C, base + 0x18
                retail_words = [word(0x3C03, (first + 0x8000) >> 16),
                                word(0x3C02, (second + 0x8000) >> 16),
                                word(0x8C67, first), word(0x8C44, second)]
                obj, retail = build_object({f"t_{base:x}": ours}, ours_words, retail_words, setup)
                result = audit(obj, retail)
                self.assertEqual(result["skipped"], [])
                self.assertEqual([(r.target, r.retail_start) for r in result["references"]],
                                 [(0x1C, base), (0x18, base)])
                self.assertEqual(result["findings"], [])

        # The addend-only scan used to bound anonymous literals must also pair
        # by stream order, even if the two in-place high addends differ.
        _, rels = obj.function("f")
        high_addend = [word(0x3C03, 1)] + ours_words[1:]
        self.assertEqual([(r["offset"], a) for r, a in L.code_reloc_addends(b"".join(high_addend), rels)],
                         [(8, 0x1001C), (12, 0x18)])

    def test_a_high_addend_is_part_of_the_offset(self):
        # an in-place %hi addend of 1 is +0x10000 into the symbol: `tbl + 0x10004`
        ours = bytes(range(16)) + bytes(0x10000)
        obj, retail = self.table_case(ours, ours, lo_addend=4, hi_addend=1)
        body, rels = obj.function("f")
        refs, skipped = L.function_references(obj, body, rels, retail.bytes_at(FUNC_ADDR, 12), GP)
        self.assertEqual(skipped, [])
        self.assertEqual(refs[0].target, 0x10004)
        self.assertEqual(refs[0].retail_start, (0x5D7000 + 4 - 0x10004) & 0xFFFFFFFF)

    def test_one_lui_shared_by_two_lo_relocations(self):
        # lui $a0, %hi(tbl); lw $v0, %lo(tbl)($a0); lw $v1, %lo(tbl+4)($a0)
        dest = 0x5D7000
        ours_words = [word(0x3C04, 0), word(0x8C82, 0), word(0x8C83, 4), word(0, 0)]
        retail_words = [word(0x3C04, 0x5D), word(0x8C82, dest & 0xFFFF),
                        word(0x8C83, (dest + 4) & 0xFFFF), word(0, 0)]
        ours = b"\1\0\0\0\2\0\0\0"

        def setup(elf, text, f_sym):
            data = elf.section(".data", ours)
            sym = elf.symbol("tbl", data, 0, len(ours))
            elf.rel(text, 0, HI16, sym)
            elf.rel(text, 4, LO16, sym)
            elf.rel(text, 8, LO16, sym)

        obj, retail = build_object({"t_5d7000": ours}, ours_words, retail_words, setup)
        result = audit(obj, retail)
        self.assertEqual(result["skipped"], [])
        self.assertEqual([r.target for r in result["references"]], [0, 4])
        self.assertEqual({r.retail_start for r in result["references"]}, {dest})
        self.assertEqual(result["findings"], [])

    def test_a_lo_without_a_hi_is_reported_unresolved(self):
        def setup(elf, text, f_sym):
            data = elf.section(".data", b"abc\0")
            sym = elf.symbol("tbl", data, 0, 4)
            elf.rel(text, 4, LO16, sym)

        obj, retail = build_object({}, [word(0, 0), word(0x2484, 0)], [word(0, 0), word(0x2484, 0x10)], setup)
        result = audit(obj, retail)
        self.assertEqual(result["references"], [])
        self.assertEqual(len(result["skipped"]), 1)


class FloatTests(unittest.TestCase):
    def literal_case(self, ours, retail_bytes, section=".lit4", dest=0x7CB100):
        ours_words = [word(0xC784, 0), word(0, 0)]
        retail_words = [word(0xC784, gp_imm(dest)), word(0, 0)]

        def setup(elf, text, f_sym):
            data = elf.section(section, ours, flags=0x10000003, align=len(ours))
            sym = elf.symbol("@7", data, 0, len(ours))
            elf.rel(text, 0, LITERAL, sym)

        return build_object({f"data_{dest:x}": retail_bytes}, ours_words, retail_words, setup)

    def test_equal_float(self):
        data = struct.pack("<f", 3.14159274)
        obj, retail = self.literal_case(data, data)
        self.assertEqual(audit(obj, retail)["findings"], [])

    def test_wrong_float(self):
        obj, retail = self.literal_case(struct.pack("<f", 1.0), struct.pack("<f", 2.0))
        (finding,) = audit(obj, retail)["findings"]
        self.assertEqual(finding["literal"], "@7")

    def test_the_high_word_of_a_double_is_compared(self):
        # verify.py's literal check reads 4 bytes of a pooled constant; a double has 8
        ours = struct.pack("<d", 1.5)
        theirs = struct.pack("<d", 2.5)
        self.assertEqual(ours[:4], theirs[:4])
        obj, retail = self.literal_case(ours, theirs, section=".lit8")
        (finding,) = audit(obj, retail)["findings"]
        self.assertGreaterEqual(finding["offset"], 4)


class WhichRelocationsTests(unittest.TestCase):
    def case(self, symbol_setup, rtype=GPREL16):
        ours_words = [word(0x2784, 0), word(0, 0)]
        retail_words = [word(0x2784, gp_imm(0x7CB000)), word(0, 0)]

        def setup(elf, text, f_sym):
            sym = symbol_setup(elf, text)
            elf.rel(text, 0, rtype, sym)

        return build_object({"data_7cb000": b"zzzz\0\0\0\0"}, ours_words, retail_words, setup)

    def test_an_external_symbol_is_not_a_literal_of_this_object(self):
        obj, retail = self.case(lambda elf, text: elf.symbol("gElsewhere", 0, 0, 4, bind=1))
        result = audit(obj, retail)
        self.assertEqual((result["findings"], result["references"]), ([], []))

    def test_bss_has_no_initialiser_to_be_wrong(self):
        def make(elf, text):
            bss = elf.section(".sbss", b"", kind=SHT_NOBITS, flags=0x10000003, size=4)
            return elf.symbol("gCounter", bss, 0, 4, bind=1)

        obj, retail = self.case(make)
        self.assertEqual(audit(obj, retail)["references"], [])

    def test_a_function_symbol_is_code_not_data(self):
        obj, retail = self.case(lambda elf, text: elf.symbol("g", text, 0, 8, kind=STT_FUNC, bind=1),
                                rtype=GPREL16)
        self.assertEqual(audit(obj, retail)["references"], [])

    def test_a_non_gp_reference_to_data_with_gp_offsets_still_resolves(self):
        def make(elf, text):
            data = elf.section(".sdata", b"zzzz\0\0\0\0", flags=0x10000003)
            return elf.symbol("sMessage", data, 0, 8)

        obj, retail = self.case(make)
        result = audit(obj, retail)
        self.assertEqual(result["findings"], [])
        self.assertEqual(result["references"][0].literal.name, "sMessage")

    def test_a_static_in_a_shared_section_uses_its_value_and_size(self):
        def make(elf, text):
            data = elf.section(".data", b"AAAA\0\0\0\0zzzz\0\0\0\0", flags=0x3)
            elf.symbol("first", data, 0, 8)
            return elf.symbol("second", data, 8, 8)

        ours_words = [word(0x2784, 0), word(0, 0)]
        retail_words = [word(0x2784, gp_imm(0x7CB000)), word(0, 0)]

        def setup(elf, text, f_sym):
            elf.rel(text, 0, GPREL16, make(elf, text))

        obj, retail = build_object({"data_7cb000": b"zzzz\0\0\0\0"}, ours_words, retail_words, setup)
        result = audit(obj, retail)
        self.assertEqual(result["findings"], [])
        self.assertEqual(result["references"][0].literal.start, 8)


class PointerTableTests(unittest.TestCase):
    TABLE = 0x5D7000
    STR_A, STR_B = 0x5D7100, 0x5D7110

    def case(self, retail_a=b"alpha\0", retail_b=b"beta\0", words=None, follow=True):
        """f loads `tbl` (two pointers to the strings `a`, `b`), via lui/addiu."""
        ours_words = [word(0x3C04, 0), word(0x2484, 0), word(0, 0)]
        retail_words = [word(0x3C04, 0x5D), word(0x2484, self.TABLE & 0xFFFF), word(0, 0)]
        if words is None:
            words = (self.STR_A, self.STR_B)

        def setup(elf, text, f_sym):
            str_a = elf.section(".data", b"alpha\0", align=4)
            sym_a = elf.symbol("@10", str_a, 0, 6)
            str_b = elf.section(".data", b"beta\0", align=4)
            sym_b = elf.symbol("@11", str_b, 0, 5)
            table = elf.section(".data", bytes(8), align=4)
            sym_t = elf.symbol("tbl", table, 0, 8)
            elf.rel(table, 0, R32, sym_a)
            elf.rel(table, 4, R32, sym_b)
            elf.rel(text, 0, HI16, sym_t)
            elf.rel(text, 4, LO16, sym_t)

        ranges = {f"table_{self.TABLE:x}": struct.pack("<II", *words),
                  f"a_{self.STR_A:x}": retail_a, f"b_{self.STR_B:x}": retail_b}
        obj, retail = build_object(ranges, ours_words, retail_words, setup)
        return audit(obj, retail, follow)

    def test_the_relocated_words_are_not_compared_and_the_strings_match(self):
        self.assertEqual(self.case()["findings"], [])

    def test_a_wrong_string_behind_a_table_is_found_through_it(self):
        (finding,) = self.case(retail_b=b"bets\0")["findings"]
        self.assertEqual(finding["literal"], "@11")
        self.assertEqual(finding["via"], "tbl+0x4")
        self.assertEqual(finding["offset"], 3)
        self.assertIn("via tbl+0x4", L.describe(finding))

    def test_no_follow_leaves_the_table_words_alone(self):
        self.assertEqual(self.case(retail_b=b"bets\0", follow=False)["findings"], [])

    def test_a_pointer_where_retail_has_null(self):
        (finding,) = self.case(words=(self.STR_A, 0))["findings"]
        self.assertTrue(finding["pointer"])
        self.assertEqual(finding["offset"], 4)
        self.assertIn("retail NULL", L.describe(finding))

    def test_a_pointer_that_retail_points_somewhere_unmapped(self):
        (finding,) = self.case(words=(self.STR_A, 0x1234))["findings"]
        self.assertTrue(finding["unmapped"])

    def test_a_table_that_points_at_itself_terminates(self):
        ours_words = [word(0x3C04, 0), word(0x2484, 0), word(0, 0)]
        retail_words = [word(0x3C04, 0x5D), word(0x2484, 0x7000), word(0, 0)]

        def setup(elf, text, f_sym):
            table = elf.section(".data", bytes(4), align=4)
            sym_t = elf.symbol("loop", table, 0, 4)
            elf.rel(table, 0, R32, sym_t)
            elf.rel(text, 0, HI16, sym_t)
            elf.rel(text, 4, LO16, sym_t)

        obj, retail = build_object({"t_5d7000": struct.pack("<I", 0x5D7000)}, ours_words, retail_words, setup)
        self.assertEqual(audit(obj, retail)["findings"], [])

    def test_a_pointer_to_code_is_left_to_verify(self):
        ours_words = [word(0x3C04, 0), word(0x2484, 0), word(0, 0)]
        retail_words = [word(0x3C04, 0x5D), word(0x2484, 0x7000), word(0, 0)]

        def setup(elf, text, f_sym):
            table = elf.section(".data", bytes(4), align=4)
            sym_t = elf.symbol("callbacks", table, 0, 4)
            elf.rel(table, 0, R32, f_sym)
            elf.rel(text, 0, HI16, sym_t)
            elf.rel(text, 4, LO16, sym_t)

        obj, retail = build_object({"t_5d7000": struct.pack("<I", 0x200000)}, ours_words, retail_words, setup)
        self.assertEqual(audit(obj, retail)["findings"], [])


class SectionSymbolTests(unittest.TestCase):
    """ee-gcc names `.rodata` + addend: no per-string symbol."""

    def case(self, rodata, retail_bytes, offset, named=()):
        ours_words = [word(0x3C04, 0), word(0x2484, offset), word(0, 0)]
        dest = 0x5C0000
        retail_words = [word(0x3C04, 0x5C), word(0x2484, offset), word(0, 0)]

        def setup(elf, text, f_sym):
            ro = elf.section(".rodata", rodata, flags=SHF_ALLOC, align=8)
            section_sym = elf.symbol("", ro, 0, 0, kind=STT_SECTION)
            for name, value, size in named:
                elf.symbol(name, ro, value, size)
            elf.rel(text, 0, HI16, section_sym)
            elf.rel(text, 4, LO16, section_sym)

        return build_object({f"ro_{dest:x}": retail_bytes}, ours_words, retail_words, setup)

    ROD = b"FORM\0\0\0\0AIFF\0\0\0\0"

    def test_an_anonymous_string_runs_to_its_terminator(self):
        obj, retail = self.case(self.ROD, self.ROD, 8)
        result = audit(obj, retail)
        self.assertEqual(result["findings"], [])
        self.assertEqual(result["references"][0].literal.name, ".rodata+0x8")
        self.assertEqual(result["references"][0].literal.size, 5)

    def test_a_wrong_anonymous_string(self):
        obj, retail = self.case(self.ROD, b"FORM\0\0\0\0WAVE\0\0\0\0", 8)
        (finding,) = audit(obj, retail)["findings"]
        self.assertEqual((finding["literal"], finding["offset"]), (".rodata+0x8", 0))

    def test_a_covering_symbol_gives_the_extent(self):
        data = b"\1\0\0\0\2\0\0\0\3\0\0\0\4\0\0\0"
        obj, retail = self.case(data, b"\1\0\0\0\2\0\0\0\3\0\0\0\5\0\0\0", 4, named=[("tbl", 0, 16)])
        (finding,) = audit(obj, retail)["findings"]
        self.assertEqual((finding["literal"], finding["offset"]), ("tbl", 12))

    def test_a_double_followed_by_a_string_is_two_literals(self):
        # `.rodata` = 0.8 (printable-looking bytes) then a string: the second reference bounds the first
        dest = 0x5C0000
        double = struct.pack("<d", 0.8)
        rodata = double + b"E2001 start: \0\0\0\0"
        ours_words = [word(0x3C04, 0), word(0x2484, 0), word(0x3C05, 0), word(0x24A5, 8), word(0, 0)]
        retail_words = [word(0x3C04, 0x5C), word(0x2484, 0), word(0x3C05, 0x5C), word(0x24A5, 8), word(0, 0)]

        def setup(elf, text, f_sym):
            ro = elf.section(".rodata", rodata, flags=SHF_ALLOC, align=8)
            section_sym = elf.symbol("", ro, 0, 0, kind=STT_SECTION)
            for offset in (0, 4, 8, 12):
                elf.rel(text, offset, HI16 if offset % 8 == 0 else LO16, section_sym)

        obj, retail = build_object({f"ro_{dest:x}": rodata}, ours_words, retail_words, setup)
        result = audit(obj, retail)
        self.assertEqual([r.literal.size for r in result["references"]], [8, 14])
        self.assertEqual(result["findings"], [])
        obj, retail = build_object({f"ro_{dest:x}": double + b"E2001 stoop: \0\0\0\0"},
                                   ours_words, retail_words, setup)
        (finding,) = audit(obj, retail)["findings"]
        self.assertEqual((finding["literal"], finding["offset"]), (".rodata+0x8", 8))

    def test_a_non_string_ends_at_the_next_symbol(self):
        data = b"\1\0\0\0\2\0\0\0\3\0\0\0\4\0\0\0"
        obj, retail = self.case(data, data, 0, named=[("next", 8, 8)])
        self.assertEqual(audit(obj, retail)["references"][0].literal.size, 8)


class ReportTests(unittest.TestCase):
    def test_only_match_rows_with_a_data_reference_are_audited(self):
        defined = {"shndx": 5, "sym_type": 1}
        external = {"shndx": 0, "sym_type": 1}
        code = {"shndx": 3, "sym_type": 2}
        mk = lambda status, record, rtype=GPREL16: {  # noqa: E731
            "status": status, "relocations": [{"r_type": rtype, "symbol_record": record}]}
        self.assertTrue(L.wants_audit(mk("MATCH", defined)))
        self.assertFalse(L.wants_audit(mk("NONMATCHING", defined)))
        self.assertFalse(L.wants_audit(mk("MATCH", external)))
        self.assertFalse(L.wants_audit(mk("MATCH", code)))
        self.assertFalse(L.wants_audit(mk("MATCH", defined, rtype=4)))
        self.assertFalse(L.wants_audit({"status": "MATCH"}))

    def test_a_report_that_no_longer_describes_the_source_is_stale(self):
        obj, retail = gp_string_case(b"hello\0", b"hello\0")
        row = {"addr": f"{FUNC_ADDR:08x}", "name": "f", "file": "src/x.c", "window": 8,
               "relocations": [{"offset": 0, "r_type": GPREL16, "symbol": "@1"}]}
        results, stale = L.audit_unit(obj, [row], retail, GP)
        self.assertEqual((len(results), stale), (1, []))
        # an edit elsewhere renumbers the anonymous @N literals: still the same report
        row["relocations"] = [{"offset": 0, "r_type": GPREL16, "symbol": "@2"}]
        results, stale = L.audit_unit(obj, [row], retail, GP)
        self.assertEqual((len(results), stale), (1, []))
        for changed in ({"offset": 4, "r_type": GPREL16, "symbol": "@1"},
                        {"offset": 0, "r_type": LO16, "symbol": "@1"},
                        {"offset": 0, "r_type": GPREL16, "symbol": "sNamed"}):
            results, stale = L.audit_unit(obj, [dict(row, relocations=[changed])], retail, GP)
            self.assertEqual(results, [])
            self.assertEqual(stale[0][1], "relocations differ from a fresh compile")
        results, stale = L.audit_unit(obj, [dict(row, name="gone")], retail, GP)
        self.assertEqual(stale[0][1], "no symbol in a fresh compile")

    def test_a_function_that_no_longer_matches_retail_is_stale_not_audited(self):
        obj, retail = gp_string_case(b"hello\0", b"hello\0")
        # retail's second instruction is not ours: the premise (MATCH) is gone
        retail.ranges[FUNC_ADDR] = word(0x2784, gp_imm(0x7CB000)) + word(0x2402, 1) + bytes(16)
        row = {"addr": f"{FUNC_ADDR:08x}", "name": "f", "file": "src/x.c", "window": 8}
        results, stale = L.audit_unit(obj, [row], retail, GP)
        self.assertEqual(results, [])
        self.assertIn("no longer matches retail (normalized_diff", stale[0][1])

    def test_the_finding_line_names_file_function_and_address(self):
        row = {"file": "src\\Camp\\h_camp.c", "name": "h_camp_getFoo", "addr": "0011a810"}
        line = L.finding_line(row, dict(literal="@52", offset=0, count=7, ours=b"Slacker\0",
                                        retail=b"Charisma\0", retail_start=0))
        self.assertEqual(
            line, 'src\\Camp\\h_camp.c h_camp_getFoo @0011a810: literal @52 differs at +0x0 '
                  '(ours "Slacker" retail "Charisma"; 7 byte(s) differ)')

    def test_render_escapes_what_a_c_source_would(self):
        self.assertEqual(L.render(b'say "hi"\\n\n\0'), '"say \\"hi\\"\\\\n\\n"')
        self.assertEqual(L.render(b"\x81\x82a\0"), '"\\x81\\x82a"')
        long_text = L.render(b"x" * 200 + b"\0", 100)
        self.assertTrue(long_text.startswith('"...x') and long_text.endswith('x..."'))


class AuditReportTests(unittest.TestCase):
    @staticmethod
    def candidate(file, name):
        record = {"shndx": 5, "sym_type": 1}
        return {"file": file, "name": name, "addr": "00200000", "status": "MATCH",
                "relocations": [{"r_type": GPREL16, "symbol_record": record}]}

    def run_report(self, rows, **kwargs):
        calls = []

        def fake_task(args):
            unit, unit_rows = args[0], args[1]
            calls.append((unit, sorted(r["name"] for r in unit_rows)))
            if unit.endswith("broken.c"):
                return unit, None, [], "compile failed"
            return unit, [], [(unit_rows[0], "stale")] if unit.endswith("old.c") else [], None

        # these rows name CRI units too: the compiler check is about the filters here, not about ee-gcc
        # (tests/test_verify_skipped.py covers a unit whose compiler is not configured)
        with mock.patch.object(L, "_unit_task", fake_task),                 mock.patch.object(L.V.TC, "compiler_unavailable", return_value=None):
            return L.audit_report(rows, {}, None, GP, jobs=2, **kwargs), sorted(calls)

    def test_rows_are_grouped_by_unit_and_non_candidates_are_dropped(self):
        rows = [self.candidate("src\\a.c", "f1"), self.candidate("src\\a.c", "f2"),
                self.candidate("src\\b.c", "g"),
                dict(self.candidate("src\\c.c", "h"), status="NONMATCHING"),
                {"file": "src\\d.c", "name": "k", "addr": "00200000", "status": "MATCH"}]
        result, calls = self.run_report(rows)
        self.assertEqual(calls, [("src\\a.c", ["f1", "f2"]), ("src\\b.c", ["g"])])
        self.assertEqual(result["units"], 2)

    def test_first_party_and_file_filters(self):
        rows = [self.candidate("src\\Main\\a.c", "f"), self.candidate("src\\cri\\libadxe\\b.c", "g"),
                self.candidate("src\\sce\\c.c", "h")]
        _result, calls = self.run_report(rows, first_party=True)
        self.assertEqual([unit for unit, _names in calls], ["src\\Main\\a.c"])
        _result, calls = self.run_report(rows, file_filter="libadxe/")
        self.assertEqual([unit for unit, _names in calls], ["src\\cri\\libadxe\\b.c"])

    def test_compile_errors_and_stale_rows_are_collected(self):
        rows = [self.candidate("src\\old.c", "f"), self.candidate("src\\broken.c", "g")]
        result, _calls = self.run_report(rows)
        self.assertEqual(result["errors"], [("src\\broken.c", "compile failed")])
        self.assertEqual([row["name"] for row, _why in result["stale"]], ["f"])


class GateTests(unittest.TestCase):
    def run_main(self, findings, gate, stale=(), errors=()):
        row = {"file": "src/x.c", "name": "f", "addr": "00200000"}
        result = dict(findings=[(row, f) for f in findings], stale=list(stale), errors=list(errors),
                      skipped=[], units=1, functions=1, references=1, literals=1, listing=[], uncompiled={})
        with tempfile.TemporaryDirectory() as td:
            report = Path(td) / "verify.json"
            report.write_text(json.dumps({"results": []}))
            argv = ["--report", str(report)] + (["--gate"] if gate else [])
            with mock.patch.object(L, "audit_report", return_value=result), \
                    mock.patch.object(L, "load_retail", return_value=None), \
                    mock.patch.object(L.V, "load_config", return_value={"retail_elf": "x"}), \
                    mock.patch.object(L.V, "gp_value", return_value=GP), \
                    mock.patch("builtins.print"):
                return L.main(argv)

    FINDING = dict(literal="@1", offset=0, count=1, ours=b"a\0", retail=b"b\0", retail_start=0)

    def test_clean_run_passes_the_gate(self):
        self.assertEqual(self.run_main([], gate=True), 0)

    def test_a_mismatch_fails_only_with_gate(self):
        self.assertEqual(self.run_main([self.FINDING], gate=True), 1)
        self.assertEqual(self.run_main([self.FINDING], gate=False), 0)

    def test_a_stale_report_or_compile_error_fails_the_gate(self):
        row = {"file": "src/x.c", "name": "f", "addr": "00200000"}
        self.assertEqual(self.run_main([], gate=True, stale=[(row, "why")]), 1)
        self.assertEqual(self.run_main([], gate=True, errors=[("src/x.c", "boom")]), 1)


if __name__ == "__main__":
    unittest.main()
