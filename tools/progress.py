#!/usr/bin/env python3
"""Report decompilation progress and generate validated progress endpoints.

The published progress scope is the explicit essential-function policy in
``config/function_scope.json``. Replaceable vendor/runtime/generic machinery is
excluded; whole-executable verifier totals remain under ``whole_executable``.

Usage:
  python tools/progress.py                 # run verify.py and report
  python tools/progress.py --report build/verify_report.json
  python tools/progress.py --json          # machine-readable progress summary
  python tools/progress.py --report REPORT --linked-report REPORT --write-dir progress [--write-readme README.md]
  python tools/progress.py --validate-dir progress [--readme README.md]
  python tools/progress.py --report REPORT --linked-report REPORT --check-dir progress [--readme README.md]

After a green gate, `--write-dir progress --write-readme README.md` refreshes the snapshots and every figure README.md and
docs/progress.md quote from that gate's verifier report and a linked report written by the same build (`ninja report`).
`--check-dir` is the other direction, for CI (docs/ci-byte-match.md): it measures the same two reports and fails unless the committed
snapshot (and, with `--readme`, the figures the README quotes) says what the build measured, so the published numbers can be
reproduced by anyone with the retail image and the compiler, not just by the person who ran the refresh.

The headline is byte-weighted: the share of the retail function bytes (tools/slus21621_functions.json) whose
function reports MATCH, for the game code, the vendor code and the whole executable. Function counts follow.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import os
import provenance
import re
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[1]
METADATA = REPO / "tools" / "slus21621_functions.json"
SCHEMA_VERSION = 1
CACHE_SECONDS = 3600


def repo_relative(path):
    """Render a path relative to the repository root.

    Reports are committed, so an absolute path would leak the author's
    machine layout into version control.
    """
    try:
        return Path(path).resolve().relative_to(REPO).as_posix()
    except (TypeError, ValueError):
        return str(path)


class ProgressError(ValueError):
    """Raised for invalid progress inputs or generated endpoint files."""


def load_json(path: Path, description: str) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ProgressError(f"{description} is missing: {path}") from exc
    except OSError as exc:
        raise ProgressError(f"cannot read {description}: {path}: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise ProgressError(f"malformed {description}: {path}: {exc}") from exc


def load_windows(path: Path = METADATA) -> dict[int, int | None]:
    """Load the function-window map, failing explicitly on malformed metadata."""
    metadata = load_json(path, "function metadata")
    if not isinstance(metadata, dict):
        raise ProgressError("malformed function metadata: top level must be an object")
    windows = metadata.get("windows")
    if not isinstance(windows, dict) or not windows:
        raise ProgressError("malformed function metadata: 'windows' must be a non-empty object")

    parsed: dict[int, int | None] = {}
    for address, size in windows.items():
        if not isinstance(address, str):
            raise ProgressError("malformed function metadata: window addresses must be strings")
        try:
            numeric_address = int(address, 16)
        except ValueError as exc:
            raise ProgressError(f"malformed function metadata: invalid window address {address!r}") from exc
        if numeric_address in parsed:
            raise ProgressError(f"malformed function metadata: duplicate window address {address!r}")
        if size is not None and (not isinstance(size, int) or isinstance(size, bool) or size < 0):
            raise ProgressError(f"malformed function metadata: invalid window size for {address!r}")
        parsed[numeric_address] = size
    return parsed


def load_report(path: Path | None) -> tuple[dict[str, Any], str]:
    if path is not None:
        return load_json(path, "verifier report"), str(path)
    out = REPO / "build" / "verify_report.json"
    out.parent.mkdir(exist_ok=True)
    subprocess.run(
        [sys.executable, str(REPO / "tools" / "verify.py"), "--json", str(out)],
        cwd=str(REPO),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.STDOUT,
        check=False,
    )
    return load_json(out, "verifier report"), str(out)


def canonical_address(address: Any) -> int:
    """Return a verifier address encoded as an integer or an unprefixed hex string."""
    if isinstance(address, int) and not isinstance(address, bool):
        return address
    if (isinstance(address, str)
            and address
            and all(character in "0123456789abcdefABCDEF" for character in address)):
        return int(address, 16)
    raise ProgressError("malformed verifier report: every result needs an integer or hexadecimal string addr")

def canonical_linked_address(address: Any) -> int:
    """Validate and parse a canonical link-manifest address."""
    if (not isinstance(address, str)
            or len(address) != 8
            or any(character not in "0123456789abcdef" for character in address)):
        raise ProgressError(
            "malformed linked report: linked function address must be an 8-digit lowercase hexadecimal string"
        )
    return int(address, 16)




def report_results(report: dict[str, Any], windows: dict[int, int | None]) -> list[dict[str, Any]]:
    """Validate verifier rows and their source provenance."""
    if not isinstance(report, dict) or not isinstance(report.get("results"), list):
        raise ProgressError("malformed verifier report: 'results' must be a list")

    results = report["results"]
    for row in results:
        if not isinstance(row, dict) or not isinstance(row.get("status"), str):
            raise ProgressError("malformed verifier report: every result needs a string status")
        canonical_address(row.get("addr"))
        if not isinstance(row.get("file"), str) or not row["file"]:
            raise ProgressError("malformed verifier report: every result needs a source file")
    skipped = sum(1 for row in results if row["status"] == "SKIPPED")
    if skipped:
        # SKIPPED rows (a unit whose compiler was not configured where the report was made) are counted as
        # rows but never as matches: the figures below undercount the units that need that compiler.
        print(f"progress: warning: {skipped} verifier rows are SKIPPED (compiler not configured); "
              f"the matched figures exclude them", file=sys.stderr)
    return results


def scope_diagnostics(
    results: list[dict[str, Any]],
    windows: dict[int, int | None],
    completion_scope: str | None = None,
    policy: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Summarize rows in the whole image or one completion-gate scope."""
    if completion_scope is not None and policy is None:
        raise ProgressError("completion-scope diagnostics require a function scope policy")
    scoped_rows = [
        row for row in results
        if completion_scope is None
        or provenance.classify_function_scope(
            row["file"], row.get("name"), row["addr"], policy,
        )[0] == completion_scope
    ]
    known_addresses: set[int] = set()
    matched_addresses: set[int] = set()
    matched_bytes_by_address: dict[int, int] = {}
    known_rows = 0
    duplicate_rows = 0
    ignored_unknown_rows = 0
    for row in scoped_rows:
        address = canonical_address(row["addr"])
        if address not in windows:
            ignored_unknown_rows += 1
            continue
        known_rows += 1
        if address in known_addresses:
            duplicate_rows += 1
        known_addresses.add(address)
        if row["status"] == "MATCH":
            matched_addresses.add(address)
            object_size = row.get("object_size")
            if (isinstance(object_size, int)
                    and not isinstance(object_size, bool)
                    and object_size >= 0):
                matched_bytes_by_address[address] = max(
                    matched_bytes_by_address.get(address, 0), object_size,
                )
    return {
        "rows": len(scoped_rows),
        "status_counts": dict(sorted(collections.Counter(
            row["status"] for row in scoped_rows
        ).items())),
        "known_addresses": known_addresses,
        "matched_addresses": matched_addresses,
        "matched_body_bytes": sum(matched_bytes_by_address.values()),
        "known_rows": known_rows,
        "unique_known_addresses": len(known_addresses),
        "duplicate_rows": duplicate_rows,
        "ignored_unknown_rows": ignored_unknown_rows,
    }


