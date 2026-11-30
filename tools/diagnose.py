#!/usr/bin/env python3
"""Classify a retail function diff and emit conservative starter probe_subs edits.

Usage: python tools/diagnose.py FILE FUNC [--spec build/starter.json]
FUNC is the C symbol or hexadecimal retail address. No source is changed.
"""
from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
import json
import re
import sys

import fndiff
import lever_lib as L
import missing_prototypes as MP
from probe_subs import locate
import regsave_scan as RS

LOADS = set("lb lbu lh lhu lw lwu ld lq lwc1 ldc1 lqc2".split())
STORES = set("sb sh sw sd sq swc1 sdc1 sqc2".split())
BRANCHES = set("b beq bne beqz bnez bgez bltz bgtz blez beql bnel bc1t bc1f".split())
EXTENSIONS = set("dsll32 dsra32 dsrl32 seb seh andi".split())
REG = re.compile(r"\$[\w]+")
SAVED = re.compile(r"\$(?:s[0-7]|f(?:2\d|3[01]))\b")
ARG = re.compile(r"\$(?:a[0-3]|t[0-3]|f1[2-5])\b")
NUMBER = r"-?(?:0x[0-9a-fA-F]+|[0-9]+)"
NAME = r"[A-Za-z_]\w*"
FIELD = rf"(?:->|\.){NAME}"
PATH = rf"{NAME}(?:{FIELD}|\[(?:{NAME}|{NUMBER})\])*"
TYPE = r"(?:const +)?(?:(?:signed|unsigned|struct|enum) +)?[A-Za-z_]\w*(?: +(?:long|int))? *(?:\* *)?"
MEMBER_DECL = re.compile(rf"(?m)^\s*(?:(?:extern|static)\s+)?(?P<type>{TYPE})(?P<name>\b{NAME})\s*(?P<array>\[[^\]\n]*\])?\s*;")
PARAMETER = re.compile(rf"\s*(?P<type>{TYPE})(?P<name>\b{NAME})\s*$")
LOCAL = re.compile(rf"^(?P<indent>[ \t]+)(?P<type>{TYPE})(?P<name>\b{NAME})\s*(?:=\s*(?P<value>{PATH}|{NUMBER}|NULL))?\s*;[ \t]*$")
WRITE = re.compile(rf"^(?P<indent>[ \t]+)(?P<lhs>{PATH})\s*=\s*(?P<rhs>{PATH});[ \t]*$")
UNARY_IF = re.compile(rf"\bif\s*\(\s*(?P<test>{PATH}\s*(?:==|!=)\s*(?:NULL|0))\s*\)")
KEYWORDS = MP.KEYWORDS | {"__asm__", "__attribute__", "assert", "defined"}


@dataclass(frozen=True)
class Hint:
    kind: str
    note: str
    object: tuple[str, ...] = ()
    retail: tuple[str, ...] = ()


LINKS = {
    "window": "A.1/A.2: check boundaries first, then look for a missing or extra block or call.",
    "unit": "K: check compiler/flags and contiguous siblings before changing source.",
    "frame": "C.1/F.1: compare the truly live values, stack aggregates and address-taking; do not add scratch padding.",
    "load_order": "D.10/H.8: move actual initialisers, snapshot fields once, or stage translation before storing.",
    "address_order": "E.5/E.7: try an element pointer at its first access (or direct subscript for the reverse).",
    "saved_registers": "F.2: try declaration order, then genuine block scope or different lifetime.",
    "extension": "B.1-B.6: confirm the field, local and callee widths; try a genuine conversion, not a mask or fake prototype.",
    "boolean_value": "D.9: inspect the consumers and keep the original comparison; do not manufacture a one-use boolean normalization.",
    "constant": "B.2/H.1: confirm the value in retail data, then check the consumer's type or pooled-vs-inline form.",
    "branch_order": "D.1-D.7: try an early return, keep explicit result arms, or reorder switch cases (not statements with side effects).",
    "null_test": "A.2/I.1: verify the two values really are the same and look for an existing guarded helper; no invented duplicate check.",
    "call_setup": "C.2-C.7/E.8: follow the call into its definition and all callers; fix the one real prototype before staging arguments.",
    "asm_operands": "Q: if the body already has necessary COP2/MMI asm, try probe_subs --asm-operands; never fix registers by name.",
}


