"""Audit call relocations against retail's actual call targets.

`verify.py` MASKS relocation fields when it compares bytes, because the linker
fills them in. That is correct for byte matching, but it means a function can
report MATCH with normalized_diff 0 while its `jal` relocations name a
DIFFERENT function than retail calls. Such a function is byte-identical and
semantically wrong: it would link to the wrong code.

This tool cross-checks every `R_MIPS_26` relocation in a verify report. For each
one it resolves the symbol our object references to an address (via the report's
own name -> address map, the `FUN_xxxxxxxx`/`func_xxxxxxxx` convention, or by
stripping a `#pragma alias` suffix) and compares it with the `retail_target`
the report already records.

    python tools/reloc_audit.py --report build/baselines/W442_gate.json \
        [--out build/wip/reloc_audit.md] [--status MATCH] [--first-party]

**This comparison is only valid for MATCH functions.** `retail_target` is read at
our object's relocation OFFSET. When a function matches, our layout equals
retail's, so that offset names the same instruction in both and the comparison is
exact. When it does not match, our instructions have shifted, the offset lands on
some unrelated retail word, and the "retail target" is meaningless — you will see
impossible addresses like `0x01080060`. The tool therefore defaults to
`--status MATCH`; overriding that produces mostly noise.

`--status MATCH` is the important mode: those are the functions the campaign
currently believes are finished.
"""
import argparse
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

from mips_reloc import hi_lo_groups

THIRD_PARTY_PREFIXES = ("rw/", "cri/", "sce/", "lib/")
THIRD_PARTY_FILES = {"crt0.c", "libc_core.c", "libcdvd.c"}
# `thunk_FUN_xxxxxxxx` encodes the address the thunk JUMPS TO, not its own, so
# it must never be resolved by the naming convention — only by the symbol table.
HEXNAME = re.compile(r"^(?:FUN|func|sub|LAB)_([0-9a-fA-F]{8})")
# data symbols named after their address (`D_006971b0`) resolve the same way for address constants
DATANAME = re.compile(r"^D_([0-9a-fA-F]{8})(?:_\w+)?$")
# `#pragma alias` variants share the aliased symbol's address; strip the suffix.
ALIAS_SUFFIX = re.compile(
    r"_(?:abs|sda|ptr|typed|u32|u64|s16|s32|i|f|y2|y3|i2f1i3f3|[0-9a-fA-F]{4,8}|\d+)$")


def is_third_party(rel_file):
    norm = rel_file.replace("\\", "/")
    if norm.startswith("src/"):
        norm = norm[len("src/"):]
    return norm in THIRD_PARTY_FILES or norm.startswith(THIRD_PARTY_PREFIXES)


def addr_value(addr):
    """Report addresses are hex strings; some rows carry the integer."""
    return addr if isinstance(addr, int) else int(addr, 16)


def config_symbols(root=None):
    """name -> address of the symbol tables the build links against (config/symbol_addrs.txt,
    config/symbols_recovered.txt and config/symbol_aliases.txt): a name there is a real symbol
    even when no verify row defines it."""
    root = Path(root) if root else Path(__file__).resolve().parents[1]
    out = {}
    for name in ("symbol_addrs.txt", "symbols_recovered.txt"):
        path = root / "config" / name
        if not path.is_file():
            continue
        for line in path.read_text(errors="replace").splitlines():
            m = re.match(r"\s*([A-Za-z_.$][\w.$]*)\s*=\s*(0[xX][0-9A-Fa-f]+|\d+)\s*;", line)
            if m:
                out.setdefault(m.group(1), int(m.group(2), 0))
    return out


def link_names(names):
    """Resolve names the config tables miss through tools/symnames.py, the linker's own chain
    (marked src functions, symbol_aliases.txt, address-spelling names, gp names)."""
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import symnames
    out = {}
    for name in names:
        try:
            addr = symnames.name_address(name)
        except Exception:
            addr = None
        if addr is not None:
            out[name] = addr
    return out


