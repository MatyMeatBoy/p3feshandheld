#!/usr/bin/env python3
"""Plan names for task callbacks from the kwlnTaskCreate task-name strings (input of tools/rename.py).

Every `kwlnTaskCreate(parent, "name", priority, update, destroy, work)` call names its task in the binary: the
string is a literal in the source or a `D_xxxxxxxx` / `DAT_xxxxxxxx` data name whose text is read from image.bin.
The argument position gives the callback its role (update, destroy), and the function that makes the call is the
task's creator. So a placeholder callback used by exactly one task, and a placeholder creator that makes exactly
one task, get a name built from the module prefix, the role and the task's own words:

    h_campStatusUpdatePersonaDrawTask   (task "H_CampStatusPersonaDraw")
    K_VPad_CreateFieldEditorTask        (task "field editor")

    python tools/rename_tasks.py --out build/rename_tasks.json
    python tools/rename.py build/rename_tasks.json src/Camp/_h_camp_status.c --commit "{stem}: {n} task functions ..."

Only unambiguous cases are planned: a callback shared by several tasks, two roles claiming one function, two
functions claiming one name, and a task name with characters that are not letters, digits, spaces or underscores
are left alone. Files a lane is editing (config/rename_exclude.txt) are not planned. Each entry's reason names
the task string and no placeholder function. The module prefix of a file is PREFIX below (the style that file's
real names already use), else the file's stem.
"""
from __future__ import annotations

import argparse
import collections
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fnrange  # noqa: E402
import name_audit as N  # noqa: E402
import rename  # noqa: E402
import symnames  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
IMAGE = REPO / "image.bin"
IMAGE_BASE = 0x100000
VENDOR = re.compile(r"src/(?:rw|sce|cri|lib)/|src/(?:libc_core|libcdvd|crt0|_moddi3|_divdi3)")
CALL = re.compile(r"\b(kwlnTaskCreate|kwlnTaskCreateWithAutoPriority|kwlnTaskInitEx)\s*\(")
# the prefix each module's existing real names use (a file not listed takes its stem)
PREFIX = {
    "src/Battle/btlEffect.c": "btlEffect", "src/Camp/_h_camp_comu.c": "h_campComu", "src/Camp/_h_camp_fr_status.c": "h_campFrStatus",
    "src/Camp/_h_camp_persona.c": "h_campPersona", "src/Camp/_h_camp_status.c": "h_campStatus",
    "src/Camp/_h_camp_system.c": "h_campSystem", "src/Camp/h_camp.c": "h_camp", "src/Event/mt_evtCardEffect.c": "evtCardEffect",
    "src/Event/mt_evtCustomEvent.c": "evtCustomEvent", "src/Event/mt_evtMessage.c": "evtMessage", "src/Event/mt_misc.c": "mtMisc",
    "src/Graphics/Model/mdlEffect.c": "mdlEffect", "src/Kosaka/Field/k_dungeon.c": "K_FldDungeon_",
    "src/Kosaka/Field/k_field.c": "K_Field_", "src/Kosaka/Field/k_fldCamera.c": "K_FldCamera_",
    "src/Kosaka/Field/k_fldFilter.c": "K_FldFilter_", "src/Kosaka/Field/k_fldrc.c": "K_Fldrc_",
    "src/Kosaka/Field/k_sceneDraw.c": "K_SceneDraw_", "src/Kosaka/k_clump.c": "K_Clump_", "src/Kosaka/k_draw.c": "K_Draw_",
    "src/Kosaka/k_fldPosEdit.c": "K_FldPosEdit_", "src/Kosaka/k_spipe.c": "K_SPipe_", "src/Kosaka/k_support.c": "K_Support_",
    "src/Kosaka/k_vpad.c": "K_VPad_", "src/Main/Battle/Panel/bp_root.c": "bpRoot", "src/Main/Battle/Result/br_item.c": "brItem",
    "src/Main/Battle/Result/br_root.c": "brRoot", "src/Main/Battle/Result/brp_root.c": "brpRoot", "src/Main/OpEd/ed_sr.c": "edSr",
    "src/comuTimerSequence.c": "comuTimer", "src/Yajima/y_misc.c": "Y_Misc_", "src/Yajima/y_stparts.c": "Y_StParts_",
    "src/Yajima/y_timeLimit.c": "Y_TimeLimit_", "src/h_permixefc.c": "h_permixefc",
    "src/Kosaka/Field/k_fldFrame.c": "K_FldFrame_", "src/Kosaka/Field/k_unit.c": "K_FldUnit_", "src/Graphics/Effect/eff_afpack.c": "AfPack",
}


def prefix_of(rel):
    if rel in PREFIX:
        return PREFIX[rel]
    stem = Path(rel).stem.lstrip("_")
    return stem[0].lower() + stem[1:]


def words_of(text):
    def cap(word):
        if len(word) > 1 and word.isupper() and word.isalpha():
            word = word.lower()
        return word[0].upper() + word[1:] if word else word

    return [cap(w) for w in re.findall(r"[A-Z]+(?![a-z])|[A-Z]?[a-z0-9]+|[0-9]+[A-Za-z]*", text.replace("_", " "))]


def thing(task, prefix):
    """The task's words without the leading ones the module prefix already says."""
    if not re.fullmatch(r"[A-Za-z0-9_ ]+", task):
        return None
    words = words_of(task)
    prefix_words = [w.lower() for w in re.findall(r"[A-Z]+(?![a-z])|[A-Z]?[a-z0-9]+", prefix.replace("_", " "))]
    k = pi = 0
    while k < len(words) - 1 and pi < len(prefix_words) and words[k].lower() == prefix_words[pi]:
        k += 1
        pi += 1
    if k == 0 and len(words) > 1:
        for skip in (1, 2):
            pj, kk = skip, 0
            while kk < len(words) - 1 and pj < len(prefix_words) and words[kk].lower() == prefix_words[pj]:
                kk += 1
                pj += 1
            if kk:
                k = kk
                break
    if k == 0 and len(words) > 1 and len(words[0]) == 1 and words[0].lower() in "yhk":
        k = 1
    return "".join(words[k:])


