#!/usr/bin/env python3
"""Render the committed progress snapshots as a static site for GitHub Pages.

    python tools/progress_site.py [--out build/site] [--history FILE] [--progress progress]
                                  [--repo URL] [--commit SHA] [--date ISO-8601]

The site is built from `progress/*.json`, the snapshots `tools/progress.py` writes from a real verify, so it needs
neither the compiler nor the retail image. The snapshots are validated first (`tools/progress.py --validate-dir`).
FILE is the history.json of the previously published site; the current commit is added to it, replacing an entry for
the same commit, and a missing FILE starts a new history. Writes:

    index.html                  headline, history chart, categories, per-directory and per-file tables
    history.json                one entry per published commit, oldest first
    metrics.json                the snapshot the page was rendered from
    badges/game_code.json       shields.io endpoint badges, the four the README uses:
    badges/executable.json      game-code bytes, whole-executable bytes,
    badges/matching.json        essential functions matching,
    badges/linked.json          essential functions linked from C

The per-file tables take each function's file from the `// FUN_xxxxxxxx` markers in `src/` and its weight from
`tools/slus21621_functions.json`; whether it matches or links comes from the snapshot's address lists. The figures are
the ones in docs/progress.md: function bytes, not the bytes of the ELF.
"""
from __future__ import annotations

import argparse
import collections
import html
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import progress  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_REPO = "https://github.com/Megami-Decomps/p3fes-decomp"
TITLE = "Shin Megami Tensei: Persona 3 FES"
SERIAL = "SLUS_216.21"
BADGES = ("game_code", "executable", "matching", "linked")
MARKER = re.compile(r"^// FUN_([0-9A-Fa-f]{8})\b", re.M)

# Vendor code reported apart from the game: (key, title, path prefixes)
CATEGORIES = (
    ("game_code", "Game and engine code", None),
    ("rw", "RenderWare library", ("src/rw",)),
    ("cri", "CRI ADX / Sofdec middleware", ("src/cri",)),
    ("sdk", "Sony SDK and runtime archives", ("src/sce", "src/lib/", "src/libc_core", "src/libcdvd", "src/_moddi3",
                                              "src/_divdi3", "src/crt0")),
)


# ------------------------------------------------------------------------------------------------ data

def percent(part: int, total: int) -> float:
    return 100.0 * part / total if total else 0.0


def number(value: int) -> str:
    return f"{value:,}"


def kib(value: int) -> str:
    return f"{value / 1024:,.0f}"


def scan_markers(src: Path) -> dict[int, str]:
    """{retail address: source path relative to the repository} from the `// FUN_` markers under SRC."""
    found: dict[int, str] = {}
    base = src.parent
    for path in sorted(src.rglob("*.c")):
        text = path.read_bytes().decode("latin-1")
        for address in MARKER.findall(text):
            found.setdefault(int(address, 16), path.relative_to(base).as_posix())
    return found


def group_of(path: str) -> str:
    """The directory a file is tabulated under: its own directory, `src` for the top-level files."""
    return path.rsplit("/", 1)[0]


def category_of(path: str) -> str:
    for key, _title, prefixes in CATEGORIES[1:]:
        if path.startswith(prefixes):
            return key
    return "game_code"


def blank() -> dict:
    return {"functions": 0, "matching": 0, "linked": 0, "bytes": 0, "matching_bytes": 0}


def add(entry: dict, size: int, matched: bool, linked: bool) -> None:
    entry["functions"] += 1
    entry["bytes"] += size
    if matched:
        entry["matching"] += 1
        entry["matching_bytes"] += size
    if linked:
        entry["linked"] += 1


def tabulate(markers: dict[int, str], windows: dict[int, int | None], matching: set[int], linked: set[int]) -> dict:
    """-> {"files": {path: entry}, "groups": {dir: entry}, "categories": {key: entry}, "whole": entry}"""
    files: dict[str, dict] = collections.defaultdict(blank)
    groups: dict[str, dict] = collections.defaultdict(blank)
    categories = {key: blank() for key, _t, _p in CATEGORIES}
    whole = blank()
    for address, path in markers.items():
        if address not in windows:
            continue
        size = windows[address] or 0
        matched, is_linked = address in matching, address in linked
        for entry in (files[path], groups[group_of(path)], categories[category_of(path)], whole):
            add(entry, size, matched, is_linked)
    return {"files": dict(files), "groups": dict(groups), "categories": categories, "whole": whole}