def opcode(insn):
    return insn.partition(" ")[0]


def fields(insn):
    return [arg.strip() for arg in insn.partition(" ")[2].split(",")]


def address_flip(a, b):
    if opcode(a) not in {"addu", "daddu"} or opcode(a) != opcode(b):
        return False
    aa, bb = fields(a), fields(b)
    return len(aa) == len(bb) == 3 and aa != bb and aa == bb[:1] + bb[:0:-1]


def register_swap(a, b):
    """True for a consistent two-register renaming in an aligned hunk."""
    if len(a) != len(b):
        return False
    mapping = {}
    for old, new in zip(a, b):
        if REG.sub("$R", old) != REG.sub("$R", new):
            return False
        for x, y in zip(REG.findall(old), REG.findall(new)):
            if mapping.setdefault(x, y) != y:
                return False
    changes = {x: y for x, y in mapping.items() if x != y}
    return (len(changes) == 2 and set(changes) == set(changes.values())
            and all(SAVED.fullmatch(r) for r in changes))


def load_fingerprint(insn):
    # The destination register may rotate when the loads are swapped.
    op, args = opcode(insn), fields(insn)
    return (op, args[-1]) if op in LOADS and len(args) >= 2 else None


def near_call(rows, start, end):
    return any(opcode(insn) in {"jal", "jalr"} for insn in rows[max(0, start - 5):end + 6])


