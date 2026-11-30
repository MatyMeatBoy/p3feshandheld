"""tests/test_textmask.py: the comment/literal masker keeps offsets and hides contents."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'tools'))

from textmask import blank  # noqa: E402

LITERAL_CALL = 'call(a, "\')\'", b);'


def test_same_length_and_newlines():
    src = 'int a; // comment\nchar *s = "x)y(";\n/* block\n */ int b;'
    out = blank(src)
    assert len(out) == len(src)
    assert out.count('\n') == src.count('\n')


def test_comment_and_literal_contents_gone():
    out = blank('f(1); // g(2)\nx = "h(3)";\ny = \'(\';')
    assert 'g(' not in out
    assert 'h(' not in out
    assert 'f(1);' in out


def test_paren_in_literal_does_not_confuse_a_scan():
    # a ')' inside the literal would close the call early if it were not masked
    out = blank('g(")");')
    assert out == 'g(" ");'
    depth, closed = 0, None
    for idx, ch in enumerate(out[out.index('('):], start=out.index('(')):
        if ch == '(':
            depth += 1
        elif ch == ')':
            depth -= 1
            if depth == 0:
                closed = idx
                break
    assert closed is not None and out[closed + 1] == ';'


def test_markers_are_blanked_in_the_mask():
    # the marker lives in a comment, so callers must keep the raw text as well
    src = '// FUN_00123456\nvoid f(void) {}\n'
    assert 'FUN_00123456' not in blank(src)
    assert 'FUN_00123456' in src