def drift(metrics: dict, table: dict) -> list[str]:
    """How the sources' markers disagree with the snapshot, one line each; empty when `progress/` is current."""
    expected = metrics["bytes"]["executable"]
    found = table["whole"]
    return [f"{label}: snapshot {expected[key]:,}, sources {found[field]:,}"
            for label, key, field in (("functions", "functions", "functions"), ("function bytes", "bytes", "bytes"),
                                      ("matching functions", "matching", "matching"),
                                      ("matching bytes", "matching_bytes", "matching_bytes"))
            if expected[key] != found[field]]


def merge_history(history: list[dict], entry: dict) -> list[dict]:
    """Add ENTRY, replacing a re-run of the same commit, ordered by date."""
    merged = [item for item in history if item.get("commit") != entry["commit"]]
    merged.append(entry)
    merged.sort(key=lambda item: datetime.fromisoformat(item["date"]))
    return merged


def history_entry(metrics: dict, commit: str, date: str) -> dict:
    sizes = metrics["bytes"]
    return {
        "commit": commit,
        "date": date,
        "game_code": {k: sizes["game_code"][k] for k in ("functions", "matching", "bytes", "matching_bytes")},
        "executable": {k: sizes["executable"][k] for k in ("functions", "matching", "bytes", "matching_bytes")},
        "essential": {"total": metrics["total"], "matching": metrics["matching"]["count"],
                      "linked": metrics["linked"]["count"]},
    }


def load_badges(directory: Path) -> dict[str, dict]:
    badges = {}
    for name in BADGES:
        payload = json.loads((directory / f"{name}.json").read_text(encoding="utf-8"))
        if payload.get("schemaVersion") != 1 or not all(isinstance(payload.get(k), str) for k in ("label", "message", "color")):
            raise SystemExit(f"progress_site: {name}.json is not a shields.io endpoint badge")
        badges[name] = payload
    return badges


# ------------------------------------------------------------------------------------------------ html

def bar(part: int, total: int) -> str:
    return f'<span class="bar"><span style="width:{percent(part, total):.3f}%"></span></span>'


def chart(history: list[dict]) -> str:
    """Inline SVG of three percentages over time; no script, no external assets."""
    if len(history) < 2:
        return '<p class="muted">The chart starts once a second commit is published.</p>'
    width, height, left, right, top, bottom = 900, 260, 44, 12, 12, 28
    times = [datetime.fromisoformat(item["date"]).timestamp() for item in history]
    series = {
        "code": [percent(i["game_code"]["matching_bytes"], i["game_code"]["bytes"]) for i in history],
        "executable": [percent(i["executable"]["matching_bytes"], i["executable"]["bytes"]) for i in history],
        "essential": [percent(i["essential"]["matching"], i["essential"]["total"]) for i in history],
    }
    ceiling = 100
    span = (times[-1] - times[0]) or 1.0

    def x(t: float) -> float:
        return left + (t - times[0]) / span * (width - left - right)

    def y(v: float) -> float:
        return top + (1 - v / ceiling) * (height - top - bottom)

    parts = [f'<svg class="chart" viewBox="0 0 {width} {height}" role="img" aria-label="Progress over time">']
    for step in range(0, ceiling + 1, 20):
        parts.append(f'<line class="grid" x1="{left}" x2="{width - right}" y1="{y(step):.1f}" y2="{y(step):.1f}"/>'
                     f'<text x="{left - 6}" y="{y(step) + 4:.1f}" text-anchor="end">{step}%</text>')
    for label, when in ((history[0]["date"], times[0]), (history[-1]["date"], times[-1])):
        anchor = "start" if when == times[0] else "end"
        parts.append(f'<text x="{x(when):.1f}" y="{height - 8}" text-anchor="{anchor}">{html.escape(label[:10])}</text>')
    for name, values in series.items():
        points = " ".join(f"{x(t):.1f},{y(v):.1f}" for t, v in zip(times, values))
        parts.append(f'<polyline class="{name}" points="{points}"/>')
    parts.append("</svg>")
    return "".join(parts)


def source_link(repo: str | None, commit: str, path: str, text: str) -> str:
    if not repo:
        return html.escape(text)
    return f'<a href="{html.escape(repo)}/blob/{html.escape(commit)}/{html.escape(path)}">{html.escape(text)}</a>'