def classify(retail, obj, relocated=()):
    """Return evidence-backed hypotheses, not a verdict about the original C."""
    found = {}

    def add(kind, note, o=(), r=()):
        if kind not in found:
            found[kind] = Hint(kind, note, tuple(o), tuple(r))

    rops, oops = [list(map(opcode, seq)) for seq in (retail, obj)]
    if abs(len(retail) - len(obj)) > max(2, len(retail) * 0.03):
        add("window", f"instruction counts diverge: object {len(obj)}, retail {len(retail)}")
    saves_o, saves_r = RS.prologue(obj), RS.prologue(retail)
    frame_notes = RS.compare_row(saves_o, saves_r)
    if frame_notes:
        add("frame", "; ".join(frame_notes))
    unit_clues = {"movz", "movn", "beql", "bnel", "bc1tl", "bc1fl"}
    if (set(rops) & unit_clues) - set(oops) or saves_r["ops"] != saves_o["ops"]:
        add("unit", "retail-only conditional op or different prologue save width")

    # These can be aligned into different hunks by a single moved instruction.
    for i in range(len(retail) - 1):
        pair = [load_fingerprint(ins) for ins in retail[i:i + 2]]
        if all(pair) and pair[0] != pair[1]:
            for j in range(max(0, i - 3), min(len(obj) - 1, i + 4)):
                if j in relocated or j + 1 in relocated:
                    continue
                if [load_fingerprint(ins) for ins in obj[j:j + 2]] == pair[::-1]:
                    add("load_order", "two loads have exchanged relative order", obj[j:j + 2], retail[i:i + 2])
                    break

    # Scheduled index/address arithmetic can exchange places with one load.
    for i, (pair_r, pair_o) in enumerate(zip(zip(rops, rops[1:]), zip(oops, oops[1:]))):
        if (pair_r == pair_o[::-1] and pair_r[0] != pair_r[1] and
                any(op in LOADS for op in pair_r) and any(op in {"sll", "addu", "addiu"} for op in pair_r)):
            add("load_order", "a load and its nearby address arithmetic exchange places", obj[i:i + 2], retail[i:i + 2])
            break

    script, _, _ = L.align(retail, obj, relocated)
    if register_swap(obj, retail):
        sample = next((n for n, (a, b) in enumerate(zip(obj, retail)) if a != b), 0)
        add("saved_registers", "the whole stream is unchanged under one saved-register swap",
            obj[sample:sample + 2], retail[sample:sample + 2])
        return list(found.values())
    for tag, i, ni, j, nj in script:
        if tag == "reloc":
            continue
        o, r = obj[j:nj], retail[i:ni]
        diffops = {opcode(insn) for insn in o + r}
        if any(address_flip(a, b) for a in o for b in r):
            add("address_order", "the two inputs of an addu/daddu are reversed", o, r)
        if register_swap(o, r):
            add("saved_registers", "a consistent saved-register pair is exchanged", o, r)
        if diffops & LOADS and (diffops & (LOADS | STORES | {"sll", "addu", "addiu", "lui"})):
            def mems(insns):
                return [load_fingerprint(ins) for ins in insns if opcode(ins) in LOADS]
            mem_o, mem_r = mems(o), mems(r)
            shape = lambda seq: [opcode(ins) for ins in seq]
            if mem_o and mem_r and shape(o) != shape(r):
                if diffops & STORES or any(item in mem_r for item in mem_o):
                    add("load_order", "loads, addressing or stores are scheduled differently", o, r)
        ext = lambda seq: Counter(ins for ins in seq if opcode(ins) in EXTENSIONS)
        if ext(o) != ext(r) or any({a, b} <= diffops for a, b in [("lb", "lbu"), ("lh", "lhu"), ("lw", "lwu")]):
            add("extension", "sign/zero extension or memory-load width differs", o, r)
        if ((diffops & {"addiu", "daddiu", "mtc1", "lwc1"}) and
                any(re.search(r"\$zero, " + NUMBER, ins) or opcode(ins) == "mtc1" for ins in o + r)):
            add("constant", "constant materialisation differs", o, r)
        if diffops & BRANCHES:
            branch = lambda seq: [(opcode(s), fields(s)[-1]) for s in seq if opcode(s) in BRANCHES]
            if len(branch(o)) != len(branch(r)) or branch(o) != branch(r):
                add("branch_order", "branch presence, polarity or target differs", o, r)
        # Branch-on-zero is an instruction shape, not proof that its value is a pointer.
        nulls = lambda seq: sum(opcode(s) in {"bnez", "beqz"} for s in seq)
        if nulls(o) != nulls(r) and near_call(retail, i, ni):
            add("null_test", "different zero-branch count near a call; determine whether the value is a pointer", o, r)
        cop2 = any("$vf" in ins or opcode(ins) in {"pextuw", "pextlw"} for ins in o + r)
        if cop2:
            add("asm_operands", "COP2/MMI instruction operands differ", o, r)
        if not cop2 and any(ARG.search(ins) for ins in o + r) and (near_call(retail, i, ni) or near_call(obj, j, nj)):
            add("call_setup", "argument-register setup differs near a call", o, r)

    boolean = lambda seq: [ins for ins in seq if opcode(ins) == "sltu" and fields(ins)[1:2] == ["$zero"]]
    if len(boolean(obj)) != len(boolean(retail)):
        add("boolean_value", "different count of nonzero tests materialised as values", boolean(obj), boolean(retail))
    if Counter(opcode(s) for s in retail if opcode(s) in {"jal", "jalr"}) != Counter(
            opcode(s) for s in obj if opcode(s) in {"jal", "jalr"}):
        add("call_setup", "direct/indirect call count differs (check wrappers and missing calls)")
    return [found[kind] for kind in LINKS if kind in found]


