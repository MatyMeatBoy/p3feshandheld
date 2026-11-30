#!/usr/bin/env python3
"""tools/reloc_audit.py: function addresses built with lui/addiu are audited on request."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

import reloc_audit as RA  # noqa: E402


def row(addr, name, relocations, status="MATCH"):
    return {"addr": addr, "name": name, "file": "src/Battle/x.c", "status": status, "relocations": relocations}


def pair(symbol, hi, lo, shndx=0):
    record = {"shndx": shndx}
    return [
        {"offset": 20, "type": "R_MIPS_HI16", "symbol": symbol, "symbol_record": record,
         "retail_imm": hi, "addend": "0x0000"},
        {"offset": 24, "type": "R_MIPS_LO16", "symbol": symbol, "symbol_record": record,
         "retail_imm": lo, "addend": "0x0000"},
    ]


class PointerAuditTests(unittest.TestCase):
    def rows(self, symbol, shndx=0):
        return [row(0x2C1E10, "pred", []), row(0x2C4000, "caller", pair(symbol, "0x002c", "0x1e10", shndx))]

    def test_pairs_follow_symbol(self):
        rels = pair("a", "0x002c", "0x1e10") + pair("b", "0x0010", "0x0000")
        self.assertEqual([h["symbol"] for h, _l in RA.hi_lo_pairs(rels)], ["a", "b"])

    def test_hoisted_hi16_follows_stream_order_and_uses_full_addend(self):
        for base in (0x95AEA0, 0x957FE4):
            with self.subTest(base=hex(base)):
                rels = []
                for hi_offset, lo_offset, addend in ((0, 8, 0x1C), (4, 12, 0x18)):
                    target = base + addend
                    hi, lo = pair("pred", hex((target + 0x8000) >> 16), hex(target & 0xFFFF))
                    hi["offset"], lo["offset"] = hi_offset, lo_offset
                    lo["addend"] = hex(addend)
                    rels.extend((hi, lo))
                self.assertEqual([(hi["offset"], lo["offset"]) for hi, lo in RA.hi_lo_pairs(rels)],
                                 [(0, 8), (4, 12)])
                rows = [row(base, "pred", []), row(0x2C4000, "caller", rels)]
                findings, checked, *_rest = RA.audit(rows, pointers=True)
                self.assertEqual(findings, {})
                self.assertEqual(checked, 2)

    def test_shared_low_addend_then_shared_lui(self):
        hi, lo = pair("pred", "0x002c", "0x1e10")
        second_hi = dict(hi, offset=16)
        extra_lo = dict(lo, offset=28, addend="0x0004", retail_imm="0x1e14")
        rels = [hi, second_hi, lo, extra_lo]
        self.assertEqual([(h["offset"], l["offset"]) for h, l in RA.hi_lo_pairs(rels)],
                         [(20, 24), (16, 24), (20, 28), (16, 28)])
        rows = [row(0x2C1E10, "pred", []), row(0x2C4000, "caller", rels)]
        findings, checked, *_rest = RA.audit(rows, pointers=True)
        self.assertEqual(findings, {})
        self.assertEqual(checked, 4)

    def test_calls_only_by_default(self):
        findings, *_rest = RA.audit(self.rows("someUndefinedName"), pointers=False)
        self.assertEqual(findings, {})

    def test_a_pointer_to_another_function_is_a_finding(self):
        rows = self.rows("func_002c1ed0") + [row(0x2C1ED0, "func_002c1ed0", [])]
        findings, *_rest = RA.audit(rows, pointers=True)
        (hits,) = findings.values()
        self.assertEqual(hits[0][1:], ("func_002c1ed0", 0x2C1ED0, 0x2C1E10))

    def test_a_pointer_to_the_right_function_passes(self):
        findings, *_rest = RA.audit(self.rows("pred"), pointers=True)
        self.assertEqual(findings, {})

    def test_an_undefined_name_no_table_places_is_a_finding(self):
        # a name nothing defines: no config table, no src marker, no alias (symnames fallback)
        findings, *_rest = RA.audit(self.rows("noTableOrSourcePlacesThisName"), pointers=True)
        (hits,) = findings.values()
        self.assertEqual(hits[0][1:], ("noTableOrSourcePlacesThisName", 0, 0x2C1E10))

    def test_data_addresses_are_not_audited(self):
        rows = [row(0x2C4000, "caller", pair("DAT_00697880_abs", "0x0069", "0x7880"))]
        findings, *_rest = RA.audit(rows, pointers=True)
        self.assertEqual(findings, {})


if __name__ == "__main__":
    unittest.main()