def card(title: str, big: str, part: int, total: int, note: str) -> str:
    return (f'<div class="card"><h2>{html.escape(title)}</h2><p class="big">{big}</p>{bar(part, total)}'
            f'<p class="muted">{note}</p></div>')


def cells(entry: dict) -> str:
    """Bar, percentage, matched/total bytes, functions and linked functions of one table row."""
    return (f'<td>{bar(entry["matching_bytes"], entry["bytes"])} {percent(entry["matching_bytes"], entry["bytes"]):.2f}%</td>'
            f'<td class="num">{number(entry["matching_bytes"])} / {number(entry["bytes"])}</td>'
            f'<td class="num">{number(entry["matching"])} / {number(entry["functions"])}</td>'
            f'<td class="num">{number(entry["linked"])}</td>')


def render(metrics: dict, table: dict, history: list[dict], repo: str | None, commit: str, date: str) -> str:
    stale = drift(metrics, table)
    stale_note = ('<p class="warn">The tables below are read from the sources at this commit, which no longer agree with '
                  'the snapshot (' + html.escape("; ".join(stale)) + '). Regenerate <code>progress/</code>.</p>') if stale else ""
    sizes = metrics["bytes"]
    game, whole = sizes["game_code"], sizes["executable"]
    commit_text = html.escape(commit[:12])
    if repo:
        commit_text = f'<a href="{html.escape(repo)}/commit/{html.escape(commit)}">{commit_text}</a>'
    docs = source_link(repo, commit, "docs/progress.md", "how progress is measured")
    essential, matching, linked = metrics["total"], metrics["matching"]["count"], metrics["linked"]["count"]

    cards = "".join((
        card("Game code, bytes", f'{percent(game["matching_bytes"], game["bytes"]):.2f}%', game["matching_bytes"], game["bytes"],
             f'{kib(game["matching_bytes"])} / {kib(game["bytes"])} KiB of function bytes'),
        card("Game code, functions", f'{percent(game["matching"], game["functions"]):.2f}%', game["matching"], game["functions"],
             f'{number(game["matching"])} / {number(game["functions"])} functions'),
        card("Whole executable, bytes", f'{percent(whole["matching_bytes"], whole["bytes"]):.2f}%', whole["matching_bytes"], whole["bytes"],
             f'{kib(whole["matching_bytes"])} / {kib(whole["bytes"])} KiB, vendor code included'),
        card("Essential functions", f'{percent(matching, essential):.2f}%', matching, essential,
             f'{number(matching)} / {number(essential)} match; {number(linked)} link from C'),
    ))

    categories = []
    for key, title, _prefixes in CATEGORIES:
        entry = table["categories"][key]
        categories.append(f'<tr><td>{html.escape(title)}</td>{cells(entry)}</tr>')
    categories.append(f'<tr class="total"><td>Whole executable</td>{cells(table["whole"])}</tr>')

    by_group: dict[str, list[str]] = collections.defaultdict(list)
    for path in table["files"]:
        by_group[group_of(path)].append(path)
    units = []
    for name in sorted(by_group):
        entry = table["groups"][name]
        rows = []
        for path in sorted(by_group[name]):
            f = table["files"][path]
            rows.append(f'<tr><td class="name">{source_link(repo, commit, path, path.removeprefix(name + "/"))}</td>{cells(f)}</tr>')
        units.append(
            f'<details data-name="{html.escape(name.lower())}" data-code="{percent(entry["matching_bytes"], entry["bytes"]):.6f}" '
            f'data-size="{entry["bytes"]}"><summary>'
            f'<span class="name">{html.escape(name)}</span>'
            f'<span>{bar(entry["matching_bytes"], entry["bytes"])} {percent(entry["matching_bytes"], entry["bytes"]):.2f}%</span>'
            f'<span class="num">{number(entry["matching_bytes"])} / {number(entry["bytes"])}</span>'
            f'<span class="num">{number(entry["matching"])} / {number(entry["functions"])}</span>'
            f'</summary><table class="files"><thead><tr><th>File</th><th>Bytes</th><th class="num">Matched / total bytes</th>'
            f'<th class="num">Functions</th><th class="num">Linked</th></tr></thead><tbody>{"".join(rows)}</tbody></table></details>')

    return TEMPLATE.format(
        title=html.escape(TITLE), serial=html.escape(SERIAL), commit=commit_text, date=html.escape(date), docs=docs,
        cards=cards, stale=stale_note, chart=chart(history), categories="".join(categories), units="".join(units),
        file_count=len(table["files"]), dir_count=len(by_group),
    )