def matching_diagnostics(
    results: list[dict[str, Any]], windows: dict[int, int | None],
) -> tuple[set[int], int, int, int, int]:
    """Preserve the whole-image diagnostics API for callers and tests."""
    diagnostics = scope_diagnostics(results, windows)
    return (
        diagnostics["matched_addresses"],
        diagnostics["known_rows"],
        diagnostics["unique_known_addresses"],
        diagnostics["duplicate_rows"],
        diagnostics["ignored_unknown_rows"],
    )


def percentage(count: int, total: int) -> float:
    return round(100 * count / total, 3) if total else 0.0


def progress_color(percent: float) -> str:
    if percent == 0:
        return "red"
    if percent < 25:
        return "orange"
    if percent < 50:
        return "yellow"
    if percent < 75:
        return "yellowgreen"
    if percent < 100:
        return "green"
    return "brightgreen"


def badge(label: str, count: int, total: int) -> dict[str, Any]:
    percent = percentage(count, total)
    return {
        "schemaVersion": SCHEMA_VERSION,
        "label": label,
        "message": f"{count}/{total} ({percent:.3f}%)",
        "color": progress_color(percent),
        "cacheSeconds": CACHE_SECONDS,
    }


# Files that are not the game's own code: the RenderWare block, the CRI ADX middleware, the SDK and compiler
# runtime archives. Byte progress reports them apart so the headline is the game code.
VENDOR_PREFIXES = (
    "src/cri", "src/rw", "src/sce", "src/lib/", "src/libc_core", "src/libcdvd",
    "src/_moddi3", "src/_divdi3", "src/crt0",
)
BYTE_GROUPS = ("game_code", "vendor", "executable")


def byte_progress(results: list[dict[str, Any]], windows: dict[int, int | None]) -> dict[str, dict[str, Any]]:
    """Share of the retail function bytes whose C compiles to them, for the game code, the vendor code and both.

    A function weighs its retail window in ``tools/slus21621_functions.json``; it counts as matching when its
    verifier row says MATCH. A row's file decides game code or vendor. Address-less data and padding between
    functions are not counted: these are function bytes, not the 9,096,860 bytes of the ELF.
    """
    groups = {name: {"functions": 0, "matching": 0, "bytes": 0, "matching_bytes": 0} for name in BYTE_GROUPS}
    rows: dict[int, list[Any]] = {}
    for row in results:
        entry = rows.setdefault(canonical_address(row["addr"]), [row, False])
        if row["status"] == "MATCH":
            entry[1] = True
    for address, (row, matched) in rows.items():
        size = windows.get(address) or 0
        source = str(row.get("source") or row["file"]).replace("\\", "/")
        group = "vendor" if source.startswith(VENDOR_PREFIXES) else "game_code"
        for name in (group, "executable"):
            entry = groups[name]
            entry["functions"] += 1
            entry["matching"] += 1 if matched else 0
            entry["bytes"] += size
            entry["matching_bytes"] += size if matched else 0
    for entry in groups.values():
        entry["percent"] = percentage(entry["matching_bytes"], entry["bytes"])
    return groups


def bytes_badge(label: str, entry: dict[str, Any]) -> dict[str, Any]:
    percent = percentage(entry["matching_bytes"], entry["bytes"])
    return {
        "schemaVersion": SCHEMA_VERSION,
        "label": label,
        "message": f"{percent:.2f}% ({entry['matching_bytes'] / 1024:,.0f}/{entry['bytes'] / 1024:,.0f} KiB)",
        "color": progress_color(percent),
        "cacheSeconds": CACHE_SECONDS,
    }


BYTE_BADGES = (("game_code", "game code (bytes)"), ("executable", "executable (bytes)"))


def validate_linked_report(report: Any, windows: dict[int, int | None]) -> dict[str, Any]:
    if not isinstance(report, dict):
        raise ProgressError("malformed linked report: top level must be an object")
    required = (
        "schema_version", "build_succeeded", "image_sha1", "retail_sha1",
        "function_total", "linked_tu_count", "linked_function_count", "linked_functions",
    )
    missing = [field for field in required if field not in report]
    if missing:
        raise ProgressError(f"malformed linked report: missing {', '.join(missing)}")
    if report["schema_version"] != SCHEMA_VERSION:
        raise ProgressError(f"unsupported linked report schema_version: {report['schema_version']!r}")
    if report["build_succeeded"] is not True:
        raise ProgressError("linked report says build_succeeded is not true")
    for field in ("image_sha1", "retail_sha1"):
        if not isinstance(report[field], str) or not report[field]:
            raise ProgressError(f"malformed linked report: {field} must be a non-empty string")
    if report["function_total"] != len(windows):
        raise ProgressError(
            f"linked report is stale: it was written for {report['function_total']} functions and "
            f"tools/slus21621_functions.json has {len(windows)}; rebuild it with `ninja report`"
        )
    functions = report["linked_functions"]
    if not isinstance(functions, list):
        raise ProgressError("malformed linked report: linked_functions must be a list")

    addresses: set[int] = set()
    files: set[str] = set()
    for row in functions:
        if not isinstance(row, dict):
            raise ProgressError("malformed linked report: linked_functions entries must be objects")
        address = canonical_linked_address(row.get("address"))
        if address in addresses:
            raise ProgressError(f"malformed linked report: duplicate linked address 0x{address:08x}")
        if address not in windows:
            raise ProgressError(f"malformed linked report: unknown linked address 0x{address:08x}")
        if not isinstance(row.get("name"), str) or not row["name"]:
            raise ProgressError("malformed linked report: linked function name must be a non-empty string")
        if not isinstance(row.get("file"), str) or not row["file"]:
            raise ProgressError("malformed linked report: linked function file must be a non-empty string")
        addresses.add(address)
        files.add(row["file"])

    if report["linked_function_count"] != len(addresses):
        raise ProgressError("linked report linked_function_count does not agree with linked_functions")
    if report["linked_tu_count"] != len(files):
        raise ProgressError("linked report linked_tu_count does not agree with linked function files")
    return report


