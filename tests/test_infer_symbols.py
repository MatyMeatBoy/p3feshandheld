import struct
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import infer_symbols as I  # noqa: E402

HI16, LO16, LITERAL = 5, 6, 8


def words(*ws):
    return struct.pack("<" + "I" * len(ws), *ws)


def rel(offset, kind, name, size=12):
    return dict(offset=offset, r_type=kind, symbol=name, symbol_record=dict(name=name, size=size, shndx=0))


class FakeObj:
    symbols = []

    def __init__(self, body, rels):
        self._fn = (body, rels)

    def function(self, name):
        return self._fn


class FakeRetail:
    def __init__(self, window):
        self.window = window

    def bytes_at(self, addr, n):
        return self.window[:n]


MARKER = dict(name="fn", addr=0x100000, asm=None, nonmatching=False, stub=False)


def noop_literal_check(obj, body, rels, win, retail):
    return rels


class InferSymbolsTests(unittest.TestCase):
    def votes(self, body, rels, window, literal_check=noop_literal_check):
        with patch.object(I.V, "check_literal_relocs", side_effect=literal_check):
            return I.votes_for(FakeObj(body, rels), [MARKER], FakeRetail(window), 0x7C0000)

    def test_ld_at_name_and_lwc1_at_name_plus_8_are_one_object(self):
        # lui/ld at the name, lui/lwc1 at name+8: the second carries 8 as its REL addend.
        body = words(0x3C020000, 0xDC430000, 0x3C020000, 0xC4400008)
        window = words(0x3C020068, 0xDC433B38, 0x3C020068, 0xC4403B40)
        rels = [rel(0, HI16, "sAxis"), rel(4, LO16, "sAxis"), rel(8, HI16, "sAxis"), rel(12, LO16, "sAxis")]
        found = self.votes(body, rels, window)["sAxis"]
        self.assertEqual({a for a, _k, _f, _s in found}, {0x683B38})
        self.assertEqual({s for _a, _k, _f, s in found}, {12})
        self.assertEqual(len(found), 2)

    def test_lw_at_name_plus_4_across_a_carry_is_the_same_object(self):
        # name = 0x00688ff8: the +4 word crosses the %hi carry boundary (lui 0x69, lw -0x7fc).
        body = words(0x3C020000, 0x8C430000, 0x3C020000, 0x8C440004)
        window = words(0x3C020069, 0x8C438FF8, 0x3C020069, 0x8C448FFC)
        rels = [rel(0, HI16, "sTable"), rel(4, LO16, "sTable"), rel(8, HI16, "sTable"), rel(12, LO16, "sTable")]
        found = self.votes(body, rels, window)["sTable"]
        self.assertEqual({a for a, _k, _f, _s in found}, {0x688FF8})

    def test_function_with_a_pooled_float_still_votes(self):
        # `lwc1 $f1, lit(gp)` against the unit's own pool: masked only once the literal is value-checked.
        body = words(0x3C020000, 0xDC430000, 0xC7810000)
        window = words(0x3C020068, 0xDC433B38, 0xC78182B0)
        rels = [rel(0, HI16, "sAxis"), rel(4, LO16, "sAxis"), rel(8, LITERAL, "@454", size=0)]

        def check(obj, body, rels, win, retail):
            for r in rels:
                if r["r_type"] == LITERAL:
                    r["literal_ok"] = True
            return rels

        found = self.votes(body, rels, window, literal_check=check)
        self.assertEqual({a for a, _k, _f, _s in found["sAxis"]}, {0x683B38})

    def test_unchecked_pooled_float_keeps_the_function_out(self):
        body = words(0x3C020000, 0xDC430000, 0xC7810000)
        window = words(0x3C020068, 0xDC433B38, 0xC78182B0)
        rels = [rel(0, HI16, "sAxis"), rel(4, LO16, "sAxis"), rel(8, LITERAL, "@454", size=0)]
        self.assertEqual(dict(self.votes(body, rels, window)), {})

    def test_a_function_that_differs_from_retail_does_not_vote(self):
        body = words(0x3C020000, 0xDC430000, 0x24420001)
        window = words(0x3C020068, 0xDC433B38, 0x24420002)
        rels = [rel(0, HI16, "sAxis"), rel(4, LO16, "sAxis")]
        self.assertEqual(dict(self.votes(body, rels, window)), {})


if __name__ == "__main__":
    unittest.main()
