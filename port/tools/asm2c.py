"""Translate the game's GNU-style inline assembly (EE MIPS + VU0 macro mode) into C on ps2_vu0.h.

Each `asm [volatile] ("..." : outputs : inputs : clobbers)` statement becomes one
`do { ... } while (0)` line, so statements inside #define bodies stay valid.
Unknown instructions raise AsmError naming the instruction, so nothing is silently dropped.
"""
import re


class AsmError(Exception):
    pass


ASM_START = re.compile(r"\b(?:__asm__|__asm|asm)\b(\s*(?:volatile|__volatile__)\b)?\s*\(")
STRING = re.compile(r'"((?:[^"\\]|\\.)*)"')

GPR_NAMES = {
    "zero": 0, "at": 1, "v0": 2, "v1": 3, "a0": 4, "a1": 5, "a2": 6, "a3": 7,
    "t0": 8, "t1": 9, "t2": 10, "t3": 11, "t4": 12, "t5": 13, "t6": 14, "t7": 15,
    "s0": 16, "s1": 17, "s2": 18, "s3": 19, "s4": 20, "s5": 21, "s6": 22, "s7": 23,
    "t8": 24, "t9": 25, "k0": 26, "k1": 27, "gp": 28, "sp": 29, "fp": 30, "ra": 31,
}
FIELDS = "xyzw"


def find_close(text, start):
    """Index of the parenthesis closing the one before `start`, skipping strings and chars."""
    depth, i = 1, start
    while i < len(text):
        c = text[i]
        if c in "\"'":
            q = c
            i += 1
            while text[i] != q:
                i += 2 if text[i] == "\\" else 1
        elif c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                return i
        i += 1
    raise AsmError("unbalanced asm statement")


def split_top(text, sep):
    parts, depth, cur, i = [], 0, [], 0
    while i < len(text):
        c = text[i]
        if c in "\"'":
            q, j = c, i + 1
            while text[j] != q:
                j += 2 if text[j] == "\\" else 1
            cur.append(text[i:j + 1])
            i = j + 1
            continue
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        if c == sep and depth == 0:
            parts.append("".join(cur))
            cur = []
        else:
            cur.append(c)
        i += 1
    parts.append("".join(cur))
    return parts


def parse_operands(section):
    ops = []
    if not section.strip():
        return ops
    for item in split_top(section, ","):
        m = re.match(r'\s*(?:\[\w+\]\s*)?"([^"]*)"\s*\((.*)\)\s*$', item, re.S)
        if not m:
            raise AsmError(f"operand {item.strip()!r}")
        ops.append((m.group(1), m.group(2).strip()))
    return ops