def check_linked_fresh(path: Path, report: dict[str, Any], plan: Path | None = None) -> None:
    """Refuse a linked report written before the build plan it describes changed.

    The loadable image is retail's whatever the sources are, so its hash cannot tell a stale report from a current one;
    what the report records is which functions the plan links as C. build/plan.json (next to the report unless PLAN is
    given) is that plan: a report carries its sha1 as `plan_sha1`; one from before that field is compared by age. A plan
    that is not there (the report was copied elsewhere) is not checked."""
    plan = plan or path.parent / "plan.json"
    if not plan.is_file():
        return
    recorded = report.get("plan_sha1") if isinstance(report, dict) else None
    if recorded is not None:
        stale = hashlib.sha1(plan.read_bytes()).hexdigest() != recorded
    else:
        stale = plan.stat().st_mtime > path.stat().st_mtime + 1
    if stale:
        raise ProgressError(
            f"linked report {path} is stale: {plan} changed after it was written, so it does not describe the current build. "
            f"`ninja` and `ninja report` rewrite it (or: python tools/build.py --stage progress-report {path})"
        )


def make_metrics(
    report: dict[str, Any], windows: dict[int, int | None], linked_report: dict[str, Any] | None,
    verifier_source: str, linked_source: str | None,
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    results = report_results(report, windows)
    whole = scope_diagnostics(results, windows)
    try:
        policy = provenance.load_scope_policy()
        essential = scope_diagnostics(results, windows, "essential", policy)
        unclassified = scope_diagnostics(results, windows, "unclassified", policy)
    except provenance.ProvenanceError as exc:
        raise ProgressError(f"invalid function scope policy: {exc}") from exc
    if unclassified["rows"]:
        raise ProgressError(
            f"function scope policy leaves {unclassified['rows']} verifier rows unclassified"
        )
    if essential["ignored_unknown_rows"]:
        raise ProgressError(
            "essential verifier rows are missing from canonical function metadata"
        )
    whole_total = len(windows)
    essential_total = essential["unique_known_addresses"]

    def matching_summary(diagnostics: dict[str, Any], total: int) -> dict[str, Any]:
        addresses = [
            f"{address:08x}" for address in sorted(diagnostics["matched_addresses"])
        ]
        return {
            "count": len(addresses),
            "percent": percentage(len(addresses), total),
            "addresses": addresses,
            "matched_body_bytes": diagnostics["matched_body_bytes"],
            "known_rows": diagnostics["known_rows"],
            "unique_known_addresses": diagnostics["unique_known_addresses"],
            "duplicate_rows": diagnostics["duplicate_rows"],
        }

    whole_matching = matching_summary(whole, whole_total)
    essential_matching = matching_summary(essential, essential_total)
    essential_addresses = {
        address for address in essential["known_addresses"]
    }
    linked_numeric_addresses: set[int] = set()
    hashes: dict[str, str | None] = {"retail_sha1": None, "image_sha1": None}
    build_succeeded = False
    if linked_report is not None:
        linked_numeric_addresses = {
            canonical_linked_address(row["address"])
            for row in linked_report["linked_functions"]
        }
        for address in sorted(linked_numeric_addresses):
            if address not in whole["matched_addresses"]:
                raise ProgressError(
                    f"linked address {address:08x} is not in the matching address set"
                )
        hashes = {"retail_sha1": linked_report["retail_sha1"], "image_sha1": linked_report["image_sha1"]}
        build_succeeded = linked_report["build_succeeded"]

    whole_linked_addresses = [
        f"{address:08x}" for address in sorted(linked_numeric_addresses)
    ]
    essential_linked_addresses = [
        f"{address:08x}"
        for address in sorted(linked_numeric_addresses & essential_addresses)
    ]
    essential_remaining = essential_total - len(essential_matching["addresses"])
    essential_gate = {
        "name": "essential_functions",
        "label": "Essential Persona-specific functions",
        "complete": essential_total > 0 and essential_remaining == 0,
        "remaining": essential_remaining,
        "requires_every_function_to_match": True,
        "whole_executable_identity_is_separate": True,
    }

    metrics = {
        "schema_version": SCHEMA_VERSION,
        "scope": {
            "name": "essential",
            "label": "Essential Persona-specific functions",
            "policy": repo_relative(policy["source"]),
            "addresses": [f"{address:08x}" for address in sorted(essential_addresses)],
        },
        "source": {
            "verifier_report": verifier_source,
            "linked_report": linked_source,
            "function_scope_policy": repo_relative(policy["source"]),
            "raw_rows": len(results),
            "scope_rows": essential["rows"],
            "ignored_unknown_rows": whole["ignored_unknown_rows"],
            "scope_ignored_unknown_rows": essential["ignored_unknown_rows"],
        },
        "total": essential_total,
        "matching": essential_matching,
        "linked": {
            "count": len(essential_linked_addresses),
            "percent": percentage(len(essential_linked_addresses), essential_total),
            "addresses": essential_linked_addresses,
        },
        "status_counts": essential["status_counts"],
        "gate": essential_gate,
        "whole_executable": {
            "total": whole_total,
            "matching": whole_matching,
            "linked": {
                "count": len(whole_linked_addresses),
                "percent": percentage(len(whole_linked_addresses), whole_total),
                "addresses": whole_linked_addresses,
            },
            "status_counts": whole["status_counts"],
        },
        "bytes": byte_progress(results, windows),
        "hashes": hashes,
        "build_succeeded": build_succeeded,
    }
    return (
        metrics,
        badge("matching", len(essential_matching["addresses"]), essential_total),
        badge("linked", len(essential_linked_addresses), essential_total),
    )


def atomic_write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent, text=True)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            json.dump(payload, handle, indent=2, sort_keys=True)
            handle.write("\n")
        os.replace(temporary, path)
    except BaseException:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise


def endpoint_payloads(metrics: dict[str, Any], matching_badge: dict[str, Any], linked_badge: dict[str, Any]) -> dict[str, Any]:
    """The five files of a snapshot directory, by file name."""
    payloads = {"metrics.json": metrics, "matching.json": matching_badge, "linked.json": linked_badge}
    for group, label in BYTE_BADGES:
        payloads[f"{group}.json"] = bytes_badge(label, metrics["bytes"][group])
    return payloads


def write_endpoints(directory: Path, metrics: dict[str, Any], matching_badge: dict[str, Any], linked_badge: dict[str, Any]) -> None:
    for name, payload in endpoint_payloads(metrics, matching_badge, linked_badge).items():
        atomic_write_json(directory / name, payload)


# What metrics.json records about where a run read its reports from: a CI checkout and a developer's worktree name them
# differently (and Windows spells the separators with backslashes), so --check-dir does not compare them.
PROVENANCE_PATHS = (("source", "verifier_report"), ("source", "linked_report"))
DIFF_LIMIT = 6


def without_provenance(metrics: dict[str, Any]) -> dict[str, Any]:
    copy = json.loads(json.dumps(metrics))
    for section, key in PROVENANCE_PATHS:
        if isinstance(copy.get(section), dict):
            copy[section].pop(key, None)
    return copy


def diff_values(committed: Any, measured: Any, path: str = "") -> list[str]:
    """Lines saying what differs between the committed JSON value and the measured one.

    Lists of strings (the address lists) are compared as sets and the lines name the addresses, so a function that the
    snapshot claims and the build does not reproduce is in the output, not only a count."""
    here = path or "<top>"
    if isinstance(committed, dict) and isinstance(measured, dict):
        lines: list[str] = []
        for key in sorted(committed.keys() | measured.keys()):
            there = f"{path}.{key}" if path else key
            if key not in measured:
                lines.append(f"{there}: committed, but this build does not measure it")
            elif key not in committed:
                lines.append(f"{there}: measured by this build, missing from the committed snapshot")
            else:
                lines += diff_values(committed[key], measured[key], there)
        return lines
    if (isinstance(committed, list) and isinstance(measured, list)
            and all(isinstance(x, str) for x in committed + measured)):
        lines = []
        for label, only in (("only in the committed snapshot", sorted(set(committed) - set(measured))),
                            ("only in this build", sorted(set(measured) - set(committed)))):
            if only:
                shown = ", ".join(only[:DIFF_LIMIT]) + (", ..." if len(only) > DIFF_LIMIT else "")
                lines.append(f"{here}: {len(only)} {label} ({shown})")
        return lines
    if committed != measured:
        return [f"{here}: committed {json.dumps(committed)[:80]}, this build measured {json.dumps(measured)[:80]}"]
    return []


def check_endpoints(directory: Path, metrics: dict[str, Any], matching_badge: dict[str, Any], linked_badge: dict[str, Any]) -> list[str]:
    """Everything in which the snapshot files of DIRECTORY differ from the ones just measured (empty: they are the same)."""
    problems: list[str] = []
    for name, measured in endpoint_payloads(metrics, matching_badge, linked_badge).items():
        committed = load_json(directory / name, f"committed {name}")
        if name == "metrics.json" and isinstance(committed, dict):
            committed, measured = without_provenance(committed), without_provenance(measured)
        problems += [f"{name}: {line}" for line in diff_values(committed, measured)]
    return problems


def validate_badge(payload: Any, label: str, count: int, total: int) -> None:
    expected = badge(label, count, total)
    if payload != expected:
        raise ProgressError(f"invalid {label}.json: expected schema, message, and color do not agree with metrics")


def validate_address_list(value: Any, name: str, windows: dict[int, int | None]) -> set[str]:
    """Validate a canonical endpoint address list against function metadata."""
    if not isinstance(value, list):
        raise ProgressError(f"malformed metrics endpoint: {name} addresses must be a list")

    addresses: set[str] = set()
    for address in value:
        if (not isinstance(address, str)
                or len(address) != 8
                or any(character not in "0123456789abcdef" for character in address)):
            raise ProgressError(
                f"invalid metrics endpoint: {name} address must be canonical lowercase 8-digit hex"
            )
        if address in addresses:
            raise ProgressError(f"invalid metrics endpoint: duplicate {name} address {address}")
        if int(address, 16) not in windows:
            raise ProgressError(f"invalid metrics endpoint: unknown {name} address {address}")
        addresses.add(address)
    return addresses


def _validate_status_counts(value: Any, name: str) -> dict[str, int]:
    if not isinstance(value, dict):
        raise ProgressError(f"malformed metrics endpoint: {name} must be an object")
    if any(
        not isinstance(status, str)
        or not isinstance(count, int)
        or isinstance(count, bool)
        or count < 0
        for status, count in value.items()
    ):
        raise ProgressError(f"malformed metrics endpoint: invalid {name}")
    return value


def _validate_matching_summary(
    summary: Any,
    name: str,
    total: int,
    allowed_addresses: set[str],
    raw_rows: int,
    ignored_unknown_rows: int,
    windows: dict[int, int | None],
) -> set[str]:
    if not isinstance(summary, dict):
        raise ProgressError(f"malformed metrics endpoint: {name} must be an object")
    matched_body_bytes = summary.get("matched_body_bytes")
    if (
        not isinstance(matched_body_bytes, int)
        or isinstance(matched_body_bytes, bool)
        or matched_body_bytes < 0
    ):
        raise ProgressError(f"invalid metrics endpoint: {name}.matched_body_bytes")
    matching_count = summary.get("count")
    if (
        not isinstance(matching_count, int)
        or isinstance(matching_count, bool)
        or matching_count < 0
        or matching_count > total
    ):
        raise ProgressError(f"invalid metrics endpoint: {name}.count")
    if summary.get("percent") != percentage(matching_count, total):
        raise ProgressError(f"invalid metrics endpoint: {name}.percent")
    addresses = validate_address_list(summary.get("addresses"), f"{name}.matching", windows)
    if not addresses.issubset(allowed_addresses):
        raise ProgressError(f"invalid metrics endpoint: {name} addresses outside its scope")
    if matching_count != len(addresses):
        raise ProgressError(f"invalid metrics endpoint: {name} count does not agree with addresses")

    known_rows = summary.get("known_rows")
    unique_known_addresses = summary.get("unique_known_addresses")
    duplicate_rows = summary.get("duplicate_rows")
    diagnostic_counts = (known_rows, unique_known_addresses, duplicate_rows)
    if any(
        not isinstance(count, int) or isinstance(count, bool) or count < 0
        for count in diagnostic_counts
    ):
        raise ProgressError(f"invalid metrics endpoint: {name} row diagnostics")
    if known_rows + ignored_unknown_rows != raw_rows:
        raise ProgressError(f"invalid metrics endpoint: {name} row totals")
    if (
        unique_known_addresses > known_rows
        or duplicate_rows != known_rows - unique_known_addresses
        or unique_known_addresses > total
        or matching_count > unique_known_addresses
    ):
        raise ProgressError(f"invalid metrics endpoint: inconsistent {name} row diagnostics")
    return addresses


