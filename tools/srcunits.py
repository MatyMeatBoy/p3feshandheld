#!/usr/bin/env python3
"""Source units and their parts.

A retail translation unit can be built from several source files: the unit's `.c`
file textually `#include`s other `.c` files (the "parts"). Retail records this in
its string pool as one `__FILE__` literal per part (docs/tu_split.md). The
repository keeps the same structure:

    src/Camp/h_camp.c            the unit (the file the compiler is run on)
    src/Camp/_h_camp_status.c    a part, included by the unit with
                                 #include "../src/Camp/_h_camp_status.c"
                                 (mwcc searches only -Iinclude for quoted includes, so the path is spelled
                                 relative to include/; include_name() writes it)

Everything that walks `src/**/*.c` to compile, link, count or report must walk
*units*; everything that edits or lints text walks *files* (units and parts). This
module is the one place that knows the difference.

  include_parts(path)   quoted `.c` includes of one file, in order: [(line, Path)]
  all_sources()         every non-scratch `.c` under src/ (units and parts)
  parts()               the set of files that some source includes as a part
  unit_sources()        all_sources() without the parts: what gets compiled
  unit_of(path)         the unit a part belongs to (path itself for a unit)
  unit_files(unit)      [unit, *parts in include order, recursively]

A part is any `.c` file included by quoted name from another source file. The
include is resolved like the compiler does: the including file's directory, then
src/, then include/.
"""
from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SRC = REPO / "src"

# `#include "x.c"` (the parts) -- not `<...>` and not headers
PART_INCLUDE = re.compile(r'^[ \t]*#[ \t]*include[ \t]+"([^"]+\.c)"', re.M)

_cache: dict[str, tuple] = {}


def is_scratch(path: Path) -> bool:
    """Permuter droppings: hit regions (*.match.c) and scratch units (.permute_*)."""
    return path.name.endswith(".match.c") or path.name.startswith(".permute_")


def include_name(path: Path) -> str:
    """How a unit spells the include of PATH: relative to `include/`, the one directory the
    compiler searches for quoted includes (mwcc does not look beside the including file), so
    `src/Camp/_h_camp_status.c` is `#include "../src/Camp/_h_camp_status.c"`."""
    import os
    return os.path.relpath(Path(path).resolve(), REPO / "include").replace(os.sep, "/")


def _resolve(name: str, includer: Path) -> Path | None:
    for base in (includer.parent, SRC, REPO / "include"):
        candidate = base / name
        if candidate.is_file():
            return candidate.resolve()
    return None


def include_parts(path: Path) -> list[tuple[int, Path]]:
    """[(1-based line of the #include, resolved part path)] for PATH, in source order."""
    path = Path(path).resolve()
    try:
        st = path.stat()
    except OSError:
        return []
    key = str(path)
    hit = _cache.get(key)
    if hit and hit[0] == st.st_mtime_ns and hit[1] == st.st_size:
        return hit[2]
    raw = path.read_bytes()
    found: list[tuple[int, Path]] = []
    if b'.c"' in raw:
        text = raw.decode("latin-1")
        for m in PART_INCLUDE.finditer(text):
            part = _resolve(m.group(1), path)
            if part is not None and part != path:
                found.append((text.count("\n", 0, m.start()) + 1, part))
    _cache[key] = (st.st_mtime_ns, st.st_size, found)
    return found


_memo: dict = {}


def invalidate() -> None:
    """Forget the cached source list and include map (a tool that adds or removes a file calls this)."""
    _memo.clear()


def all_sources() -> list[Path]:
    """Every non-scratch .c under src/ (units and parts), sorted by path. Cached per process."""
    if "sources" not in _memo:
        _memo["sources"] = sorted(p.resolve() for p in SRC.rglob("*.c") if not is_scratch(p))
    return _memo["sources"]


def _includers() -> dict[Path, Path]:
    """{part: the file that includes it}. Built once per process."""
    if "includers" not in _memo:
        found: dict[Path, Path] = {}
        for p in all_sources():
            for _line, part in include_parts(p):
                found.setdefault(part, p)
        _memo["includers"] = found
    return _memo["includers"]


def parts() -> set[Path]:
    """Files included as parts by some source."""
    return set(_includers())


def unit_sources() -> list[Path]:
    """The files that are compiled: all_sources() minus the parts."""
    skip = _includers()
    return [p for p in all_sources() if p not in skip]


def unit_of(path: Path) -> Path:
    """The unit that includes PATH as a part (PATH itself when it is a unit)."""
    path = Path(path).resolve()
    inc = _includers()
    seen = 0
    while path in inc and seen < 16:
        path = inc[path]
        seen += 1
    return path


def unit_files(unit: Path) -> list[Path]:
    """UNIT followed by its parts in include order (recursively)."""
    unit = Path(unit).resolve()
    out = [unit]
    for _line, part in include_parts(unit):
        for f in unit_files(part):
            if f not in out:
                out.append(f)
    return out


def rel(path: Path) -> str:
    """Repo-relative posix path (what reports and marker `source` fields use)."""
    try:
        return Path(path).resolve().relative_to(REPO).as_posix()
    except ValueError:
        return Path(path).as_posix()


if __name__ == "__main__":  # pragma: no cover - a quick listing
    ps = parts()
    print(f"{len(all_sources())} sources, {len(ps)} parts")
    for u in unit_sources():
        extra = unit_files(u)[1:]
        if extra:
            print(rel(u), "<-", ", ".join(rel(e) for e in extra))
