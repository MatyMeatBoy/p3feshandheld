"""List or extract files from an ISO 9660 image (PS2 DVD, 2048-byte sectors).

Usage: python iso9660.py image.iso                 # list the root
       python iso9660.py image.iso NAME out_path   # extract a root file (e.g. SLUS_216.21)
"""
import struct
import sys

SECTOR = 2048


def read(f, lba, size):
    f.seek(lba * SECTOR)
    return f.read(size)


def entries(f, lba, size):
    data = read(f, lba, size)
    pos = 0
    while pos < len(data):
        length = data[pos]
        if length == 0:
            pos = (pos // SECTOR + 1) * SECTOR
            continue
        rec = data[pos:pos + length]
        ext_lba = struct.unpack_from("<I", rec, 2)[0]
        ext_size = struct.unpack_from("<I", rec, 10)[0]
        flags = rec[25]
        name_len = rec[32]
        name = rec[33:33 + name_len].decode("ascii", "replace")
        if name not in ("\x00", "\x01"):
            yield name.split(";")[0], ext_lba, ext_size, bool(flags & 2)
        pos += length


def root(f):
    pvd = read(f, 16, SECTOR)
    if pvd[1:6] != b"CD001":
        raise ValueError("not ISO 9660")
    rec = pvd[156:156 + 34]
    return struct.unpack_from("<I", rec, 2)[0], struct.unpack_from("<I", rec, 10)[0]


def find(f, path):
    lba, size = root(f)
    for part in path.strip("/").split("/"):
        for name, l, s, is_dir in entries(f, lba, size):
            if name.upper() == part.upper():
                lba, size = l, s
                break
        else:
            raise FileNotFoundError(path)
    return lba, size


if __name__ == "__main__":
    with open(sys.argv[1], "rb") as f:
        if len(sys.argv) == 2:
            for name, l, s, d in entries(f, *root(f)):
                print(f"{'D' if d else 'F'} {l:8d} {s:12d} {name}")
        else:
            lba, size = find(f, sys.argv[2])
            with open(sys.argv[3], "wb") as out:
                out.write(read(f, lba, size))
            print(f"{sys.argv[2]} lba={lba} bytes={size}")