def _validate_linked_summary(
    summary: Any,
    name: str,
    total: int,
    allowed_addresses: set[str],
    matching_addresses: set[str],
    windows: dict[int, int | None],
) -> set[str]:
    if not isinstance(summary, dict):
        raise ProgressError(f"malformed metrics endpoint: {name} must be an object")
    count = summary.get("count")
    if not isinstance(count, int) or isinstance(count, bool) or count < 0 or count > total:
        raise ProgressError(f"invalid metrics endpoint: {name}.count")
    if summary.get("percent") != percentage(count, total):
        raise ProgressError(f"invalid metrics endpoint: {name}.percent")
    addresses = validate_address_list(summary.get("addresses"), name, windows)
    if not addresses.issubset(allowed_addresses):
        raise ProgressError(f"invalid metrics endpoint: {name} addresses outside its scope")
    if count != len(addresses):
        raise ProgressError(f"invalid metrics endpoint: {name} count does not agree with addresses")
    if not addresses.issubset(matching_addresses):
        raise ProgressError(f"invalid metrics endpoint: {name} addresses must be a subset of matching addresses")
    return addresses


def validate_endpoints(directory: Path, windows: dict[int, int | None]) -> None:
    metrics = load_json(directory / "metrics.json", "metrics endpoint")
    matching_badge = load_json(directory / "matching.json", "matching endpoint")
    linked_badge = load_json(directory / "linked.json", "linked endpoint")
    if not isinstance(metrics, dict):
        raise ProgressError("malformed metrics endpoint: top level must be an object")
    required = {
        "schema_version", "scope", "source", "total", "matching", "linked",
        "status_counts", "gate", "whole_executable", "hashes", "build_succeeded",
    }
    missing = sorted(required - metrics.keys())
    if missing:
        raise ProgressError(f"malformed metrics endpoint: missing {', '.join(missing)}")
    if metrics["schema_version"] != SCHEMA_VERSION:
        raise ProgressError("invalid metrics endpoint schema_version")

    scope = metrics["scope"]
    if (
        not isinstance(scope, dict)
        or scope.get("name") != "essential"
        or scope.get("label") != "Essential Persona-specific functions"
        or not isinstance(scope.get("policy"), str)
        or not scope["policy"]
    ):
        raise ProgressError("invalid metrics endpoint: essential scope")
    scope_addresses = validate_address_list(scope.get("addresses"), "scope", windows)
    if metrics["total"] != len(scope_addresses):
        raise ProgressError("invalid metrics endpoint total")
    essential_total = metrics["total"]
    whole = metrics["whole_executable"]
    if not isinstance(whole, dict) or whole.get("total") != len(windows):
        raise ProgressError("invalid metrics endpoint whole-executable total")
    whole_total = whole["total"]

    source = metrics["source"]
    if not isinstance(source, dict):
        raise ProgressError("malformed metrics endpoint: source must be an object")
    if (
        not isinstance(source.get("verifier_report"), str)
        or not source["verifier_report"]
        or not isinstance(source.get("linked_report"), str)
        or not source["linked_report"]
        or source.get("function_scope_policy") != scope["policy"]
    ):
        raise ProgressError("malformed metrics endpoint: invalid source report provenance")
    raw_rows = source.get("raw_rows")
    scope_rows = source.get("scope_rows")
    ignored_unknown_rows = source.get("ignored_unknown_rows")
    scope_ignored_unknown_rows = source.get("scope_ignored_unknown_rows")
    source_counts = (raw_rows, scope_rows, ignored_unknown_rows, scope_ignored_unknown_rows)
    if any(
        not isinstance(count, int) or isinstance(count, bool) or count < 0
        for count in source_counts
    ):
        raise ProgressError("invalid metrics endpoint: source row diagnostics")
    if scope_rows > raw_rows or ignored_unknown_rows > raw_rows or scope_ignored_unknown_rows > scope_rows:
        raise ProgressError("invalid metrics endpoint: inconsistent source row diagnostics")

    essential_status_counts = _validate_status_counts(metrics["status_counts"], "status_counts")
    whole_status_counts = _validate_status_counts(whole.get("status_counts"), "whole_executable.status_counts")
    if sum(essential_status_counts.values()) != scope_rows:
        raise ProgressError("invalid metrics endpoint: scope rows must equal status count total")
    if sum(whole_status_counts.values()) != raw_rows:
        raise ProgressError("invalid metrics endpoint: raw rows must equal whole status count total")
    hashes = metrics["hashes"]
    if (
        not isinstance(hashes, dict)
        or not isinstance(hashes.get("retail_sha1"), str)
        or not hashes["retail_sha1"]
        or not isinstance(hashes.get("image_sha1"), str)
        or not hashes["image_sha1"]
    ):
        raise ProgressError("malformed metrics endpoint: invalid build hashes")
    if metrics["build_succeeded"] is not True:
        raise ProgressError("invalid metrics endpoint: build_succeeded must be true")

    matching_addresses = _validate_matching_summary(
        metrics["matching"], "matching", essential_total, scope_addresses,
        scope_rows, scope_ignored_unknown_rows, windows,
    )
    gate = metrics["gate"]
    expected_remaining = essential_total - len(matching_addresses)
    if (
        not isinstance(gate, dict)
        or gate.get("name") != "essential_functions"
        or gate.get("label") != "Essential Persona-specific functions"
        or gate.get("remaining") != expected_remaining
        or gate.get("complete") != (essential_total > 0 and expected_remaining == 0)
        or gate.get("requires_every_function_to_match") is not True
        or gate.get("whole_executable_identity_is_separate") is not True
    ):
        raise ProgressError("invalid metrics endpoint: essential completion gate")
    whole_matching_addresses = _validate_matching_summary(
        whole.get("matching"), "whole_executable.matching", whole_total, set(
            f"{address:08x}" for address in windows
        ), raw_rows, ignored_unknown_rows, windows,
    )
    linked_addresses = _validate_linked_summary(
        metrics["linked"], "linked", essential_total, scope_addresses,
        matching_addresses, windows,
    )
    whole_linked_addresses = _validate_linked_summary(
        whole.get("linked"), "whole_executable.linked", whole_total, set(
            f"{address:08x}" for address in windows
        ), whole_matching_addresses, windows,
    )
    if not linked_addresses.issubset(whole_linked_addresses):
        raise ProgressError("invalid metrics endpoint: essential linked addresses exceed whole linked addresses")
    validate_badge(matching_badge, "matching", len(matching_addresses), essential_total)
    validate_badge(linked_badge, "linked", len(linked_addresses), essential_total)
    validate_byte_progress(directory, metrics.get("bytes"), whole_total, raw_rows)