class Source:
    """Small, conservative recognisers for probe anchors, not a C parser."""

    def __init__(self, region, declarations):
        self.region = region
        self.lines = region.split("\n")
        self.clean = MP.strip_comments(region).split("\n")
        self.brace = next((i for i, line in enumerate(self.clean) if "{" in line), len(self.lines))
        self.declarations = declarations
        self.aggregate_lines = set()
        depth = 0
        in_definition = False
        for i, line in enumerate(self.clean):
            aggregate = re.match(r"\s*(?:typedef\s+)?(?:struct|union|enum)\b[^;=()]*$", line)
            if not in_definition and aggregate and ("{" in line or
                    (i + 1 < len(self.clean) and self.clean[i + 1].lstrip().startswith("{"))):
                in_definition = True
            if in_definition:
                self.aggregate_lines.add(i)
                depth += line.count("{") - line.count("}")
                if "}" in line and depth <= 0:
                    in_definition = False
        self.locals = {m["name"]: m["type"].strip() for i, line in enumerate(self.clean)
                       if i > self.brace and i not in self.aggregate_lines and
                       (m := LOCAL.fullmatch(line)) and m["type"].strip() not in {"return", "goto"}}
        self.params = {}
        sig = " ".join(self.clean[:self.brace + 1]).split("{", 1)[0]
        if "(" in sig and ")" in sig:
            params = sig.split("(", 1)[1].rsplit(")", 1)[0]
            for param in params.split(","):
                if m := PARAMETER.fullmatch(param):
                    self.params[m["name"]] = m["type"].strip()
        self.types = {}
        for text in declarations:
            for m in MEMBER_DECL.finditer(text):
                typ = m["type"].strip()
                if typ not in {"return", "goto", "case", "break", "continue"}:
                    self.types.setdefault(m["name"], set()).add((typ, bool(m["array"])))

    def member_type(self, expression):
        root = re.fullmatch(rf"({NAME})(?:->|\.)({NAME})(\[[^\]]+\])?", expression)
        if not root:
            return None
        root_type = self.locals.get(root[1], self.params.get(root[1]))
        if not root_type:
            options = {typ for typ, array in self.types.get(root[1], ()) if not array}
            if len(options) != 1:
                return None
            root_type = options.pop()
        record = root_type.replace("*", " ").split()[-1]
        matches = set()
        header = re.compile(rf"\b(?:struct|union)\s+{record}\s*\{{")
        for text in self.declarations:
            for start in header.finditer(text):
                level = 1
                for end in range(start.end(), len(text)):
                    level += (text[end] == "{") - (text[end] == "}")
                    if level == 0:
                        for m in MEMBER_DECL.finditer(text, start.end(), end):
                            if m["name"] == root[2] and bool(m["array"]) == bool(root[3]):
                                matches.add(m["type"].strip())
                        break
        return matches.pop() if len(matches) == 1 else None

    def type_of(self, expression):
        if typed_member := self.member_type(expression):
            return typed_member
        tail = re.search(rf"(?P<field>{NAME})(?P<array>\[[^\]]+\])?$", expression)
        if not tail:
            return None
        name = tail["field"]
        if name == expression and name in self.locals:
            return self.locals[name]
        types = {typ for typ, array in self.types.get(name, ()) if array == bool(tail["array"])}
        return types.pop() if len(types) == 1 else None

    def unused(self, suggestion):
        name = suggestion
        serial = 2
        while re.search(rf"\b{re.escape(name)}\b", self.region):
            name = f"{suggestion}{serial}"
            serial += 1
        return name

    def add(self, group, variant, old, new):
        # probe_subs replaces all occurrences. Never ask it to rewrite another site by accident.
        if old == new or self.region.count(old) != 1:
            return
        variants = self.groups.setdefault(group, {})
        if len(variants) < 12:
            variants[variant] = [old, new]

    def candidates(self, kinds):
        self.groups = {}
        if kinds & {"saved_registers", "frame", "load_order", "call_setup"}:
            self.declarations_and_initialisers(kinds)
        if "load_order" in kinds:
            self.stage_fields()
        if kinds & {"address_order", "load_order"}:
            self.element_pointer()
        if kinds & {"branch_order", "null_test"}:
            self.early_return()
        if "branch_order" in kinds:
            self.switch_order()
        if "constant" in kinds:
            self.literal_spelling()
        if "extension" in kinds:
            self.width_from_source()
        if kinds & {"call_setup", "extension"}:
            self.stage_call_arguments()
        return self.groups

    def declarations_and_initialisers(self, kinds):
        # Only reorder two adjacent plain declarations or independent load initialisers.
        for i in range(self.brace + 1, len(self.lines) - 1):
            if self.aggregate_lines & {i, i + 1}:
                continue
            a, b = [LOCAL.fullmatch(line) for line in self.clean[i:i + 2]]
            if not (a and b and a["type"].strip() != "return" and b["type"].strip() != "return"):
                continue
            name_a, name_b = a["name"], b["name"]
            if a["indent"] != b["indent"]:
                continue
            if a["value"] is None and b["value"] is None:
                group = "declaration_order"
            elif ("load_order" in kinds and a["value"] and b["value"] and
                  name_a not in re.findall(NAME, b["value"]) and name_b not in re.findall(NAME, a["value"])):
                group = "load_initialiser_order"
            else:
                continue
            line_a, line_b = self.lines[i:i + 2]
            self.add(group, f"{name_b}_before_{name_a}", f"{line_a}\n{line_b}", f"{line_b}\n{line_a}")
        for i in range(self.brace + 1, len(self.lines) - 1):
            if self.aggregate_lines & {i, i + 1}:
                continue
            dec, assign = self.clean[i:i + 2]
            m = LOCAL.fullmatch(dec)
            if not m or m["value"] is not None or m["type"].strip() in {"return", "goto"}:
                continue
            next_stmt = re.fullmatch(rf"[ \t]*{m['name']}\s*=\s*([^;]+);[ \t]*", assign)
            if next_stmt and assign == self.lines[i + 1]:
                init = f"{dec.rstrip().removesuffix(';')} = {next_stmt[1]};"
                self.add("local_initialisation", m["name"], "\n".join(self.lines[i:i + 2]), init)

    def stage_fields(self):
        # Reorder only adjacent simple field-to-field stores. Review aliasing before using.
        i = self.brace + 1
        while i < len(self.lines) - 1:
            m = WRITE.fullmatch(self.clean[i])
            if not m or not ("->" in m["rhs"] or "." in m["rhs"]):
                i += 1
                continue
            batch = []
            for j in range(i, min(i + 4, len(self.lines))):
                n = WRITE.fullmatch(self.clean[j])
                if not n or n["indent"] != m["indent"] or self.clean[j] != self.lines[j]:
                    break
                # Require two different named roots and an unambiguous source type from C.
                out_root, in_root = [re.match(NAME, n[k])[0] for k in ("lhs", "rhs")]
                typ = self.type_of(n["rhs"])
                if out_root == in_root or not typ or not ("->" in n["rhs"] or "." in n["rhs"]):
                    break
                batch.append((n, typ, out_root, in_root))
            if len(batch) >= 2 and len({x[2:] for x in batch}) == 1:
                pad = m["indent"]
                chunks = [pad + "{"]
                stores = []
                used = set()
                for n, typ, _, _ in batch:
                    base = re.findall(NAME, n["lhs"])[-1] + "Value"
                    label = self.unused(base)
                    while label in used:
                        label = self.unused(label + "Next")
                    used.add(label)
                    chunks.append(f"{pad}    {typ} {label} = {n['rhs']};")
                    stores.append(f"{pad}    {n['lhs']} = {label};")
                chunks.extend(["", *stores, pad + "}"])
                self.add("stage_loads_review_aliasing", f"{batch[0][2]}_{i}",
                         "\n".join(self.lines[i:i + len(batch)]), "\n".join(chunks))
                i += len(batch)
            else:
                i += 1

    def element_pointer(self):
        for i, line in enumerate(self.lines[self.brace + 1:], self.brace + 1):
            m = re.fullmatch(rf"([ \t]+)(return |{NAME}\s*=\s*)({PATH}\[(?:{NAME}|{NUMBER})\]);", line)
            if not m:
                continue
            pad, before, value = m.groups()
            typ = self.type_of(value)
            if typ and "*" not in typ:
                name = self.unused(re.findall(NAME, value.split("[")[-2])[-1] + "Slot")
                read_type = typ if typ.startswith("const ") else "const " + typ
                self.add("element_address", f"{name}_{i}", line,
                         f"{pad}{{\n{pad}    {read_type}* {name} = &{value};\n{pad}    {before}*{name};\n{pad}}}")

    def early_return(self):
        # Invert an if that already returns on both paths; do not duplicate a guard.
        for i, line in enumerate(self.lines[:-4]):
            m = UNARY_IF.search(line)
            if not m or line[:m.start()].strip() or not line.rstrip().endswith("{") or not re.fullmatch(r"\s*return\b[^;]*;", self.lines[i + 1]):
                continue
            if not re.fullmatch(r"\s*\}\s*else\s*\{", self.lines[i + 2]):
                continue
            if not re.fullmatch(r"\s*return\b[^;]*;", self.lines[i + 3]) or self.lines[i + 4].strip() != "}":
                continue
            test = m["test"].replace("==", "!=") if "==" in m["test"] else m["test"].replace("!=", "==")
            new = line[:m.start("test")] + test + line[m.end("test"):]
            self.add("branch_layout", f"inverse_guard_{i}", "\n".join(self.lines[i:i + 5]),
                     "\n".join([new, self.lines[i + 3], self.lines[i + 4],
                                re.match(r"\s*", line)[0] + self.lines[i + 1].lstrip()]))

    def switch_order(self):
        # Adjacent numeric cases alone, with both bodies visibly terminated.
        pattern = re.compile(rf"(?m)^([ \t]*)case {NUMBER}:\n(?:[ \t]+[^\n{{}}#]+\n)*?[ \t]+(?:break;|return[^;]*;)\n")
        sections = list(pattern.finditer(self.region))
        for a, b in zip(sections, sections[1:]):
            previous = self.region[:a.start()].rstrip().split("\n")[-1].strip()
            separated = (previous.startswith("switch") and previous.endswith("{")) or previous in {"{", "break;"} or previous.startswith("return ")
            if (separated and a.end() == b.start() and a[1] == b[1] and
                    not any(re.search(r"\b(case|default)\b", x[0].split("\n", 1)[1]) for x in (a, b))):
                self.add("switch_case_order", f"swap_cases_{a.start()}", a[0] + b[0], b[0] + a[0])

    def width_from_source(self):
        widths = {"u8", "s8", "u16", "s16", "u32", "s32", "int"}
        for i, line in enumerate(self.lines):
            m = LOCAL.fullmatch(line)
            if (not m or not m["value"] or i in self.aggregate_lines or
                    not re.search(FIELD, m["value"]) or m["type"].strip() not in widths):
                continue
            name = m["name"]
            typ = self.type_of(m["value"])
            if (typ not in widths or re.search(rf"&\s*{name}\b", self.region) or
                    len(re.findall(rf"\b{name}\s*=(?!=)", self.region)) != 1 or
                    re.search(rf"(?:\+\+|--)\s*{name}\b|\b{name}\s*(?:\+\+|--|[+*/%&|^-]=)", self.region)):
                continue
            self.add("field_snapshot_width_review_promotions", name, line,
                     m["indent"] + typ + " " + line[m.start("name"):])

    def literal_spelling(self):
        for i, line in enumerate(self.lines):
            # Use a float literal for a float destination without changing its value.
            init = re.fullmatch(rf"([ \t]*(?:f32|float)\s+{NAME}\s*=\s*)(-?\d{{1,5}});", line)
            if init and i not in self.aggregate_lines:
                self.add("float_literal", f"initialiser_{i}", line, f"{init[1]}{init[2]}.0f;")
            # An integral zero compared to an evident pointer is a true NULL test.
            m = re.fullmatch(rf"([ \t]*if\s*\(\s*)({PATH})(\s*(?:==|!=)\s*)0(\s*\).*?)", line)
            if m and (typ := self.type_of(m[2])) and typ.endswith("*"):
                self.add("pointer_constant_spelling", f"{m[2]}_{i}", line, "".join(m.groups()[:3]) + "NULL" + m[4])


    def stage_call_arguments(self):
        for i, line in enumerate(self.lines[self.brace + 1:], self.brace + 1):
            # A standalone call, with only simple arguments. Never hoist a nested
            # call, a compound literal, an assignment or a short-circuit operand.
            m = re.fullmatch(rf"([ \t]+)({NAME})\(([^();]*)\);", line)
            if not m or m[2] in KEYWORDS or self.clean[i] != line:
                continue
            pad, callee, argtext = m.groups()
            args = argtext.split(",")
            if len(args) < 2 or any(not re.fullmatch(rf"&?{PATH}|{NUMBER}", arg.strip()) for arg in args):
                continue
            for pos, arg in enumerate(args):
                expr = arg.strip()
                if not re.search(FIELD, expr) or expr.startswith("&"):
                    continue
                typ = self.type_of(expr)
                if not typ:
                    continue
                name = self.unused(re.findall(NAME, expr)[-1] + "Arg")
                call_args = args[:]
                call_args[pos] = " " * (len(arg) - len(arg.lstrip())) + name
                self.add("stage_call_argument", f"{callee}_{pos + 1}_{i}", line,
                         f"{pad}{{\n{pad}    {typ} {name} = {expr};\n"
                         f"{pad}    {callee}({','.join(call_args)});\n{pad}}}")

    def calls(self):
        return list(dict.fromkeys(m[1] for m in MP.CALL.finditer("\n".join(self.clean[self.brace + 1:]))
                                  if m[1] not in KEYWORDS))


