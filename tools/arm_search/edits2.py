"""Colour-robust edit count for FUN_0043ca30.

`lever_lib.align` runs difflib on the full instruction text, so once many registers differ the aligner latches onto the wrong
copy of a repeated sequence (3,795 'edits' for a function that is structurally exact).  Here the alignment is made on the register-blind
skeleton (opcodes and operand shapes, immediates stripped); aligned pairs are then compared in full (registers and immediates; a
relocated operand of ours equals retail's when the rest matches), and unaligned instructions count as edits.  With equal structure the
result is the number of instruction words that differ, which is what the register search should minimise."""
import re, difflib, collections
import lever_lib as LL


def skel(s):
    s = re.sub(r'\$\w+', 'R', s)
    s = re.sub(r'\.[+-]\d+', '.X', s)
    s = re.sub(r'-?0x[0-9A-Fa-f]+(?=\()', '', s)
    s = re.sub(r'(?<![\w$])-?(0x[0-9A-Fa-f]+|\d+)\b', 'I', s)
    return s


def branch_norm(s):
    return re.sub(r'\.[+-]\d+', '.X', s)


def edits(retail, ours, relocated):
    """retail, ours: lists of decoded instruction text; relocated: set of ours indices owned by relocations.
    Returns (total, [(retail_index, cost)...]) where cost is 1 per differing aligned pair / unaligned instruction."""
    rs = [skel(x) for x in retail]
    os_ = [skel(x) for x in ours]
    sm = difflib.SequenceMatcher(None, rs, os_, autojunk=False)
    cost = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            for k in range(i2 - i1):
                a = retail[i1 + k]
                b = ours[j1 + k]
                if a == b:
                    continue
                if (j1 + k) in relocated and LL.strip_immediates(a) == LL.strip_immediates(b):
                    continue
                if branch_norm(a) == branch_norm(b) and a.split()[0] in ('b', 'beq', 'bne', 'beqz', 'bnez', 'bgez', 'bgtz', 'blez', 'bltz', 'bc1t', 'bc1f', 'jal', 'j'):
                    continue  # branch displacement differences follow from size differences elsewhere, not an edit of this instruction
                cost.append(i1 + k)
        else:
            n = max(i2 - i1, j2 - j1)
            for k in range(n):
                cost.append(i1 + min(k, max(i2 - i1 - 1, 0)))
    return len(cost), cost