# ---------------------------------------------------------------------------------------------------------------
# The figures quoted in README.md and docs/progress.md. `--write-readme` rewrites them from metrics.json and
# `--validate-dir D --readme README.md` fails when one is stale, so a gate's snapshot refresh is one command and
# nothing is typed by hand. A spot is a sentence or table row with {name} placeholders for the numbers; the
# words around them may wrap differently from the template (a space matches any run of whitespace).

README_SPOTS = (
    "| Game code (first-party C) | **{gp}%** ({gm} of {gb} KiB) | {gfm} of {gft} ({gfp}%) |",
    "| Whole executable | **{ep}%** ({em} of {eb} KiB) | {efm} of {eft} ({efp}%) |",
    "{vp}% of its bytes match.",
    "Of the {et} essential Persona-specific functions {emc} match ({emp}%) and {elc} are linked from C ({elp}%); "
    "across the whole executable {wlc} of {wt} functions are linked from C ({wlp}%)",
)
PROGRESS_DOC_SPOTS = (
    "the total is {eb} KiB of the 9,096,860-byte ELF",
    "| Game code | {gp}% ({gm} of {gb} KiB) | {gfm} of {gft} |",
    "| Vendor code | {vp}% ({vm} of {vb} KiB) | {vfm} of {vft} |",
    "| Whole executable | {ep}% ({em} of {eb} KiB) | {efm} of {eft} |",
    "| Essential (`config/function_scope.json`) | {et} | {emc} ({emp}%) | {elc} ({elp}%) |",
    "| Whole executable | {wt} ({wr} with a verifier row) | {wmc} ({wmp}%) | {wlc} ({wlp}%) |",
)
STATUS_PARAGRAPH = re.compile(r"Essential statuses: .*?executable-wide\.", re.S)


def figure_values(metrics: dict[str, Any]) -> dict[str, str]:
    """Every number the spots quote, as the text they show."""
    sizes, whole = metrics["bytes"], metrics["whole_executable"]
    game, vendor, exe = sizes["game_code"], sizes["vendor"], sizes["executable"]

    def kib(value: int) -> str:
        return f"{value / 1024:,.0f}"

    def share(part: int, total: int, digits: int) -> str:
        return f"{part / total * 100:.{digits}f}" if total else "0"

    def rounded(value: float) -> str:
        return str(round(value, 3))

    return {
        "gp": share(game["matching_bytes"], game["bytes"], 2), "gm": kib(game["matching_bytes"]), "gb": kib(game["bytes"]),
        "gfm": f"{game['matching']:,}", "gft": f"{game['functions']:,}", "gfp": share(game["matching"], game["functions"], 1),
        "vp": share(vendor["matching_bytes"], vendor["bytes"], 2), "vm": kib(vendor["matching_bytes"]), "vb": kib(vendor["bytes"]),
        "vfm": f"{vendor['matching']:,}", "vft": f"{vendor['functions']:,}",
        "ep": share(exe["matching_bytes"], exe["bytes"], 2), "em": kib(exe["matching_bytes"]), "eb": kib(exe["bytes"]),
        "efm": f"{exe['matching']:,}", "eft": f"{exe['functions']:,}", "efp": share(exe["matching"], exe["functions"], 1),
        "et": f"{metrics['total']:,}", "emc": f"{metrics['matching']['count']:,}", "emp": rounded(metrics["matching"]["percent"]),
        "elc": f"{metrics['linked']['count']:,}", "elp": rounded(metrics["linked"]["percent"]),
        "wt": f"{whole['total']:,}", "wr": f"{whole['matching']['known_rows']:,}",
        "wmc": f"{whole['matching']['count']:,}", "wmp": rounded(whole["matching"]["percent"]),
        "wlc": f"{whole['linked']['count']:,}", "wlp": rounded(whole["linked"]["percent"]),
    }


def status_paragraph(metrics: dict[str, Any]) -> str:
    def listing(counts: dict[str, int]) -> str:
        items = [f"{count:,} `{status}`" for status, count in counts.items()]
        return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]

    whole = metrics["whole_executable"]
    text = (
        f"Essential statuses: {listing(metrics['status_counts'])}. Whole-executable statuses: {listing(whole['status_counts'])}. "
        "Matched body bytes (the compiled object sizes, not the retail windows) are "
        f"{metrics['matching']['matched_body_bytes']:,} in the essential scope and "
        f"{whole['matching']['matched_body_bytes']:,} executable-wide."
    )
    return textwrap.fill(text, width=96, break_long_words=False, break_on_hyphens=False)


def spot_pattern(template: str) -> tuple[re.Pattern[str], list[str]]:
    parts = re.split(r"\{(\w+)\}", template)
    pattern, names = "", []
    for index, part in enumerate(parts):
        if index % 2 == 0:
            pattern += r"\s+".join(re.escape(word) for word in part.split(" "))
        else:
            pattern += rf"(?P<{part}>[\d.,]+)"
            names.append(part)
    return re.compile(pattern), names


