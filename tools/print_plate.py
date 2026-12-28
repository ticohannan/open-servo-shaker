# Copyright (c) 2026, Tico Hannan. BSD 3-Clause License, see LICENSE.
"""Writes cad/print/open-servo-shaker_plate.3mf: every printed part, as many of each as the rig needs,
each lying the way it prints, laid out on one bed.

    python tools/print_plate.py <path to sw-claude-kit> [bed_x bed_y bed_z]

Which way each part lies and how many are in PRINT in cad/design.py. The STL files come from
cad/mesh.py; turning them into the print position, the layout and the 3MF itself are the kit's
(partspec.fab), which only turns and moves parts and cannot mirror one. The bed defaults to
235 x 256 x 256 mm.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "cad"))

import design  # noqa: E402

ORDER = ["stand", "encoder_bracket", "boom_100", "boom_050", "adapter_iis3dwb", "adapter_adxl375", "adapter_lsm6dsv16x", "board_spacer"]


def main(kit: str, bed=(235.0, 256.0, 256.0), gap: float = 8.0) -> None:
    sys.path.insert(0, kit)
    from partspec import fab

    meshes = []
    for name in ORDER + [n for n in design.PRINT if n not in ORDER]:
        how = design.PRINT[name]
        tris = fab.print_frame(fab.read_stl(ROOT / "cad" / "print" / f"{name}.stl"), how["down"])
        for copy in range(how["count"]):
            meshes.append((name if how["count"] == 1 else f"{name}_{copy + 1}", tris))
    placed = fab.plate_layout(meshes, bed[:2], gap)
    problems = [c for c in fab.check_plate(placed, bed, gap) if not c.get("ok", True)]
    if problems:
        raise SystemExit(f"the parts do not fit the bed {bed}: {problems}")
    out = ROOT / "cad" / "print" / "open-servo-shaker_plate.3mf"
    fab.write_3mf_objects(placed, out, "open-servo-shaker")
    print("wrote", out.relative_to(ROOT), "with", len(placed), "objects on a", "x".join(f"{b:g}" for b in bed), "mm bed")


if __name__ == "__main__":
    if len(sys.argv) not in (2, 5):
        raise SystemExit(__doc__)
    main(sys.argv[1], *( [tuple(float(x) for x in sys.argv[2:5])] if len(sys.argv) == 5 else [] ))