TEMPLATE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} decompilation progress</title>
<style>
:root {{ color-scheme: light dark; --fg: #1f2328; --muted: #656d76; --border: #d0d7de;
  --surface: #f6f8fa; --accent: #0969da; --ok: #1a7f37; --code: #0969da; --exe: #bf8700; --essential: #8250df; }}
@media (prefers-color-scheme: dark) {{ :root {{ --fg: #e6edf3; --muted: #8d96a0; --border: #30363d;
  --surface: #161b22; --accent: #4493f8; --ok: #3fb950; --code: #4493f8; --exe: #d29922; --essential: #a371f7; }} }}
body {{ font: 15px/1.5 system-ui, sans-serif; color: var(--fg); max-width: 1100px; margin: 0 auto; padding: 24px; }}
a {{ color: var(--accent); }}
h1 {{ margin: 0 0 4px; font-size: 1.6em; }}
.muted {{ color: var(--muted); }}
.warn {{ border: 1px solid var(--exe); border-radius: 6px; padding: 8px 12px; }}
.cards {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 16px; margin: 24px 0; }}
.card {{ border: 1px solid var(--border); border-radius: 8px; padding: 16px; background: var(--surface); }}
.card h2 {{ margin: 0; font-size: 1em; color: var(--muted); }}
.big {{ font-size: 2.2em; font-weight: 600; margin: 4px 0 8px; }}
.card .bar {{ display: block; width: 100%; height: 10px; }}
.bar {{ display: inline-block; width: 120px; height: 8px; background: var(--border); border-radius: 4px;
  overflow: hidden; vertical-align: middle; }}
.bar span {{ display: block; height: 100%; background: var(--ok); }}
.chart {{ width: 100%; height: auto; }}
.chart text {{ fill: var(--muted); font-size: 12px; }}
.chart .grid {{ stroke: var(--border); }}
.chart polyline {{ fill: none; stroke-width: 2; }}
.chart .code {{ stroke: var(--code); }} .chart .executable {{ stroke: var(--exe); }} .chart .essential {{ stroke: var(--essential); }}
.key-code {{ color: var(--code); }} .key-executable {{ color: var(--exe); }} .key-essential {{ color: var(--essential); }}
table {{ border-collapse: collapse; width: 100%; }}
th, td {{ text-align: left; padding: 6px 8px; border-bottom: 1px solid var(--border); }}
.total td {{ font-weight: 600; }}
.num {{ text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }}
.controls {{ display: flex; gap: 8px; margin: 8px 0; flex-wrap: wrap; }}
input, select {{ font: inherit; color: inherit; background: var(--surface); border: 1px solid var(--border);
  border-radius: 6px; padding: 4px 8px; }}
.units summary, .units .head {{ display: grid; grid-template-columns: 1fr 200px 190px 130px; gap: 8px;
  padding: 6px 8px; border-bottom: 1px solid var(--border); cursor: pointer; }}
.units .head {{ font-weight: 600; cursor: default; }}
.units .name {{ overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
.files {{ margin: 4px 0 16px; font-size: 13px; }}
.files .name {{ font-family: ui-monospace, monospace; }}
</style>
</head>
<body>
<h1>{title}</h1>
<p class="muted">Matching decompilation of <code>{serial}</code> &middot; commit {commit} &middot; {date}</p>
<p>Progress counts function bytes: a function matches when <code>tools/verify.py</code> proves its C compiles to
retail's bytes, and it is linked when the linked image takes it from C. Assembly fallbacks earn nothing. See {docs}.</p>
{stale}
<div class="cards">{cards}</div>
<h2>History</h2>
<p class="muted"><span class="key-code">&#9632; game code bytes</span> &nbsp; <span class="key-executable">&#9632; executable bytes</span>
&nbsp; <span class="key-essential">&#9632; essential functions</span></p>
{chart}
<h2>Categories</h2>
<p class="muted">Vendor code is reported apart so the headline is the game's own code.</p>
<table>
<thead><tr><th>Category</th><th>Function bytes</th><th class="num">Matched / total bytes</th>
<th class="num">Functions matched / total</th><th class="num">Linked from C</th></tr></thead>
<tbody>{categories}</tbody>
</table>
<h2>Directories</h2>
<p class="muted">{file_count} source files under {dir_count} directories; open a directory for its files.</p>
<div class="controls">
<input id="filter" type="search" placeholder="Filter directories" aria-label="Filter directories">
<select id="sort" aria-label="Sort directories">
<option value="name">Sort by name</option>
<option value="code">Sort by matched share</option>
<option value="size">Sort by size</option>
</select>
</div>
<div class="units">
<div class="head"><span>Directory</span><span>Function bytes</span><span class="num">Matched / total</span>
<span class="num">Functions</span></div>
<div id="units">{units}</div>
</div>
<script>
const list = document.getElementById("units");
document.getElementById("filter").addEventListener("input", (event) => {{
  const text = event.target.value.toLowerCase();
  for (const unit of list.children) unit.hidden = !unit.dataset.name.includes(text);
}});
document.getElementById("sort").addEventListener("change", (event) => {{
  const key = event.target.value;
  const units = [...list.children];
  units.sort(key === "name"
    ? (a, b) => a.dataset.name.localeCompare(b.dataset.name)
    : (a, b) => Number(b.dataset[key]) - Number(a.dataset[key]));
  list.append(...units);
}});
</script>
</body>
</html>
"""


# ------------------------------------------------------------------------------------------------ driver

def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True, text=True).stdout.strip()


def build_site(progress_dir: Path, out: Path, history_file: Path | None, repo: str | None, commit: str, date: str,
               src: Path | None = None, windows: dict[int, int | None] | None = None) -> dict:
    """Write the site to OUT and return the data it was rendered from."""
    windows = windows if windows is not None else progress.load_windows()
    try:
        progress.validate_endpoints(progress_dir, windows)
    except progress.ProgressError as exc:
        raise SystemExit(f"progress_site: invalid snapshot: {exc}")
    metrics = json.loads((progress_dir / "metrics.json").read_text(encoding="utf-8"))
    whole = metrics["whole_executable"]
    matching = {int(a, 16) for a in whole["matching"]["addresses"]}
    linked = {int(a, 16) for a in whole["linked"]["addresses"]}
    table = tabulate(scan_markers(src or ROOT / "src"), windows, matching, linked)
    for line in drift(metrics, table):
        print(f"progress_site: warning: sources disagree with the snapshot, {line}", file=sys.stderr)

    history: list[dict] = []
    if history_file is not None and history_file.exists():
        history = json.loads(history_file.read_text(encoding="utf-8"))
    history = merge_history(history, history_entry(metrics, commit, date))

    (out / "badges").mkdir(parents=True, exist_ok=True)
    for name, payload in load_badges(progress_dir).items():
        (out / "badges" / f"{name}.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (out / "history.json").write_text(json.dumps(history, indent=1) + "\n", encoding="utf-8")
    shutil.copyfile(progress_dir / "metrics.json", out / "metrics.json")
    (out / "index.html").write_text(render(metrics, table, history, repo, commit, date), encoding="utf-8")
    return {"metrics": metrics, "table": table, "history": history}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--progress", type=Path, default=ROOT / "progress", help="directory of the progress snapshots")
    parser.add_argument("--out", type=Path, default=ROOT / "build" / "site")
    parser.add_argument("--history", type=Path, help="history.json of the published site")
    server, repository = os.environ.get("GITHUB_SERVER_URL", "https://github.com"), os.environ.get("GITHUB_REPOSITORY")
    parser.add_argument("--repo", default=f"{server}/{repository}" if repository else DEFAULT_REPO,
                        help="repository URL for source links (default: from GitHub Actions)")
    parser.add_argument("--commit", help="commit the snapshots belong to (default: HEAD)")
    parser.add_argument("--date", help="commit date, ISO 8601 (default: the commit's date)")
    args = parser.parse_args()

    commit = args.commit or git("rev-parse", "HEAD")
    date = args.date or git("show", "-s", "--format=%cI", commit)
    data = build_site(args.progress, args.out, args.history, args.repo, commit, date)
    game = data["metrics"]["bytes"]["game_code"]
    whole = data["metrics"]["bytes"]["executable"]
    print(f"wrote {args.out}: {percent(game['matching_bytes'], game['bytes']):.2f}% game code, "
          f"{percent(whole['matching_bytes'], whole['bytes']):.2f}% executable, "
          f"{len(data['table']['files'])} files, {len(data['history'])} history entries")


if __name__ == "__main__":
    main()