def fill_spots(text: str, spots: tuple[str, ...], values: dict[str, str], metrics: dict[str, Any] | None = None,
               ) -> tuple[str, list[str]]:
    """-> (TEXT with every spot showing VALUES, the templates that are not in TEXT). LF text only."""
    missing = []
    for template in spots:
        pattern, names = spot_pattern(template)

        def replace(match: re.Match[str]) -> str:
            out, position, base = [], 0, match.start()
            for name in names:
                start, end = match.span(name)
                out += [match.group(0)[position:start - base], values[name]]
                position = end - base
            return "".join(out) + match.group(0)[position:]

        text, count = pattern.subn(replace, text)
        if not count:
            missing.append(template)
    if metrics is not None:
        fresh = status_paragraph(metrics)
        text, count = STATUS_PARAGRAPH.subn(
            lambda found: found.group(0) if found.group(0).split() == fresh.split() else fresh, text)
        if not count:
            missing.append("the 'Essential statuses: ... executable-wide.' paragraph")
    return text, missing


def figure_files(readme: Path) -> list[tuple[Path, tuple[str, ...], bool]]:
    """(file, spots, has the status paragraph): README.md, and the docs/progress.md beside it when there is one."""
    files = [(readme, README_SPOTS, False)]
    doc = readme.parent / "docs" / "progress.md"
    if doc.is_file():
        files.append((doc, PROGRESS_DOC_SPOTS, True))
    return files


def read_text_lf(path: Path) -> tuple[str, str]:
    raw = path.read_bytes().decode("utf-8")
    return raw.replace("\r\n", "\n"), "\r\n" if "\r\n" in raw else "\n"


def write_readme(readme: Path, metrics: dict[str, Any]) -> list[Path]:
    """Rewrite the figures of README.md and docs/progress.md, keeping each file's line endings. -> files changed."""
    values, changed = figure_values(metrics), []
    for path, spots, with_status in figure_files(readme):
        old, eol = read_text_lf(path)
        new, missing = fill_spots(old, spots, values, metrics if with_status else None)
        if missing:
            raise ProgressError(f"{path.name} has no place for: " + "; ".join(missing)
                                + " (the spots are README_SPOTS / PROGRESS_DOC_SPOTS in tools/progress.py)")
        if new != old:
            path.write_bytes(new.replace("\n", eol).encode("utf-8"))
            changed.append(path)
    return changed


def validate_readme(path: Path, metrics: dict[str, Any]) -> None:
    """README.md quotes the headline figures of metrics.json, and so does every figure spot present in it and in the
    docs/progress.md beside it (`--write-readme` rewrites them)."""
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ProgressError(f"cannot read README: {path}: {exc}") from exc
    fix = f"run tools/progress.py --write-readme {path.name} together with --write-dir, or update the table"
    for group in ("game_code", "executable"):
        entry = metrics["bytes"][group]
        quoted = (
            f"**{entry['matching_bytes'] / entry['bytes'] * 100:.2f}%** "
            f"({entry['matching_bytes'] / 1024:,.0f} of {entry['bytes'] / 1024:,.0f} KiB)"
        )
        if quoted not in text:
            raise ProgressError(f"{path.name} does not quote the {group} byte figure {quoted}; {fix}")
        count = f"{entry['matching']:,} of {entry['functions']:,}"
        if count not in text:
            raise ProgressError(f"{path.name} does not quote the {group} function count {count}; {fix}")
    values = figure_values(metrics)
    for file, spots, with_status in figure_files(path):
        old, _eol = read_text_lf(file)
        stale = []
        for template in spots:
            pattern, _names = spot_pattern(template)
            for match in pattern.finditer(old):
                fresh, _missing = fill_spots(match.group(0), (template,), values)
                if fresh != match.group(0):
                    stale.append(f"{' '.join(match.group(0).split())!r} should read {' '.join(fresh.split())!r}")
        if with_status:
            found = STATUS_PARAGRAPH.search(old)
            if found and found.group(0).split() != status_paragraph(metrics).split():
                stale.append("the 'Essential statuses: ...' paragraph")
        if stale:
            raise ProgressError(f"{file.name} quotes stale figures: " + "; ".join(stale[:4]) + f". {fix[0].upper()}{fix[1:]}.")


def validate_byte_progress(directory: Path, summary: Any, function_total: int, raw_rows: int) -> None:
    """The byte groups of metrics.json agree with each other and with their two badge files."""
    if not isinstance(summary, dict) or set(summary) != set(BYTE_GROUPS):
        raise ProgressError("malformed metrics endpoint: bytes must hold game_code, vendor and executable")
    for name, entry in summary.items():
        if not isinstance(entry, dict):
            raise ProgressError(f"malformed metrics endpoint: bytes.{name} must be an object")
        counts = [entry.get(key) for key in ("functions", "matching", "bytes", "matching_bytes")]
        if any(not isinstance(c, int) or isinstance(c, bool) or c < 0 for c in counts):
            raise ProgressError(f"invalid metrics endpoint: bytes.{name} counts")
        functions, matching, size, matching_size = counts
        if matching > functions or matching_size > size or entry.get("percent") != percentage(matching_size, size):
            raise ProgressError(f"invalid metrics endpoint: bytes.{name} totals")
    for key in ("functions", "matching", "bytes", "matching_bytes"):
        if summary["game_code"][key] + summary["vendor"][key] != summary["executable"][key]:
            raise ProgressError(f"invalid metrics endpoint: bytes.{key} of game_code and vendor do not add up")
    if summary["executable"]["functions"] > function_total or summary["executable"]["functions"] > raw_rows:
        raise ProgressError("invalid metrics endpoint: bytes cover more functions than the executable has")
    for group, label in BYTE_BADGES:
        payload = load_json(directory / f"{group}.json", f"{group} endpoint")
        if payload != bytes_badge(label, summary[group]):
            raise ProgressError(f"invalid {group}.json: message and color do not agree with metrics bytes")


