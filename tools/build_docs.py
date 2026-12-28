# Copyright (c) 2026, Tico Hannan. BSD 3-Clause License, see LICENSE.
"""Makes everything on the documentation site that is written from the design and the code.

    python tools/build_docs.py <path to sw-claude-kit>

In order: the part specs and the measuring list (cad/design.py), a 3D view of every part and assembly
(cad/mesh.py, which needs the kit), the print plate with every part on one bed (tools/print_plate.py), the arm analysis and its plots (tools/arm_analysis.py), the bench sheet (tools/bench_sheet.py), and the
Python reference (tools/make_reference.py). It then records what it was made from in docs/generated.json;
tests/test_docs_current.py fails when the design or the beam formulas have changed since.

Run it after every change to cad/design.py: a changed size, a new part, a new arm variant.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent


def inputs() -> dict:
    """What the generated pages depend on, as one hash per group."""
    def digest(paths) -> str:
        h = hashlib.sha256()
        for p in sorted(paths):
            h.update(p.relative_to(ROOT).as_posix().encode())
            h.update(p.read_bytes().replace(b"\r\n", b"\n"))
        return h.hexdigest()[:16]
    return {"design": digest([ROOT / "cad" / "design.py"]),
            "specs": digest((ROOT / "cad" / "specs").glob("*.json")),
            "arm_analysis": digest([ROOT / "servoshaker" / "boom.py", ROOT / "tools" / "arm_analysis.py"])}


def main(kit: str) -> None:
    for command in (["cad/design.py"], ["cad/mesh.py", kit], ["tools/print_plate.py", kit], ["tools/arm_analysis.py"], ["tools/bench_sheet.py"], ["tools/make_reference.py"]):
        subprocess.run([sys.executable, *command], cwd=ROOT, check=True)
    for picture in (ROOT / "cad" / "drafts").glob("*/*.png"):          # flat pictures, where the kit's previews exist
        name = picture.parent.name if picture.name == "preview.png" else picture.stem.replace("_default", "")
        (ROOT / "docs" / "img" / f"{name}.png").write_bytes(picture.read_bytes())
    (ROOT / "docs" / "generated.json").write_text(json.dumps(inputs(), indent=1) + "\n", encoding="utf-8")
    print("docs/generated.json:", inputs())


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
