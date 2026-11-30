#!/usr/bin/env python3
"""List a function's local variables and their frame offsets from a `mwccps2 -g` object (DWARF 1 `.debug` section).

    mwccps2 -O2 -g -Iinclude -c src/Battle/btlAction.c -o /tmp/x.o      # compile with -g, otherwise as the build does
    python tools/mdebug_locals.py /tmp/x.o btlActionUpdateStateAttack

Prints `offset  name` for the locals and parameters of the named subroutine. The offsets are the compiler's frame
offsets for the locals (what retail's `N($sp)` displacements are compared with), so declaration-order experiments
can be read off per variable instead of through `tools/frameslots.py`'s anonymous slot map. Variables that live
in registers only have no memory location and are listed as `reg`.
"""
from __future__ import annotations

import struct
import sys
from pathlib import Path

TAG_SUBR = (0x06, 0x14)   # global_subroutine, subroutine
TAG_PARAM = 0x05
TAG_LOCAL = 0x0c
TAG_LEXBLOCK = 0x0b


def sections(data):
    shoff = struct.unpack_from('<I', data, 0x20)[0]
    shentsize, shnum, shstrndx = struct.unpack_from('<HHH', data, 0x2e)
    secs = []
    for i in range(shnum):
        o = shoff + i * shentsize
        name, typ, flags, addr, off, size, link, info, align, entsize = struct.unpack_from('<IIIIIIIIII', data, o)
        secs.append((name, typ, off, size))
    shstr = secs[shstrndx]
    out = []
    for name, typ, off, size in secs:
        end = data.index(b'\0', shstr[2] + name)
        out.append((data[shstr[2] + name:end].decode('latin-1'), typ, off, size))
    return out


def parse_attrs(d, p, end):
    attrs = {}
    while p < end:
        code = struct.unpack_from('<H', d, p)[0]
        p += 2
        at, form = code >> 4, code & 0xf
        if form == 1 or form == 2 or form == 6:
            val = struct.unpack_from('<I', d, p)[0]; p += 4
        elif form == 3:
            n = struct.unpack_from('<H', d, p)[0]; p += 2; val = d[p:p + n]; p += n
        elif form == 4:
            n = struct.unpack_from('<I', d, p)[0]; p += 4; val = d[p:p + n]; p += n
        elif form == 5:
            val = struct.unpack_from('<H', d, p)[0]; p += 2
        elif form == 7:
            val = struct.unpack_from('<Q', d, p)[0]; p += 8
        elif form == 8:
            e = d.index(b'\0', p); val = d[p:e].decode('latin-1'); p = e + 1
        else:
            return attrs
        attrs[at] = val
    return attrs


def location(block):
    # OP_BASEREG(0x02) reg OP_CONST(0x04) off OP_ADD(0x06)  |  OP_REG(0x01) reg  |  OP_ADDR(0x03) addr
    if not isinstance(block, (bytes, bytearray)):
        return '?'
    if block[:1] == b'\x01':
        return 'reg %d' % struct.unpack_from('<I', block, 1)[0]
    if block[:1] == b'\x02' and len(block) >= 10 and block[5:6] == b'\x04':
        return '0x%x' % (struct.unpack_from('<i', block, 6)[0] & 0xffffffff)
    return block.hex()


def main():
    path, func = sys.argv[1], sys.argv[2]
    data = Path(path).read_bytes()
    dbg = [s for s in sections(data) if s[0] == '.debug']
    if not dbg:
        sys.exit('no .debug section (compile with -g)')
    in_func = False
    for _, _, off, size in dbg:
        if scan(data[off:off + size], func):
            in_func = True
            break
    if not in_func:
        sys.exit('subroutine %s not found' % func)


def scan(d, func):
    p = 0
    in_func = False
    depth = 0
    while p + 6 <= len(d):
        ln = struct.unpack_from('<I', d, p)[0]
        if ln < 4:
            # null sibling terminator
            if in_func:
                depth -= 1
                if depth < 0:
                    break
            p += max(ln, 4)
            continue
        tag = struct.unpack_from('<H', d, p + 4)[0]
        attrs = parse_attrs(d, p + 6, p + ln)
        name = attrs.get(0x03)
        if not in_func and tag in TAG_SUBR and name == func:
            in_func = True
            depth = 0
            print('%s' % func)
        elif in_func:
            if tag in (TAG_PARAM, TAG_LOCAL) and name:
                print('%-6s %-10s %s' % ('param' if tag == TAG_PARAM else 'local', location(attrs.get(0x02)), name))
        p += ln
    return in_func


if __name__ == '__main__':
    main()