class Block:
    def __init__(self, operands):
        self.ops = operands          # list of (constraint, expr, is_output)
        self.out = []

    def operand(self, n):
        if n >= len(self.ops):
            raise AsmError(f"%{n} out of range")
        return self.ops[n]

    def reg(self, tok):
        """C lvalue (P3Q) for a register token."""
        tok = tok.strip()
        m = re.fullmatch(r"%(\d+)", tok)
        if m:
            cons = self.operand(int(m.group(1)))[0]
            if cons.isdigit():
                return f"p3_o{cons}"
            if "m" in cons:
                raise AsmError(f"memory operand {tok} used as register")
            return f"p3_o{m.group(1)}"
        m = re.fullmatch(r"\$?vf(\d+)", tok)
        if m:
            return f"p3_vf[{m.group(1)}]"
        m = re.fullmatch(r"\$f(\d+)", tok)
        if m:
            return f"p3_fpr[{m.group(1)}]"
        m = re.fullmatch(r"\$(\d+)", tok)
        if m:
            return f"p3_gpr[{m.group(1)}]"
        m = re.fullmatch(r"\$(\w+)", tok)
        if m and m.group(1) in GPR_NAMES:
            return f"p3_gpr[{GPR_NAMES[m.group(1)]}]"
        if tok in ("$ACC", "ACC"):
            return "p3_acc"
        raise AsmError(f"register {tok!r}")

    def vreg(self, tok):
        """VU register with optional broadcast field: returns (lvalue, bc)."""
        tok = tok.strip()
        m = re.fullmatch(r"(\$?vf\d+)([xyzw])", tok)
        if m:
            return self.reg(m.group(1)), FIELDS.index(m.group(2))
        if tok in ("$Q", "Q"):
            return None, -1
        return self.reg(tok), -1

    def address(self, tok):
        """C expression (uintptr_t) for a memory operand."""
        tok = tok.strip()
        m = re.fullmatch(r"(-?(?:0x[0-9a-fA-F]+|\d+))?\((.+)\)", tok)
        if m:
            off = m.group(1) or "0"
            base = m.group(2).strip()
            n = re.fullmatch(r"%(\d+)", base)
            if n and "m" in self.operand(int(n.group(1)))[0]:
                return f"((uintptr_t)&({self.operand(int(n.group(1)))[1]}) + ({off}))"
            return f"((uintptr_t){self.reg(base)}.u[0] + ({off}))"
        m = re.fullmatch(r"%(\d+)", tok)
        if m:
            cons, expr = self.operand(int(m.group(1)))[:2]
            if "m" in cons:
                return f"((uintptr_t)&({expr}))"
            return f"((uintptr_t){self.reg(tok)}.u[0])"
        if re.fullmatch(r"[A-Za-z_]\w*", tok):
            return f"((uintptr_t)&({tok}))"
        raise AsmError(f"address {tok!r}")

    def emit(self, line):
        self.out.append(line)

    def insn(self, text):
        text = text.strip()
        if not text or text.startswith("#") or text.startswith(".set") or text in ("ei", "di"):
            return
        mnem, _, rest = text.partition(" ")
        args = [a.strip() for a in split_top(rest, ",")] if rest.strip() else []
        base, _, suffix = mnem.partition(".")
        if suffix == "ni" or suffix == "i":
            suffix = ""
        mask = sum(1 << FIELDS.index(c) for c in suffix if c in FIELDS) if suffix else 15
        e = self.emit

        bc_ops = re.fullmatch(r"v(add|sub|mul)(a?)([xyzwq]?)", base)
        mac = re.fullmatch(r"v(madd|msub|mul)(a?)([xyzw]?)", base)
        if base in ("nop", "vnop", "vwaitq", "sync", "sync.l", "sync.p"):
            return
        if base == "vmove" or base == "vmr32":
            d, s = self.reg(args[0]), self.reg(args[1])
            if base == "vmove":
                e(f"p3_vmove(&{d}, &{s}, {mask});")
            else:
                e(f"{{ P3Q p3_r = {s}; P3Q p3_v = {{{{ p3_r.f[1], p3_r.f[2], p3_r.f[3], p3_r.f[0] }}}}; p3_vmove(&{d}, &p3_v, {mask}); }}")
        elif mac and mac.group(1) != "mul":
            kind, acc, bcf = mac.groups()
            d = "p3_acc" if acc else self.reg(args[0])
            s = self.reg(args[1])
            t, bc = self.vreg(args[2])
            e(f"p3_vmac(&{d}, &{s}, &{t}, {mask}, {bc}, {1 if kind == 'madd' else 2});")
        elif bc_ops:
            op, acc, bcf = bc_ops.groups()
            opn = {"add": 0, "sub": 1, "mul": 2}[op]
            if acc:
                s = self.reg(args[1])
                t, bc = self.vreg(args[2])
                if op == "mul":
                    e(f"p3_vmac(&p3_acc, &{s}, &{t}, {mask}, {bc}, 0);")
                else:
                    e(f"p3_vbin(&p3_acc, &{s}, &{t}, {mask}, {bc}, {opn});")
            elif bcf == "q":
                e(f"p3_vmulq(&{self.reg(args[0])}, &{self.reg(args[1])}, {mask}, {opn});")
            else:
                t, bc = self.vreg(args[2])
                e(f"p3_vbin(&{self.reg(args[0])}, &{self.reg(args[1])}, &{t}, {mask}, {bc}, {opn});")
        elif base == "vopmula":
            e(f"p3_vopmula(&{self.reg(args[1])}, &{self.reg(args[2])});")
        elif base == "vopmsub":
            e(f"p3_vopmsub(&{self.reg(args[0])}, &{self.reg(args[1])}, &{self.reg(args[2])}, {mask});")
        elif re.fullmatch(r"vftoi(0|4|12|15)", base):
            e(f"p3_vftoi(&{self.reg(args[0])}, &{self.reg(args[1])}, {mask}, {base[5:]});")
        elif re.fullmatch(r"vitof(0|4|12|15)", base):
            e(f"p3_vitof(&{self.reg(args[0])}, &{self.reg(args[1])}, {mask}, {base[5:]});")
        elif base in ("vsqrt", "vrsqrt", "vdiv"):
            def field(tok):
                r, bc = self.vreg(tok)
                return f"{r}.f[{bc if bc >= 0 else 0}]"
            if base == "vsqrt":
                e(f"p3_vsqrt({field(args[1])});")
            else:
                e(f"p3_{base}({field(args[1])}, {field(args[2])});")
        elif base in ("qmtc2", "qmfc2"):
            g, v = self.reg(args[0]), self.reg(args[1])
            e(f"if (&{v} != &p3_vf[0]) {v} = {g};" if base == "qmtc2" else f"if (&{g} != &p3_gpr[0]) {g} = {v};")
        elif base == "cfc2":
            g = self.reg(args[0])
            vi = re.fullmatch(r"\$vi(\d+)", args[1].strip())
            if not vi or vi.group(1) != "22":
                raise AsmError(text)
            e(f"__builtin_memset(&{g}, 0, 16); __builtin_memcpy(&{g}, &p3_q, 4);")
        elif base in ("lqc2", "sqc2"):
            v, a = self.reg(args[0]), self.address(args[1])
            e(f"p3_load(&{v}, {a}, 16, 0); p3_vf[0].f[0] = 0; p3_vf[0].f[1] = 0; p3_vf[0].f[2] = 0; p3_vf[0].f[3] = 1;"
              if base == "lqc2" else f"p3_store(&{v}, {a}, 16);")
        elif base in ("lw", "lwu", "lq", "ld", "lh", "lhu", "lb", "lbu"):
            size = {"lw": 4, "lwu": 4, "lq": 16, "ld": 8, "lh": 2, "lhu": 2, "lb": 1, "lbu": 1}[base]
            sign = 1 if base in ("lw", "lh", "lb") else 0
            e(f"p3_load(&{self.reg(args[0])}, {self.address(args[1])}, {size}, {sign});")
        elif base in ("sw", "sq", "sd", "sh", "sb", "swc1"):
            size = {"sw": 4, "sq": 16, "sd": 8, "sh": 2, "sb": 1, "swc1": 4}[base]
            e(f"p3_store(&{self.reg(args[0])}, {self.address(args[1])}, {size});")
        elif base == "lwc1":
            e(f"p3_load(&{self.reg(args[0])}, {self.address(args[1])}, 4, 0);")
        elif base in ("mtc1", "mfc1"):
            g, f = self.reg(args[0]), self.reg(args[1])
            if base == "mtc1":
                e(f"{f}.u[0] = {g}.u[0];")
            else:
                e(f"if (&{g} != &p3_gpr[0]) {{ {g}.u[0] = {f}.u[0]; {g}.u[1] = {f}.s[0] < 0 ? 0xFFFFFFFFu : 0; }}")
        elif base == "prot3w":
            d, t = self.reg(args[0]), self.reg(args[1])
            e(f"{{ P3Q p3_r = {t}; p3_r.u[0] = {t}.u[1]; p3_r.u[1] = {t}.u[2]; p3_r.u[2] = {t}.u[0]; if (&{d} != &p3_gpr[0]) {d} = p3_r; }}")
        elif base == "lui":
            imm = int(args[1], 0) & 0xFFFF
            e(f"p3_set64(&{self.reg(args[0])}, (uint64_t)(int64_t)(int32_t)(0x{imm:04x}u << 16));")
        elif base in ("li",):
            e(f"p3_set64(&{self.reg(args[0])}, (uint64_t)(int64_t)(int32_t)({args[1]}));")
        elif base in ("move", "or") and (base == "move" or args[2].strip() in ("$0", "$zero")):
            d, s = self.reg(args[0]), self.reg(args[1])
            e(f"if (&{d} != &p3_gpr[0]) {d}.d[0] = {s}.d[0];")
        elif base == "pexew":
            d, t = self.reg(args[0]), self.reg(args[1])
            e(f"{{ P3Q p3_r; p3_r.d[0] = (uint64_t)(int64_t){t}.s[0]; p3_r.d[1] = (uint64_t)(int64_t){t}.s[2]; if (&{d} != &p3_gpr[0]) {d} = p3_r; }}")
        elif base in ("ppach", "ppacb", "pextlh", "pextlb", "pextuw", "pcpyld", "pcpyud"):
            e(f"p3_{base}(&{self.reg(args[0])}, &{self.reg(args[1])}, &{self.reg(args[2])});")
        elif base in ("sqrt", "abs", "neg", "mov") and suffix == "s":
            d, s = self.reg(args[0]), self.reg(args[1])
            expr = {"sqrt": f"__builtin_sqrtf({s}.f[0])", "abs": f"__builtin_fabsf({s}.f[0])", "neg": f"-{s}.f[0]", "mov": f"{s}.f[0]"}[base]
            e(f"{d}.f[0] = {expr};")
        elif base in ("add", "sub", "mul", "div", "max", "min") and suffix == "s":
            d, s, t = self.reg(args[0]), self.reg(args[1]), self.reg(args[2])
            ops = {"add": "+", "sub": "-", "mul": "*", "div": "/"}
            if base in ops:
                e(f"{d}.f[0] = {s}.f[0] {ops[base]} {t}.f[0];")
            else:
                e(f"{d}.f[0] = f{base}f({s}.f[0], {t}.f[0]);")
        elif base in ("rsqrt",) and suffix == "s":
            d, s, t = self.reg(args[0]), self.reg(args[1]), self.reg(args[2])
            e(f"{d}.f[0] = {s}.f[0] / __builtin_sqrtf({t}.f[0]);")
        else:
            raise AsmError(f"instruction {text!r}")