def resolver(name2addr):
    """name -> address: the report's own names, the `FUN_xxxxxxxx`/`func_xxxxxxxx`
    convention, or the name with a `#pragma alias` suffix stripped; None when unknown."""
    def resolve(sym):
        if not sym or sym.startswith("@"):
            return None
        if sym in name2addr:
            return name2addr[sym]
        m = HEXNAME.match(sym)
        if m:
            return int(m.group(1), 16)
        m = DATANAME.match(sym)
        if m:
            return int(m.group(1), 16)
        base = ALIAS_SUFFIX.sub("", sym)
        if base != sym:
            if base in name2addr:
                return name2addr[base]
            m = HEXNAME.match(base)
            if m:
                return int(m.group(1), 16)
        return None
    return resolve


# Names that legitimately resolve to no address: absolute/section symbols and the
# compiler's own builtins are not functions the image has to place.
NOT_A_FUNCTION = ("__builtin_", "_gp", "_GLOBAL_OFFSET_TABLE_")


def undefined_name(rel):
    """True when REL names an undefined symbol that should have an address."""
    record = rel.get("symbol_record") or {}
    if record.get("shndx") != 0:          # defined in the object: it has a section
        return False
    name = rel.get("symbol") or ""
    if not name or name.startswith(NOT_A_FUNCTION):
        return False
    if name.startswith("func_0x") or name.startswith("0x"):
        return False
    return True


def _signed16(value):
    return value - 0x10000 if value & 0x8000 else value


def hi_lo_pairs(relocations):
    """Stream-order pairs whose retail immediates were recorded by verify.py."""
    for highs, lo in hi_lo_groups(relocations):
        if lo.get("retail_imm") is None:
            continue
        for hi in highs:
            if hi.get("retail_imm") is not None:
                yield hi, lo


