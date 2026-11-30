"""m2c_decompile: jump tables read from the retail image, case labels, end to end."""
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import m2c_decompile as m2c

BASE = 0x00100000
TABLE = 0x00200000


def make_elf(table_va: int, words: list[int], extra: bytes = b"") -> bytes:
    """A 32-bit LE ELF with one PT_LOAD that maps `words` (then `extra`) at `table_va`."""
    payload = b"".join(struct.pack("<I", word) for word in words) + extra
    header = bytearray(52)
    header[:4] = b"\x7fELF"
    header[4], header[5] = 1, 1
    struct.pack_into("<I", header, 0x1C, 52)           # e_phoff
    struct.pack_into("<HH", header, 0x2A, 32, 1)       # e_phentsize, e_phnum
    phdr = struct.pack("<IIIIIIII", 1, 0x100, table_va, table_va, len(payload), len(payload), 4, 0x10)
    return bytes(header) + phdr + b"\0" * (0x100 - 52 - 32) + payload


def build_asm(with_default_label: bool = True) -> list[str]:
    """A three-case switch the way the split assembly prints it (case bodies unlabelled)."""
    rows = [
        ("glabel func_00100000", None),
        ("sltiu      $1, $4, 0x3", BASE + 0x00),
        ("beqz       $1, .L0010004C", BASE + 0x04),
        ("nop", BASE + 0x08),
        ("lui        $3, %hi(jtbl_00200000)", BASE + 0x0C),
        ("addiu      $3, $3, %lo(jtbl_00200000)", BASE + 0x10),
        ("sll        $2, $4, 2", BASE + 0x14),
        ("addu       $2, $2, $3", BASE + 0x18),
        ("lw         $2, 0x0($2)", BASE + 0x1C),
        ("jr         $2", BASE + 0x20),
        ("nop", BASE + 0x24),
    ]
    for case, value in enumerate((0x10, 0x20, 0x30)):
        at = BASE + 0x28 + 0x0C * case
        rows += [
            (f"addiu      $2, $0, 0x{value:X}", at),
            ("b          .L0010004C", at + 4),
            ("nop", at + 8),
        ]
    rows += [("  .L0010004C:", None), ("jr         $31", BASE + 0x4C), ("nop", BASE + 0x50)]
    lines = []
    for text, address in rows:
        if address is None:
            lines.append(text + "\n")
        elif text.startswith("glabel"):
            lines.append(text + "\n")
        else:
            lines.append(f"    /* {address - BASE:X} {address:08X} 00000000 */  {text}\n")
    return lines


TARGETS = [BASE + 0x28, BASE + 0x34, BASE + 0x40]


class JumpTableTests(unittest.TestCase):
    def test_image_reads_mapped_words_only(self):
        image = m2c.Image(make_elf(TABLE, [1, 2]))
        self.assertEqual(image.word(TABLE), 1)
        self.assertEqual(image.word(TABLE + 4), 2)
        self.assertIsNone(image.word(TABLE + 8))
        self.assertIsNone(image.word(TABLE - 4))

    def test_table_sized_by_the_sltiu_bound(self):
        # a fourth word that also lands inside the function must not be taken
        image = m2c.Image(make_elf(TABLE, TARGETS + [BASE + 0x4C]))
        self.assertEqual(m2c.jump_tables(build_asm(), image), {"jtbl_00200000": TARGETS})

    def test_table_sized_by_scanning_without_a_bound(self):
        lines = [line for line in build_asm() if "sltiu" not in line]
        image = m2c.Image(make_elf(TABLE, TARGETS, extra=struct.pack("<I", 0xDEADBEEF)))
        self.assertEqual(m2c.jump_tables(lines, image), {"jtbl_00200000": TARGETS})

    def test_adjacent_tables_stop_at_the_next_symbol(self):
        lines = build_asm()
        lines.insert(5, f"    /* 0 {BASE + 0x0C:08X} 00000000 */  lui $5, %hi(jtbl_00200008)\n")
        image = m2c.Image(make_elf(TABLE, TARGETS + [TARGETS[0]]))
        tables = m2c.jump_tables([line.replace("sltiu", "xori") for line in lines], image)
        self.assertEqual(tables["jtbl_00200000"], TARGETS[:2])
        self.assertEqual(tables["jtbl_00200008"], [TARGETS[2], TARGETS[0]])

    def test_case_labels_and_tables_are_added_once(self):
        image = m2c.Image(make_elf(TABLE, TARGETS))
        out = "".join(m2c.add_jump_tables(build_asm(), image))
        for target in TARGETS:
            self.assertEqual(out.count(f".L{target:08X}:"), 1)
            self.assertIn(f".word .L{target:08X}", out)
        self.assertEqual(out.count(".L0010004C:"), 1)  # already labelled in the split assembly
        self.assertIn("glabel jtbl_00200000", out)
        # idempotent on a function without a table
        plain = ["glabel f\n", f"    /* 0 {BASE:08X} 00000000 */  jr $31\n", f"    /* 4 {BASE + 4:08X} 00000000 */  nop\n"]
        self.assertEqual(m2c.add_jump_tables(plain, image), plain)


def m2c_runs() -> bool:
    try:
        script = m2c.find_m2c(None)
        return subprocess.run([sys.executable, str(script), "--help"], capture_output=True).returncode == 0
    except SystemExit:
        return False


@unittest.skipUnless(m2c_runs(), "pinned m2c is not installed")
class EndToEndTests(unittest.TestCase):
    def decompile(self, image):
        with tempfile.TemporaryDirectory() as tmp:
            asm = Path(tmp) / "f.s"
            work = Path(tmp) / "out.s"
            asm.write_text("".join(build_asm()))
            m2c.extract_function("func_00100000", [asm], work, image)
            return subprocess.run(
                [sys.executable, str(m2c.find_m2c(None)), "--target", "mipsee-mwcc-c", "-f", "func_00100000", str(work)],
                capture_output=True, text=True,
            )

    def test_switch_decompiles_with_the_table(self):
        result = self.decompile(m2c.Image(make_elf(TABLE, TARGETS)))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("switch", result.stdout)
        self.assertGreaterEqual(result.stdout.count("case "), 2)

    def test_without_the_table_m2c_still_refuses(self):
        result = self.decompile(None)
        self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
