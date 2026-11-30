"""Pair MIPS HI16/LO16 records in ELF relocation-stream order."""


def hi_lo_groups(relocations):
    """Yield (highs, low) for each LO16, including one with no known HI16.

    One LO16 supplies the signed low addend for all pending HI16s of the
    same symbol. Instruction offsets need not be monotonic in the stream.
    Retain the last paired group for extra LO16s that reuse an earlier LUI.
    """
    pending = {}
    paired = {}
    for reloc in relocations:
        kind = reloc.get("r_type", reloc.get("type"))
        if kind not in (5, 6, "R_MIPS_HI16", "R_MIPS_LO16"):
            continue
        key = reloc.get("symbol_index")
        if key is None:
            key = reloc.get("symbol")
        if kind in (5, "R_MIPS_HI16"):
            pending.setdefault(key, []).append(reloc)
        else:
            if key in pending:
                paired[key] = pending.pop(key)
            yield paired.get(key, ()), reloc
