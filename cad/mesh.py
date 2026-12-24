# Copyright (c) 2026, Tico Hannan. BSD 3-Clause License, see LICENSE.
"""Triangle meshes of an assembly's parts for the 3D view in docs/viewer/.

    python cad/mesh.py <path to sw-claude-kit>

Builds every part and assembly in cad/specs/ with the kit's build123d half and writes one file each
to docs/viewer/parts/: a list of components with colour, place and triangles. docs/viewer/mesh.json
is the 100 mm rig, the page's default view.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).parent


def _mesh(solid, at=(0.0, 0.0, 0.0)):
    vertices, triangles = solid.tessellate(0.15, 0.3)
    return [[p.X + at[0], p.Y + at[1], p.Z + at[2]] for p in vertices], [i for t in triangles for i in t]


def assembly(b3d, S, name: str) -> list:
    asm = json.loads((HERE / "specs" / f"{name}.asm.json").read_text(encoding="utf-8"))
    out = []
    for c in asm["components"]:
        solid = b3d.build(S.load(str(HERE / "specs" / f"{c['part']}.json"))).solid
        at = [float(S.evaluate(x, asm["params"])) for x in c.get("at", [0, 0, 0])]
        v, f = _mesh(solid)
        group = c["id"].rstrip("0123456789")
        if group != c["id"]:
            # numbered copies (spacer1, spacer2, ...) become one entry, placed by their vertices
            group += "s"
            v = [[p[i] + at[i] for i in range(3)] for p in v]
            at = [0.0, 0.0, 0.0]
            same = [e for e in out if e["id"] == group]
            if same:
                n = len(same[0]["v"]) // 3
                same[0]["v"] += [round(x, 2) for p in v for x in p]
                same[0]["f"] += [i + n for i in f]
                continue
        out.append({"id": group, "color": c.get("color", "#9AA4B0"), "at": at, "v": [round(x, 2) for p in v for x in p], "f": f})
    return out


def main(kit: str) -> None:
    sys.path.insert(0, kit)
    from partspec import b3d, spec as S

    viewer = HERE.parent / "docs" / "viewer"
    parts = viewer / "parts"
    parts.mkdir(parents=True, exist_ok=True)
    for old in parts.glob("*.json"):
        old.unlink()
    written = []
    for path in sorted((HERE / "specs").glob("*.json")):
        if path.name.endswith(".asm.json"):
            name = path.name[:-len(".asm.json")]
            meshes = assembly(b3d, S, name)
        else:
            name = path.stem
            if name.endswith("_stub"):
                continue                 # stand-ins for bought parts: only inside the assemblies
            v, f = _mesh(b3d.build(S.load(str(path))).solid)
            meshes = [{"id": name, "color": "#D8A23A", "at": [0.0, 0.0, 0.0], "v": [round(x, 2) for p in v for x in p], "f": f}]
        (parts / f"{name}.json").write_text(json.dumps(meshes, separators=(",", ":")), encoding="utf-8")
        written.append(name)
    # the page's default view
    (viewer / "mesh.json").write_text((parts / "shaker_100.json").read_text(encoding="utf-8"), encoding="utf-8")
    print("wrote", len(written), "views to", parts, ":", ", ".join(written))


if __name__ == "__main__":
    main(sys.argv[1])
