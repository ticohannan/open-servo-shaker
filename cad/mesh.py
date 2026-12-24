# Copyright (c) 2026, Tico Hannan. BSD 3-Clause License, see LICENSE.
"""Triangle meshes of an assembly's parts for the 3D view in docs/viewer/.

    python cad/mesh.py <path to sw-claude-kit> [assembly name]

Builds every part of cad/specs/<assembly>.asm.json with the kit's build123d half and writes
docs/viewer/mesh.json: one entry per component with its colour, its place and its triangles.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).parent


def main(kit: str, name: str = "shaker_100") -> None:
    sys.path.insert(0, kit)
    from partspec import b3d, spec as S

    asm = json.loads((HERE / "specs" / f"{name}.asm.json").read_text(encoding="utf-8"))
    out = []
    for c in asm["components"]:
        solid = b3d.build(S.load(str(HERE / "specs" / f"{c['part']}.json"))).solid
        at = [float(S.evaluate(x, asm["params"])) for x in c.get("at", [0, 0, 0])]
        vertices, triangles = solid.tessellate(0.15, 0.3)
        out.append({"id": c["id"], "color": c.get("color", "#9AA4B0"), "at": at,
                    "v": [round(x, 2) for p in vertices for x in (p.X, p.Y, p.Z)], "f": [i for t in triangles for i in t]})
    target = HERE.parent / "docs" / "viewer" / "mesh.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
    print("wrote", target, target.stat().st_size, "bytes,", len(out), "parts")


if __name__ == "__main__":
    main(*sys.argv[1:3])