def translate_statement(body):
    sections = split_top(body, ":")
    code = "".join(s.replace("\\n", "\n").replace("\\t", "\t").replace('\\"', '"')
                   for s in STRING.findall(sections[0]))
    outputs = parse_operands(sections[1]) if len(sections) > 1 else []
    inputs = parse_operands(sections[2]) if len(sections) > 2 else []
    ops = [(c, x, True) for c, x in outputs] + [(c, x, False) for c, x in inputs]
    # Matching constraints ("0") reuse the output operand's register.
    block = Block(ops)
    lines = []
    decl = []
    for n, (cons, expr, is_out) in enumerate(ops):
        if "m" in cons:
            continue
        if cons.isdigit():
            lines.append(f"P3_BIND_IN(p3_o{cons}, {expr});")
            continue
        decl.append(f"P3Q p3_o{n};")
        if not is_out or "+" in cons:
            lines.append(f"P3_BIND_IN(p3_o{n}, {expr});")
        else:
            lines.append(f"__builtin_memset(&p3_o{n}, 0, 16);")
    for raw in re.split(r"[\n;]", code):
        raw = raw.split("#")[0] if raw.strip().startswith("#") else raw
        block.insn(raw.replace("\t", " ").strip())
    tail = []
    for n, (cons, expr, is_out) in enumerate(ops):
        if is_out and "m" not in cons:
            tail.append(f"P3_BIND_OUT(p3_o{n}, {expr});")
    text = " ".join(decl + lines + block.out + tail)
    return "do { " + text + " } while (0)"


def translate(text, path=""):
    """Rewrite every asm statement in `text`. Returns (text, count, errors)."""
    out, pos, count, errors = [], 0, 0, []
    for m in ASM_START.finditer(text):
        if m.start() < pos:
            continue
        close = find_close(text, m.end())
        body = re.sub(r"\\\r?\n", " ", text[m.end():close])
        if not STRING.match(body.strip()):
            continue
        try:
            c_code = translate_statement(body)
        except (AsmError, IndexError, ValueError) as exc:
            line = text.count("\n", 0, m.start()) + 1
            errors.append(f"{path}:{line}: {exc}")
            continue
        out.append(text[pos:m.start()])
        out.append(c_code)
        pos = close + 1
        count += 1
    out.append(text[pos:])
    return "".join(out), count, errors