def audit(rows, status="MATCH", first_party=False, extra_names=None, pointers=False):
    """Cross-check every R_MIPS_26 call of the `rows` (verify.py result rows); with `pointers`, also
    every HI16/LO16 pair that builds the address of a function (a callback, a table slot).

    -> (findings, checked, unresolved, addr2names); findings maps
    (file, addr, name, status) to a list of (offset, our symbol, our address,
    retail target).  `extra_names` adds name -> address pairs for symbols the rows
    do not define (a per-file audit resolves callees living in other files).

    A name that resolves to no address at all is the initBootChainStart failure mode:
    verify.py masks the relocation field, the function matches, and the object calls
    something the image cannot place.  It is reported like a wrong target (our address
    None) and fails the gate."""
    name2addr = dict(config_symbols())
    name2addr.update(extra_names or {})
    wanted = set()
    for r in rows:
        for rel in r.get("relocations") or []:
            if rel.get("symbol"):
                wanted.add(rel["symbol"])
        for hi, lo in hi_lo_pairs(r.get("relocations") or []) if pointers else []:
            if hi.get("symbol"):
                wanted.add(hi["symbol"])
    name2addr.update(link_names(sorted(wanted - set(name2addr))))
    for r in rows:
        name2addr.setdefault(r["name"], addr_value(r["addr"]))

    resolve = resolver(name2addr)

    addr2names = defaultdict(list)
    for n, a in name2addr.items():
        addr2names[a].append(n)
    function_addrs = {addr_value(r["addr"]) for r in rows}

    findings = {}
    checked = unresolved = 0
    for r in rows:
        if status and r["status"] != status:
            continue
        if first_party and is_third_party(r["file"]):
            continue
        hits = []
        for hi, lo in (hi_lo_pairs(r.get("relocations") or []) if pointers else []):
            linked = (int(hi["retail_imm"], 16) << 16) + _signed16(int(lo["retail_imm"], 16))
            addend = (int(hi.get("addend", "0x0"), 16) << 16) + _signed16(int(lo.get("addend", "0x0"), 16))
            want = (linked - addend) & 0xFFFFFFFF
            got = resolve(hi.get("symbol"))
            # only function addresses (a callback, a function-pointer table slot) are audited here:
            # a data symbol's address depends on aliases and addends this check cannot see
            if want not in function_addrs and got not in function_addrs:
                continue
            if got is None:
                # an undefined symbol that no table can place, where retail builds the address of a
                # function we know: the object names something that does not exist (a P4 name)
                if (hi.get("symbol_record") or {}).get("shndx") == 0:
                    hits.append((hi["offset"], hi["symbol"], 0, want))
                else:
                    unresolved += 1
                continue
            checked += 1
            if got != want:
                hits.append((hi["offset"], hi["symbol"], got, want))
        for rel in r.get("relocations") or []:
            if rel.get("type") != "R_MIPS_26":
                continue
            target = rel.get("retail_target")
            if not target:
                continue
            want = int(target, 16)
            # A thunk's retail target is a tiny relative value, not an address.
            if want < 0x100000:
                continue
            got = resolve(rel.get("symbol"))
            if got is None:
                if undefined_name(rel):
                    hits.append((rel["offset"], rel["symbol"], None, want))
                else:
                    unresolved += 1
                continue
            checked += 1
            if got != want:
                hits.append((rel["offset"], rel["symbol"], got, want))
        if hits:
            findings[(r["file"], r["addr"], r["name"], r["status"])] = hits
    return findings, checked, unresolved, addr2names


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--report", required=True)
    ap.add_argument("--out")
    ap.add_argument("--status", default="MATCH",
                    help="only audit rows with this status; defaults to MATCH, "
                         "which is the only status the comparison is valid for. "
                         "Pass --status '' to override and see the noise.")
    ap.add_argument("--first-party", action="store_true")
    ap.add_argument("--pointers", action="store_true",
                    help="also audit function addresses built with lui/addiu (callbacks, table slots). "
                         "Implied by --gate: the gate never ignores a reference to the wrong function.")
    ap.add_argument("--gate", action="store_true",
                    help="exit 1 when any function calls a target other than retail's, or builds the "
                         "address of one (all parties unless --first-party)")
    args = ap.parse_args()
    if args.gate and not args.pointers:
        # A callback reference is as load-bearing as a call: verify.py masks both.
        args.pointers = True

    rows = json.loads(Path(args.report).read_text())["results"]
    name2addr = {}
    for r in rows:
        name2addr.setdefault(r["name"], addr_value(r["addr"]))
    findings, checked, unresolved, addr2names = audit(
        [dict(r, addr=r["addr"]) for r in rows], args.status, args.first_party, pointers=args.pointers)

    out = ["# Call-relocation audit", ""]
    out.append(f"{checked} R_MIPS_26 relocations resolved and compared "
               f"({unresolved} symbols could not be resolved and were skipped).")
    out.append("")
    out.append(f"**{len(findings)} functions reference at least one call target that is not "
               f"the address retail calls.** `verify.py` masks relocation fields, so these are "
               f"invisible to normalized_diff: a MATCH row here is byte-identical but calls the "
               f"wrong function.")
    out.append("")
    ordered = sorted(findings.items(), key=lambda kv: (kv[0][3] != "MATCH", -len(kv[1])))
    for (rel_file, addr, name, status), hits in ordered:
        out.append(f"## {addr} `{name}` — {status}")
        out.append("")
        out.append(f"`{rel_file.replace(chr(92), '/')}`")
        out.append("")
        out.append("| sites | our symbol | our address | retail target | retail symbol |")
        out.append("|---:|---|---|---|---|")
        grouped = Counter((s, g, w) for _, s, g, w in hits)
        tick = chr(96)
        for (sym, got, want), count in grouped.most_common():
            retail_names = addr2names.get(want) or ["?"]
            ours = "**no address**" if got is None else f"`0x{got:08x}`"
            named = (", ").join(tick + n + tick for n in retail_names)
            out.append(f"| {count} | `{sym}` | {ours} | `0x{want:08x}` | {named} |")
        out.append("")

    text = "\n".join(out) + "\n"
    if args.out:
        Path(args.out).write_text(text, newline="\n")
        print(f"wrote {args.out}: {len(findings)} functions, {checked} relocations checked")
    else:
        print(text)
    if args.gate:
        # The gate fails on first-party findings; a third-party library that builds the
        # address of a different library function is reported but does not block the build.
        blocking = {k: v for k, v in findings.items() if not is_third_party(k[0])}
        if blocking:
            raise SystemExit(1)


if __name__ == "__main__":
    main()