def decode_diff(diff):
    """Use the fndiff byte mask plus the R5900 decoder used by fnalign."""
    retail = L.trim_zero_tail(diff.retail, len(diff.body))
    body = bytearray(diff.body)
    mask = diff.mask
    # Keep real differences for same-offset rows and resolve exactly those
    # fields fndiff treats as linker-owned. Alignment handles shifted rows.
    for offset in range(0, min(len(body), len(retail)), 4):
        a, b = body[offset:offset + 4], retail[offset:offset + 4]
        if all(x == y or mask[offset + i] for i, (x, y) in enumerate(zip(a, b))):
            body[offset:offset + 4] = b
    return (L.decode(retail, diff.addr), L.decode(body, diff.addr),
            {r['offset'] // 4 for r in diff.relocs})


def report(site, src, diff, hints):
    print(f"{site.name} @ {site.addr:#010x}: object {len(diff.body)}B, retail window {len(diff.retail)}B", file=sys.stderr)
    for hint in hints:
        print(f"{hint.kind}: {hint.note}", file=sys.stderr)
        for label, rows in (("object", hint.object), ("retail", hint.retail)):
            if rows:
                print(f"  {label}: " + " | ".join(rows[:4]) + (" | ..." if len(rows) > 4 else ""), file=sys.stderr)
        print(f"  {LINKS[hint.kind]}", file=sys.stderr)
    if src.locals:
        print("Locals: " + ", ".join(f"{typ} {name}" for name, typ in src.locals.items()), file=sys.stderr)
    if (calls := src.calls()):
        index = MP.declaration_index(src.declarations)
        print("Calls: " + ", ".join(f"{name} [{index.get(name, 'not found')}]" for name in calls), file=sys.stderr)
        if any(h.kind == "call_setup" for h in hints):
            targets = list(dict.fromkeys(r["symbol"] for r in diff.relocs if r["r_type"] == 4))
            if targets:
                print("Direct-call relocation symbols: " + ", ".join(targets), file=sys.stderr)
    if not hints:
        print("No recognised instruction symptom; check fndiff and verify (including relocation and owned data).", file=sys.stderr)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("file", type=Path)
    parser.add_argument("function", help="C symbol or hexadecimal retail address")
    parser.add_argument("--spec", type=Path, help="write starter probe_subs JSON here instead of stdout")
    args = parser.parse_args(argv)
    if args.spec and (args.spec.suffix != ".json" or args.spec.resolve() == args.file.resolve()):
        parser.error("--spec needs a JSON output path different from the source")
    site = locate(args.file, args.function)
    diff = fndiff.load_function_diff(args.file, site.name, site.addr)
    retail, obj, relocated = decode_diff(diff)
    hints = classify(retail, obj, relocated)
    source = Source(site.region, MP.included_texts(args.file.resolve()))
    report(site, source, diff, hints)
    starter = source.candidates({hint.kind for hint in hints})
    if not starter:
        print("No safe concrete starter edit found. Read the diagnosis before writing a targeted spec.", file=sys.stderr)
    else:
        print("Review these suggestions for semantics and aliasing before probing; no suggestion proves a match.", file=sys.stderr)
    data = json.dumps(starter, indent=2) + "\n"
    if args.spec:
        args.spec.parent.mkdir(parents=True, exist_ok=True)
        args.spec.write_text(data, encoding="utf-8", newline="\n")
    else:
        print(data, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())