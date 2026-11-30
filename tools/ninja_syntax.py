"""A minimal writer for ninja build files (no third-party dependency).

The interface follows the `ninja_syntax` module that ships with ninja
(Writer.rule/build/variable/default/...), so swapping in the upstream module
needs no change to configure.py.  Paths are escaped for ninja ($, space and
colon), so a path with spaces or a Windows drive letter is safe in a build line.
"""
from __future__ import annotations

from typing import Iterable


def escape(text: str) -> str:
    """Escape `$` in a variable value or command (ninja's only metacharacter there)."""
    return text.replace("$", "$$")


def escape_path(path: str) -> str:
    """Escape a path for the input/output lists of a build statement."""
    return str(path).replace("$", "$$").replace(" ", "$ ").replace(":", "$:")


def as_list(value) -> list:
    if value is None:
        return []
    if isinstance(value, (list, tuple)):
        return list(value)
    return [value]


class Writer:
    def __init__(self, output) -> None:
        self.output = output

    def newline(self) -> None:
        self.output.write("\n")

    def comment(self, text: str) -> None:
        for line in text.splitlines() or [""]:
            self.output.write(f"# {line}\n")

    def variable(self, key: str, value, indent: int = 0) -> None:
        if value is None:
            return
        value = " ".join(map(str, value)) if isinstance(value, (list, tuple)) else str(value)
        self.output.write(f"{'  ' * indent}{key} = {value}\n")

    def pool(self, name: str, depth: int) -> None:
        self.output.write(f"pool {name}\n")
        self.variable("depth", depth, indent=1)

    def rule(self, name: str, command: str, description: str | None = None,
             depfile: str | None = None, generator: bool = False, pool: str | None = None,
             restat: bool = False, rspfile: str | None = None,
             rspfile_content: str | None = None, deps: str | None = None) -> None:
        self.output.write(f"rule {name}\n")
        self.variable("command", command, indent=1)
        self.variable("description", description, indent=1)
        self.variable("depfile", depfile, indent=1)
        self.variable("generator", "1" if generator else None, indent=1)
        self.variable("pool", pool, indent=1)
        self.variable("restat", "1" if restat else None, indent=1)
        self.variable("rspfile", rspfile, indent=1)
        self.variable("rspfile_content", rspfile_content, indent=1)
        self.variable("deps", deps, indent=1)

    def build(self, outputs, rule: str, inputs=None, implicit=None, order_only=None,
              variables: dict | None = None, implicit_outputs=None, pool: str | None = None) -> None:
        def paths(items: Iterable) -> list[str]:
            return [escape_path(p) for p in as_list(items)]

        out = paths(outputs)
        if implicit_outputs:
            out += ["|", *paths(implicit_outputs)]
        ins = [rule, *paths(inputs)]
        if implicit:
            ins += ["|", *paths(implicit)]
        if order_only:
            ins += ["||", *paths(order_only)]
        line = f"build {' '.join(out)}: {' '.join(ins)}"
        if len(line) > 120:  # one path per line keeps long lists reviewable
            line = f"build {' '.join(out)}: $\n    " + " $\n    ".join(ins)
        self.output.write(line + "\n")
        if pool:
            self.variable("pool", pool, indent=1)
        for key, value in (variables or {}).items():
            self.variable(key, value, indent=1)

    def default(self, targets) -> None:
        self.output.write(f"default {' '.join(escape_path(t) for t in as_list(targets))}\n")
