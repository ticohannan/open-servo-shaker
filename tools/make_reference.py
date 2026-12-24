# Copyright (c) 2026, Tico Hannan. BSD 3-Clause License, see LICENSE.
"""Writes docs/reference.md from the package's own docstrings.

    python tools/make_reference.py

Run it after changing a function's signature or docstring.
"""

from __future__ import annotations

import importlib
import inspect
import pkgutil
from pathlib import Path

import servoshaker

ORDER = ["kinematics", "checks", "track", "fit", "log", "bench", "boom", "practice"]


def _signature(f) -> str:
    try:
        return str(inspect.signature(f, eval_str=True)).replace("numpy.", "np.")
    except Exception:
        return str(inspect.signature(f))


def main() -> None:
    names = [m.name for m in pkgutil.iter_modules(servoshaker.__path__) if not m.name.startswith("_")]
    names.sort(key=lambda n: ORDER.index(n) if n in ORDER else len(ORDER))
    out = ["# Python reference", "",
           "Every public function of the `servoshaker` package, with its signature and its own description. "
           "This page is written by `tools/make_reference.py` from the code; how the functions fit together is in the "
           "[guide](guide.md) and the [software page](software.md).", ""]
    for name in names:
        module = importlib.import_module(f"servoshaker.{name}")
        out += [f"## servoshaker.{name}", "", inspect.cleandoc(module.__doc__ or ""), ""]
        for fname, f in vars(module).items():
            if not inspect.isfunction(f) or f.__module__ != module.__name__ or fname.startswith("_"):
                continue
            out += [f"### {fname}", "", "```python", f"{fname}{_signature(f)}", "```", "", inspect.cleandoc(f.__doc__ or "No description."), ""]
    target = Path(__file__).parent.parent / "docs" / "reference.md"
    target.write_text("\n".join(out), encoding="utf-8")
    print("wrote", target)


if __name__ == "__main__":
    main()
