"""Minimal VCDIFF (RFC 3284) decoder for xdelta3 patches without secondary compression.

Usage: python vcdiff.py source.iso patch.xdelta output.iso
Streams the source file; only the current target window is held in memory.
"""
import mmap
import struct
import sys
import zlib


def build_code_table():
    # RFC 3284 section 5.6 default instruction code table.
    NOOP, ADD, RUN, COPY = 0, 1, 2, 3
    table = [((RUN, 0, 0), (NOOP, 0, 0))]
    table += [((ADD, s, 0), (NOOP, 0, 0)) for s in range(0, 18)]
    for mode in range(9):
        table.append(((COPY, 0, mode), (NOOP, 0, 0)))
        table += [((COPY, s, mode), (NOOP, 0, 0)) for s in range(4, 19)]
    for mode in range(6):
        for add in range(1, 5):
            for copy in range(4, 7):
                table.append(((ADD, add, 0), (COPY, copy, mode)))
    for mode in range(6, 9):
        for add in range(1, 5):
            table.append(((ADD, add, 0), (COPY, 4, mode)))
    for mode in range(9):
        table.append(((COPY, 4, mode), (ADD, 1, 0)))
    assert len(table) == 256
    return table


CODE_TABLE = build_code_table()


class Reader:
    def __init__(self, data, pos=0):
        self.data, self.pos = data, pos

    def byte(self):
        b = self.data[self.pos]
        self.pos += 1
        return b

    def varint(self):
        value = 0
        while True:
            b = self.byte()
            value = (value << 7) | (b & 0x7F)
            if not b & 0x80:
                return value

    def take(self, n):
        out = self.data[self.pos:self.pos + n]
        if len(out) != n:
            raise EOFError("Truncated VCDIFF")
        self.pos += n
        return out


def decode(source_path, patch_path, output_path):
    with open(patch_path, "rb") as f:
        patch = f.read()
    r = Reader(patch)
    if r.take(4) != b"\xd6\xc3\xc4\x00":
        raise ValueError("Not VCDIFF")
    hdr = r.byte()
    if hdr & 0x01:
        raise ValueError("Secondary compression is not supported")
    if hdr & 0x02:
        raise ValueError("Custom code tables are not supported")
    if hdr & 0x04:
        r.take(r.varint())
    src = open(source_path, "rb")
    src_map = mmap.mmap(src.fileno(), 0, access=mmap.ACCESS_READ)
    out = open(output_path, "wb")
    written = 0
    windows = 0
    try:
        while r.pos < len(patch):
            win = r.byte()
            if win & 0x03 == 0x03:
                raise ValueError("Window with both source and target segment")
            seg = b""
            if win & 0x01:
                seg_len, seg_pos = r.varint(), r.varint()
                if seg_pos + seg_len > len(src_map):
                    raise ValueError("Source shorter than patch expects")
                seg = memoryview(src_map)[seg_pos:seg_pos + seg_len]
            elif win & 0x02:
                seg_len, seg_pos = r.varint(), r.varint()
                with open(output_path, "rb") as done:
                    out.flush()
                    done.seek(seg_pos)
                    seg = done.read(seg_len)
            r.varint()  # delta encoding length
            target_len = r.varint()
            if r.byte():
                raise ValueError("Compressed delta sections are not supported")
            data_len, inst_len, addr_len = r.varint(), r.varint(), r.varint()
            checksum = struct.unpack(">I", r.take(4))[0] if win & 0x04 else None
            data = Reader(r.take(data_len))
            inst = Reader(r.take(inst_len))
            addr = Reader(r.take(addr_len))

            target = bytearray()
            near = [0, 0, 0, 0]
            near_i = 0
            same = [0] * (3 * 256)
            seg_n = len(seg)

            def do(kind, size, mode):
                nonlocal near_i
                if kind == 0:
                    return
                if size == 0:
                    size = inst.varint()
                if kind == 1:
                    target.extend(data.take(size))
                elif kind == 2:
                    target.extend(bytes([data.byte()]) * size)
                else:
                    here = seg_n + len(target)
                    if mode == 0:
                        a = addr.varint()
                    elif mode == 1:
                        a = here - addr.varint()
                    elif mode < 6:
                        a = near[mode - 2] + addr.varint()
                    else:
                        a = same[(mode - 6) * 256 + addr.byte()]
                    near[near_i] = a
                    near_i = (near_i + 1) % 4
                    same[a % (3 * 256)] = a
                    if a + size <= seg_n:
                        target.extend(seg[a:a + size])
                    else:
                        for i in range(size):
                            p = a + i
                            target.append(seg[p] if p < seg_n else target[p - seg_n])

            while inst.pos < len(inst.data):
                first, second = CODE_TABLE[inst.byte()]
                do(*first)
                do(*second)
            if len(target) != target_len:
                raise ValueError(f"Window {windows}: size {len(target)} != {target_len}")
            if checksum is not None and zlib.adler32(target) != checksum:
                raise ValueError(f"Window {windows}: Adler-32 mismatch")
            out.write(target)
            written += len(target)
            windows += 1
            if windows % 64 == 0:
                print(f"\r{written >> 20} MiB", end="", flush=True)
    finally:
        seg = None
        src_map.close()
        src.close()
        out.close()
    print(f"\rwindows={windows} bytes={written}")


if __name__ == "__main__":
    decode(*sys.argv[1:4])