def print_human(report: dict[str, Any], windows: dict[int, int | None], metrics: dict[str, Any]) -> None:
    results = report_results(report, windows)
    per_dir: dict[str, list[int]] = collections.defaultdict(lambda: [0, 0])
    essential_addresses = set(metrics["scope"]["addresses"])
    for row in results:
        if f"{canonical_address(row['addr']):08x}" not in essential_addresses:
            continue
        pieces = Path(row["file"].replace("\\", "/")).parts
        top = pieces[1] if len(pieces) > 1 else "."
        per_dir[top][1] += 1
        if row["status"] == "MATCH":
            per_dir[top][0] += 1

    matching = metrics["matching"]
    whole = metrics["whole_executable"]
    print("Persona 3 FES decompilation progress")
    print("=" * 40)
    for group, title in (("game_code", "game code"), ("vendor", "vendor code"), ("executable", "whole executable")):
        entry = metrics["bytes"][group]
        print(
            f"{title:25} : {entry['percent']:.2f}% of bytes  "
            f"({entry['matching_bytes']:,} of {entry['bytes']:,}; {entry['matching']:,} of {entry['functions']:,} functions)"
        )
    print()
    print(f"essential functions       : {metrics['total']}")
    print(f"functions in executable   : {whole['total']}")
    print(f"essential functions with C: {metrics['source']['scope_rows']} scanned")
    print(f"all functions with C      : {metrics['source']['raw_rows']} scanned")
    print(f"  essential MATCH         : {matching['count']}  ({matching['percent']}% of essential)")
    gate = metrics["gate"]
    print(
        f"  essential gate          : "
        f"{'PASS' if gate['complete'] else 'INCOMPLETE'} "
        f"({gate['remaining']} remaining)"
    )
    print(
        f"  whole-image MATCH       : {whole['matching']['count']}  "
        f"({whole['matching']['percent']}% of all)"
    )
    for status, count in metrics["status_counts"].items():
        if status != "MATCH":
            print(f"  essential {status:13}: {count}")
    print(f"matched essential bytes   : {matching['matched_body_bytes']:,}")
    print(f"matched all-image bytes   : {whole['matching']['matched_body_bytes']:,}")
    print()
    print("essential by directory (matched / written):")
    for directory in sorted(per_dir):
        matched, written = per_dir[directory]
        print(f"  {directory:20} {matched:4d} / {written:4d}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--report", type=Path)
    ap.add_argument("--linked-report", type=Path)
    ap.add_argument("--write-dir", type=Path)
    ap.add_argument("--validate-dir", type=Path)
    ap.add_argument("--check-dir", type=Path, metavar="DIR",
                    help="with --report and --linked-report: fail unless the committed snapshot in DIR is what these "
                         "reports measure (the report paths it records are not compared); with --readme, the README "
                         "and docs/progress.md figures too")
    ap.add_argument("--readme", type=Path, help="with --validate-dir or --check-dir: also check the figures this README "
                                                "(and the docs/progress.md beside it) quote")
    ap.add_argument("--write-readme", type=Path, metavar="README",
                    help="with --write-dir: rewrite the figures in this README and the docs/progress.md beside it")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    try:
        windows = load_windows()
        if args.validate_dir is not None:
            if args.report is not None or args.linked_report is not None or args.write_dir is not None or args.json:
                raise ProgressError("--validate-dir cannot be combined with report, write, or json options")
            validate_endpoints(args.validate_dir, windows)
            if args.readme is not None:
                validate_readme(args.readme, load_json(args.validate_dir / "metrics.json", "metrics endpoint"))
            return

        if args.check_dir is not None:
            if args.write_dir is not None or args.write_readme is not None or args.json:
                raise ProgressError("--check-dir only reads: it cannot be combined with --write-dir, --write-readme or --json")
            if args.report is None or args.linked_report is None:
                raise ProgressError("--check-dir needs the --report and --linked-report of the build it checks")
        report, verifier_source = load_report(args.report)
        linked_report = None
        linked_source = None
        if args.linked_report is not None:
            raw_linked = load_json(args.linked_report, "linked report")
            check_linked_fresh(args.linked_report, raw_linked)
            linked_report = validate_linked_report(raw_linked, windows)
            linked_source = str(args.linked_report)
        if args.write_dir is not None and linked_report is None:
            raise ProgressError("--write-dir requires a successful --linked-report")
        if args.write_readme is not None and args.write_dir is None:
            raise ProgressError("--write-readme needs --write-dir: the figures come from the snapshot being written")

        metrics, matching_badge, linked_badge = make_metrics(
            report, windows, linked_report, verifier_source, linked_source,
        )
        if args.check_dir is not None:
            problems = check_endpoints(args.check_dir, metrics, matching_badge, linked_badge)
            if args.readme is not None:
                try:
                    validate_readme(args.readme, metrics)
                except ProgressError as exc:
                    problems.append(str(exc))
            if problems:
                raise ProgressError(f"the committed snapshot in {args.check_dir} is not what this build measures:"
                                    + "".join(f"\n  {line}" for line in problems))
            game, whole = metrics["bytes"]["game_code"], metrics["bytes"]["executable"]
            print(f"progress: {args.check_dir} is what this build measures: game code {game['percent']:.2f}% "
                  f"({game['matching']:,} of {game['functions']:,} functions, {game['matching_bytes']:,} of {game['bytes']:,} bytes), "
                  f"whole executable {whole['percent']:.2f}%, {metrics['linked']['count']:,} essential functions linked from C")
            return
        if args.write_dir is not None:
            write_endpoints(args.write_dir, metrics, matching_badge, linked_badge)
            if args.write_readme is not None:
                for changed in write_readme(args.write_readme, metrics):
                    print(f"progress: rewrote the figures in {changed}", file=sys.stderr)
        if args.json:
            source = metrics["source"]
            whole = metrics["whole_executable"]
            json.dump({
                "functions_total": metrics["total"],
                "functions_total_whole_executable": whole["total"],
                "functions_scanned": source["scope_rows"],
                "functions_scanned_whole_executable": source["raw_rows"],
                "functions_matched": metrics["matching"]["count"],
                "essential_gate_complete": metrics["gate"]["complete"],
                "essential_functions_remaining": metrics["gate"]["remaining"],
                "functions_matched_whole_executable": whole["matching"]["count"],
                "functions_nonmatching": metrics["status_counts"].get("NONMATCHING", 0),
                "functions_nonmatching_whole_executable": whole["status_counts"].get("NONMATCHING", 0),
                "matched_code_bytes": metrics["matching"]["matched_body_bytes"],
                "matched_code_bytes_whole_executable": whole["matching"]["matched_body_bytes"],
                "bytes_game_code": metrics["bytes"]["game_code"],
                "bytes_vendor": metrics["bytes"]["vendor"],
                "bytes_executable": metrics["bytes"]["executable"],
                "matched_pct_of_known": metrics["matching"]["percent"],
                "matched_pct_of_whole_executable": whole["matching"]["percent"],
                "matched_pct_of_scanned": round(
                    100 * metrics["matching"]["count"] / source["scope_rows"], 2,
                ) if source["scope_rows"] else 0,
            }, sys.stdout, indent=2)
            sys.stdout.write("\n")
        else:
            print_human(report, windows, metrics)
    except ProgressError as exc:
        print(f"progress: error: {exc}", file=sys.stderr)
        raise SystemExit(2) from exc


if __name__ == "__main__":
    main()