def task_name(arg, image):
    arg = arg.strip()
    m = re.match(r'^(?:\(const char \*\))?"(.*)"$', arg)
    if m:
        return m.group(1)
    address = symnames.name_address(arg)
    if not address:
        return None
    offset = address - IMAGE_BASE
    if offset < 0 or offset >= len(image):
        return None
    raw = image[offset:offset + 64].split(b"\0")[0]
    try:
        text = raw.decode("ascii")
    except UnicodeDecodeError:
        return None
    return text if text and all(32 <= ord(c) < 127 for c in text) else None


def split_args(text):
    out, depth, start = [], 0, 0
    for k, c in enumerate(text):
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        elif c == "," and depth == 0:
            out.append(text[start:k].strip())
            start = k + 1
    out.append(text[start:].strip())
    return out


def collect(image):
    """Every task creation: {addr (of the enclosing function), file, enc, call, task, name_arg, upd, des}."""
    calls = []
    for path in sorted((REPO / "src").rglob("*.c")):
        rel = path.relative_to(REPO).as_posix()
        if VENDOR.search(rel):
            continue
        for addr, f in fnrange.functions(path).items():
            body = f["body"]
            for m in CALL.finditer(body):
                depth, j = 1, m.end()
                while j < len(body) and depth:
                    depth += {"(": 1, ")": -1}.get(body[j], 0)
                    j += 1
                args = split_args(body[m.end():j - 1])
                name_i, upd_i, des_i = {"kwlnTaskCreateWithAutoPriority": (2, 3, 4), "kwlnTaskInitEx": (0, 4, 5)}.get(m.group(1), (1, 3, 4))
                if len(args) <= des_i:
                    continue
                clean = lambda a: re.sub(r"^\(Kwln\w+\)\s*", "", a.strip())  # noqa: E731
                calls.append(dict(addr=addr, file=rel, enc=f["name"], call=m.group(1), task=task_name(args[name_i], image),
                                  name_arg=args[name_i], upd=clean(args[upd_i]), des=clean(args[des_i])))
    return calls


def plan_names(calls, exclude):
    defs = {}
    for path in sorted((REPO / "src").rglob("*.c")):
        rel = path.relative_to(REPO).as_posix()
        for addr, f in fnrange.functions(path).items():
            if f["name"]:
                defs.setdefault(addr, (rel, f["name"]))
    uses = {"upd": collections.Counter(), "des": collections.Counter()}
    creators = collections.defaultdict(list)
    for t in calls:
        for key in uses:
            m = rename.PLACEHOLDER.match(t[key])
            if m:
                uses[key][int(m.group(1), 16)] += 1
        creators[t["addr"]].append(t)

    wanted = {}

    def add(addr, new, reason):
        rel, current = defs.get(addr, (None, None))
        if rel and N.is_placeholder(current) and not rename.is_excluded(rel, exclude):
            wanted.setdefault(addr, []).append((new, reason, rel))

    def how(t):
        return "literal" if t["name_arg"].startswith('"') else t["name_arg"][:20]

    for t in calls:
        if not t["task"]:
            continue
        for key, role in (("upd", "Update"), ("des", "Destroy")):
            m = rename.PLACEHOLDER.match(t[key])
            if not m or uses[key][int(m.group(1), 16)] != 1 or int(m.group(1), 16) not in defs:
                continue
            address = int(m.group(1), 16)
            pre = prefix_of(defs[address][0])
            th = thing(t["task"], pre)
            if th:
                add(address, f"{pre}{role}{th}" + ("" if th.endswith("Task") else "Task"),
                    f"{role.lower()} callback of the \"{t['task']}\" task (the name string {how(t)} is passed to {t['call']} with it)")
        if len(creators[t["addr"]]) == 1 and t["enc"] and N.is_placeholder(t["enc"]):
            pre = prefix_of(t["file"])
            th = thing(t["task"], pre)
            if th:
                add(t["addr"], f"{pre}Create{th}" + ("" if th.endswith("Task") else "Task"),
                    f"creates the \"{t['task']}\" task with {t['call']} (name string {how(t)})")
    chosen, by_name = [], collections.Counter()
    for address, options in wanted.items():
        distinct = {o[0]: o for o in options}
        if len(distinct) == 1:
            chosen.append((address, *next(iter(distinct.values()))))
            by_name[chosen[-1][1]] += 1
    return [dict(addr=f"{a:08x}", new=n, source="inferred", reason="inferred: " + r, file=rel)
            for a, n, r, rel in sorted(chosen, key=lambda x: (x[3], x[0])) if by_name[n] == 1]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", default=str(REPO / "build" / "rename_tasks.json"))
    args = ap.parse_args(argv)
    if not IMAGE.is_file():
        print(f"rename_tasks: {IMAGE} is missing (python configure.py extracts it)", file=sys.stderr)
        return 2
    calls = collect(IMAGE.read_bytes())
    plan = plan_names(calls, rename.read_exclude())
    Path(args.out).parent.mkdir(exist_ok=True)
    Path(args.out).write_text(json.dumps(plan, indent=1), encoding="utf-8")
    print(f"{len(calls)} task creations, {sum(1 for c in calls if c['task'])} with a name string, {len(plan)} names planned -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
