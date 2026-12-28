# Copyright (c) 2026, Tico Hannan. BSD 3-Clause License, see LICENSE.
"""The shaker's printed parts, from one table of dimensions.

Writes part specs and an assembly spec in the partspec format of sw-claude-kit
(https://github.com/ticohannan/sw-claude-kit) into cad/specs/. Check them without SolidWorks:

    python cad/design.py
    cd <sw-claude-kit>
    python -m partspec preview <this repo>/cad/specs/stand.json
    python -m partspec asm <this repo>/cad/specs/shaker_100.asm.json

Every dimension of a bought part is in BOUGHT with where it came from. A value marked "assumed" is a
placeholder until the part is measured: change it here, run this file again, and every spec follows.

Frame, the same in every part and in the assembly: the servo's shaft is the Z axis, pointing up; the
arm at rest points along +X; the servo's body lies along X, mostly on the -X side. Each part's own
Z = 0 is its underside; the assembly stacks them.
"""

from __future__ import annotations

import json
from pathlib import Path

# name: (mm, "documented" | "measured" | "calculated" | "assumed", source or what to measure)
BOUGHT = {
    # DS3235 servo
    "body_l": (40.0, "documented", "DS3235 data sheet, size 40 x 20 x 38.5"),
    "body_w": (20.0, "documented", "DS3235 data sheet"),
    "tab_hole_dx": (49.5, "documented", "seller listing, mounting holes 49.5 x 10"),
    "tab_hole_dy": (10.0, "documented", "seller listing"),
    "tab_l": (54.52, "measured", "length over both mounting tabs; Tico, caliper, 2026-12-28"),
    "tab_t": (3.17, "measured", "thickness of a mounting tab; Tico, caliper, 2026-12-28"),
    "axis_off": (10.13, "measured", "shaft axis from the middle of the tabs' length (tab end to the horn's far edge 47.31, less half the horn's 19.84, less half of 54.52); Tico, caliper, 2026-12-28"),
    "below_tab": (25.13, "measured", "underside of the tabs to the bottom of the case (28.30 to the tab's top face, less the tab's 3.17); Tico, caliper, 2026-12-28"),
    "case_top": (11.0, "assumed", "underside of the tabs to the top of the case"),
    "horn_top": (19.9, "measured", "underside of the tabs to the top face of the horn, horn pressed on (45.03 from the case's bottom, less 25.13); Tico, caliper, 2026-12-28"),
    # horn (25 teeth, metal, clamping)
    "horn_d": (19.84, "measured", "horn's outside diameter where the arm sits; Tico, caliper, 2026-12-28"),
    "horn_bolt_circle": (14.11, "measured", "circle the horn's M3 threaded holes lie on (16.67 over two opposite holes, less one hole's 2.56); Tico, caliper, 2026-12-28"),
    "horn_screw_head_d": (4.96, "measured", "head of the screw that holds the horn on the shaft; Tico, caliper, 2026-12-28"),
    "horn_screw_head_h": (1.59, "measured", "its height above the horn's top face (46.62 less 45.03 from the case's bottom); Tico, caliper, 2026-12-28"),
    # AS5600 module and its magnet
    "magnet_d": (3.97, "measured", "diameter of the disc magnet that came with the module; Tico, caliper, 2026-12-28"),
    "magnet_t": (1.6, "measured", "its thickness; Tico, caliper, 2026-12-28"),
    "board_lx": (23.2, "documented", "AS5600 module, seller's dimensioned photo (added 2026-12-24): size across the two pin rows"),
    "board_ly": (22.7, "documented", "same photo: size along the pin rows"),
    "board_hole_s": (15.63, "measured", "AS5600 module: spacing of two neighbouring corner holes (19.82 over both, less one hole's 4.19); the chip is taken to be at the middle; Tico, caliper, 2026-12-28"),
    "board_hole_d": (4.19, "measured", "AS5600 module: a corner hole's diameter; Tico, caliper, 2026-12-28"),
    "board_pin_x": (6.7, "calculated", "same photo: the two rows of solder pads are this far either side of the chip"),
    "board_t": (1.6, "assumed", "board thickness"),
    "chip_h": (1.75, "documented", "AS5600 data sheet, SOIC-8 height A, maximum"),
    # sensor board at the arm's tip
    "tip_hole_s": (20.32, "assumed", "square hole spacing of a 1 x 1 inch sensor board, for its adapter plate"),
}

# Choices (not measurements).
CHOICE = {
    "radius": 100.0,        # shaft axis to the middle of the sensor board: the r of the formulas
    "boom_w": 20.0,         # along the swing: the stiff direction
    "boom_t": 10.0,        # along the shaft. 10 and not 6: a blocked arm with the servo at stall, and a push on the tip (docs/arm-analysis.md)
    "boom_back": 12.0,      # how far the arm reaches behind the axis
    "boss_h": 5.0,          # plastic between the horn's steel screw and the magnet, with the screw's recess
    "gap": 0.8,             # magnet to chip, with no washers under the bracket's foot: the least gap. The magnet is small
                            # (4 x 1.6 mm), so it starts close; washers raise it. The AS5600 data sheet gives 0.5 to 3 by the magnet
    "standoff": 3.0,        # spacers between the board and the bracket: room for the solder joints and wires on the board's back
    "board_hole_clear": 4.0,  # oversize, so the board can be slid until the chip is over the shaft (within 0.25 mm, same sheet)
    "plate_l": 116.0, "plate_w": 64.0, "plate_t": 6.0,
    "leg_h": 42.0, "leg_t": 8.0, "foot_l": 22.0, "foot_t": 6.0,
    "neck_w": 28.0, "neck_t": 6.0, "post_l": 20.0, "post_x": -52.0, "foot_w": 48.0, "neck_foot_t": 5.0,
    "tip_pitch": 10.0,      # the tip's grid of M3 holes: 3 x 3, for adapter plates
    "tip_pad": 32.0,
    "adapter_t": 3.0,
    "m3_clear": 3.4,        # ISO 273 normal fit
    "m25_clear": 2.9,
    "m6_clear": 6.6,
}

V = {k: v[0] for k, v in BOUGHT.items()} | CHOICE

# The arms that are drawn, and others set beside them in docs/arm-analysis.md. To propose another arm,
# add a row and run tools/build_docs.py. Sizes in mm: length is the shaft's axis to the middle of the
# sensor; along is the section's size along the swing, across its size along the shaft.
ARM_VARIANTS = [
    {"name": "Arm, 100 mm", "spec": "boom_100", "status": "drawn", "length": 100.0, "along": 20.0, "across": 10.0, "material": "PLA, printed solid"},
    {"name": "Arm, 50 mm", "spec": "boom_050", "status": "drawn", "length": 50.0, "along": 20.0, "across": 10.0, "material": "PLA, printed solid"},
    {"name": "100 mm in PETG", "status": "alternative", "length": 100.0, "along": 20.0, "across": 10.0, "material": "PETG, printed solid"},
    {"name": "100 mm, thinner (20 x 6): the first section drawn", "status": "alternative", "length": 100.0, "along": 20.0, "across": 6.0, "material": "PLA, printed solid"},
    {"name": "100 mm aluminium bar (12.7 x 3.2)", "status": "alternative", "length": 100.0, "along": 12.7, "across": 3.2, "material": "aluminium 6061-T6"},
    {"name": "200 mm", "status": "alternative", "length": 200.0, "along": 20.0, "across": 10.0, "material": "PLA, printed solid"},
    {"name": "200 mm, deeper (30 x 10)", "status": "alternative", "length": 200.0, "along": 30.0, "across": 10.0, "material": "PLA, printed solid"},
    {"name": "300 mm aluminium bar (25.4 x 3.2)", "status": "alternative", "length": 300.0, "along": 25.4, "across": 3.2, "material": "aluminium 6061-T6"},
]
OUT = Path(__file__).parent / "specs"


def stand() -> dict:
    """A table the servo hangs through, on two legs with feet. Printed upside down, no supports. Laid on
    its long side (all of that side is one plane) the shaft is horizontal."""
    v = V
    cx = -v["axis_off"]                                    # middle of the servo's body, and of the plate
    half = v["plate_l"] / 2
    legs = [{"rect": {"w": "leg_t", "h": "plate_w", "cx": f"plate_cx - {s}*(plate_l/2 - leg_t/2)", "cy": 0}} for s in (1, -1)]
    feet = [{"rect": {"w": "foot_l", "h": "plate_w", "cx": f"plate_cx - {s}*(plate_l/2 + foot_l/2)", "cy": 0}} for s in (1, -1)]
    foot_holes = [{"circle": {"d": "m6_clear", "cx": f"plate_cx - {s}*(plate_l/2 + foot_l/2)", "cy": f"{t}*plate_w/4"}}
                  for s in (1, -1) for t in (1, -1)]
    tab_holes = [{"circle": {"d": "m3_clear", "cx": f"plate_cx + {s}*tab_hole_dx/2", "cy": f"{t}*tab_hole_dy/2"}} for s in (1, -1) for t in (1, -1)]
    neck_holes = [{"circle": {"d": "m3_clear", "cx": "post_x", "cy": f"{t}*neck_hole_y"}} for t in (1, -1)]
    assert cx - half < v["post_x"] - v["post_l"] / 2, "the plate has to reach under the encoder bracket's foot"
    return {"name": "stand", "units": "mm",
            "params": {"plate_l": v["plate_l"], "plate_w": v["plate_w"], "plate_t": v["plate_t"], "plate_cx": cx,
                       "leg_h": v["leg_h"], "leg_t": v["leg_t"], "foot_l": v["foot_l"], "foot_t": v["foot_t"],
                       "body_l": v["body_l"], "body_w": v["body_w"], "body_clear": 0.6,
                       "tab_hole_dx": v["tab_hole_dx"], "tab_hole_dy": v["tab_hole_dy"], "m3_clear": v["m3_clear"], "m6_clear": v["m6_clear"],
                       "post_x": v["post_x"], "neck_hole_y": v["foot_w"] / 2 - 6},
            "features": [
                {"id": "plate", "op": "extrude", "plane": {"z": "leg_h"}, "depth": "plate_t",
                 "profile": {"rect": {"w": "plate_l", "h": "plate_w", "cx": "plate_cx", "cy": 0}}},
                {"id": "legs", "op": "extrude", "plane": {"z": 0}, "depth": "leg_h", "profile": legs},
                {"id": "feet", "op": "extrude", "plane": {"z": 0}, "depth": "foot_t", "profile": feet},
                {"id": "servo_opening", "op": "cut", "plane": {"z": "leg_h + plate_t"}, "extent": "through_all",
                 "profile": {"rect": {"w": "body_l + 2*body_clear", "h": "body_w + 2*body_clear", "cx": "plate_cx", "cy": 0}}},
                {"id": "tab_holes", "op": "cut", "plane": {"z": "leg_h + plate_t"}, "depth": "plate_t", "dir": "-z", "profile": tab_holes},
                {"id": "bracket_holes", "op": "cut", "plane": {"z": "leg_h + plate_t"}, "depth": "plate_t", "dir": "-z", "profile": neck_holes},
                {"id": "foot_holes", "op": "cut", "plane": {"z": "foot_t"}, "depth": "foot_t", "dir": "-z", "profile": foot_holes},
            ]}


def boom(name: str, radius: float) -> dict:
    """The arm: a flat bar bolted on the horn, wide side along the swing, a boss over the shaft that
    holds the encoder's magnet on the axis, and at its tip a square pad with a 3 x 3 grid of M3 holes.
    A sensor never bolts to the arm itself: it sits on an adapter plate that picks up the grid, so a
    new sensor needs a new plate and the arm stays as it is. The grid's middle hole is at the radius."""
    v = V
    horn = [{"circle": {"d": "m3_clear", "cx": f"{c}*horn_bolt_circle/2", "cy": f"{s}*horn_bolt_circle/2"}} for c, s in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    grid = [{"circle": {"d": "m3_clear", "cx": "radius - tip_pitch", "cy": "-tip_pitch"},
             "pattern": {"grid": {"nx": 3, "ny": 3, "dx": "tip_pitch", "dy": "tip_pitch"}}}]
    return {"name": name, "units": "mm",
            "params": {"radius": radius, "boom_w": v["boom_w"], "boom_t": v["boom_t"], "boom_back": v["boom_back"], "pad": v["tip_pad"],
                       "horn_bolt_circle": v["horn_bolt_circle"], "m3_clear": v["m3_clear"], "tip_pitch": v["tip_pitch"],
                       "boss_d": v["magnet_d"] + 2.4, "boss_h": v["boss_h"],
                       "magnet_d": v["magnet_d"], "magnet_fit": 0.2, "magnet_t": v["magnet_t"],
                       "head_d": v["horn_screw_head_d"] + 0.8, "head_h": v["horn_screw_head_h"] + 0.5},
            "features": [
                {"id": "bar", "op": "extrude", "depth": "boom_t",
                 "profile": {"rect": {"w": "radius + boom_back", "h": "boom_w", "cx": "(radius - boom_back)/2", "cy": 0}}},
                {"id": "tip_pad", "op": "extrude", "depth": "boom_t", "profile": {"rect": {"w": "pad", "h": "pad", "cx": "radius", "cy": 0}}},
                {"id": "magnet_boss", "op": "extrude", "plane": {"z": "boom_t"}, "depth": "boss_h", "profile": {"circle": {"d": "boss_d", "cx": 0, "cy": 0}}},
                {"id": "magnet_pocket", "op": "cut", "plane": {"z": "boom_t + boss_h"}, "depth": "magnet_t", "dir": "-z",
                 "profile": {"circle": {"d": "magnet_d + magnet_fit", "cx": 0, "cy": 0}}},
                {"id": "screw_recess", "op": "cut", "plane": {"z": 0}, "depth": "head_h", "dir": "+z", "profile": {"circle": {"d": "head_d", "cx": 0, "cy": 0}}},
                {"id": "horn_holes", "op": "cut", "plane": {"z": "boom_t"}, "depth": "boom_t", "dir": "-z", "profile": horn},
                {"id": "tip_grid", "op": "cut", "plane": {"z": "boom_t"}, "depth": "boom_t", "dir": "-z", "profile": grid},
            ]}


def adapter_plate() -> dict:
    """An adapter for a 1 x 1 inch sensor board: a plate that bolts to four holes of the arm's grid (the
    middles of its sides) and carries the board on its own four holes. Its middle is over the grid's
    middle hole, so the sensor's chip can sit at the radius. The pattern for other sensors: copy this
    function, keep the four grid holes, change the rest."""
    v = V
    grid = [{"circle": {"d": "m3_clear", "cx": f"{c}*tip_pitch", "cy": f"{s}*tip_pitch"}} for c, s in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    board = [{"circle": {"d": "m25_clear", "cx": f"{c}*tip_hole_s/2", "cy": f"{s}*tip_hole_s/2"}} for c in (1, -1) for s in (1, -1)]
    return {"name": "adapter_plate_1in", "units": "mm",
            "params": {"pad": v["tip_pad"], "adapter_t": v["adapter_t"], "tip_pitch": v["tip_pitch"], "tip_hole_s": v["tip_hole_s"],
                       "m3_clear": v["m3_clear"], "m25_clear": v["m25_clear"]},
            "features": [
                {"id": "plate", "op": "extrude", "depth": "adapter_t", "profile": {"rect": {"w": "pad", "h": "pad", "cx": 0, "cy": 0}}},
                {"id": "grid_holes", "op": "cut", "plane": {"z": "adapter_t"}, "depth": "adapter_t", "dir": "-z", "profile": grid},
                {"id": "board_holes", "op": "cut", "plane": {"z": "adapter_t"}, "depth": "adapter_t", "dir": "-z", "profile": board},
            ]}


def levels() -> dict:
    """Heights above the stand's top face (the underside of the servo's tabs)."""
    v = V
    magnet_top = v["horn_top"] + v["boom_t"] + v["boss_h"]
    board_under = magnet_top + v["gap"] + v["chip_h"]
    return {"boom_z": v["horn_top"], "magnet_top": magnet_top, "chip_face": magnet_top + v["gap"], "board_under": board_under,
            "board_top": board_under + v["board_t"], "neck_under": board_under + v["board_t"] + v["standoff"]}


def encoder_bracket() -> dict:
    """A post behind the servo with an arm that reaches over the shaft and holds the encoder board,
    chip down, above the magnet. Printed on its side, no supports. The board hangs on four M3 screws
    with a spacer on each, which leaves room above the board for its solder joints and wires; the
    wires leave sideways. The holes are oversize: slide the board until the chip is over the shaft
    (the sight hole is on the axis), then tighten. The gap is set with washers under the foot."""
    v, lv = V, levels()
    reach = v["board_lx"] / 2 + 3.0
    board = [{"circle": {"d": "board_hole_clear", "cx": f"{c}*board_hole_s/2", "cy": f"{t}*board_hole_s/2"}} for c in (1, -1) for t in (1, -1)]
    foot_holes = [{"circle": {"d": "m3_clear", "cx": "post_x", "cy": f"{t}*neck_hole_y"}} for t in (1, -1)]
    return {"name": "encoder_bracket", "units": "mm",
            "params": {"post_x": v["post_x"], "post_l": v["post_l"], "neck_w": v["neck_w"], "neck_t": v["neck_t"], "neck_under": lv["neck_under"],
                       "reach": reach, "foot_w": v["foot_w"], "neck_foot_t": v["neck_foot_t"], "neck_hole_y": v["foot_w"] / 2 - 6,
                       "m3_clear": v["m3_clear"], "board_hole_s": v["board_hole_s"], "board_hole_clear": v["board_hole_clear"], "sight_d": 3.0},
            "features": [
                {"id": "post", "op": "extrude", "depth": "neck_under + neck_t",
                 "profile": {"rect": {"w": "post_l", "h": "neck_w", "cx": "post_x", "cy": 0}}},
                {"id": "foot", "op": "extrude", "depth": "neck_foot_t", "profile": {"rect": {"w": "post_l", "h": "foot_w", "cx": "post_x", "cy": 0}}},
                {"id": "neck", "op": "extrude", "plane": {"z": "neck_under"}, "depth": "neck_t",
                 "profile": {"rect": {"w": "reach - post_x", "h": "neck_w", "cx": "(reach + post_x)/2", "cy": 0}}},
                {"id": "foot_holes", "op": "cut", "plane": {"z": "neck_foot_t"}, "depth": "neck_foot_t", "dir": "-z", "profile": foot_holes},
                {"id": "board_holes", "op": "cut", "plane": {"z": "neck_under + neck_t"}, "depth": "neck_t", "dir": "-z", "profile": board},
                {"id": "sight_hole", "op": "cut", "plane": {"z": "neck_under + neck_t"}, "depth": "neck_t", "dir": "-z",
                 "profile": {"circle": {"d": "sight_d", "cx": 0, "cy": 0}}},
            ]}


def board_spacer() -> dict:
    """One of the four spacers between the encoder board and the bracket: a short tube for an M3 screw."""
    v = V
    return {"name": "board_spacer", "units": "mm", "params": {"standoff": v["standoff"], "spacer_d": 6.5, "m3_clear": v["m3_clear"]},
            "features": [
                {"id": "tube", "op": "extrude", "depth": "standoff", "profile": [{"circle": {"d": "spacer_d", "cx": 0, "cy": 0}}, {"circle": {"d": "m3_clear", "cx": 0, "cy": 0}}]},
            ]}


def servo_stub() -> dict:
    """The servo with its horn as plain blocks, for checking that things clear it. Its Z = 0 is the bottom of its case."""
    v = V
    return {"name": "servo_stub", "units": "mm",
            "params": {"body_l": v["body_l"], "body_w": v["body_w"], "cx": -v["axis_off"], "below_tab": v["below_tab"], "tab_l": v["tab_l"],
                       "tab_t": v["tab_t"], "case_top": v["case_top"], "horn_top": v["horn_top"], "horn_d": v["horn_d"]},
            "features": [
                {"id": "case", "op": "extrude", "depth": "below_tab + case_top", "profile": {"rect": {"w": "body_l", "h": "body_w", "cx": "cx", "cy": 0}}},
                {"id": "tabs", "op": "extrude", "plane": {"z": "below_tab"}, "depth": "tab_t", "profile": {"rect": {"w": "tab_l", "h": "body_w", "cx": "cx", "cy": 0}}},
                {"id": "horn", "op": "extrude", "plane": {"z": "below_tab + case_top"}, "depth": "horn_top - case_top",
                 "profile": {"circle": {"d": "horn_d", "cx": 0, "cy": 0}}},
            ]}


def board_stub() -> dict:
    """The encoder module as a plate with its four holes and its chip underneath. Its Z = 0 is the chip's face."""
    v = V
    holes = [{"circle": {"d": "board_hole_d", "cx": f"{c}*board_hole_s/2", "cy": f"{t}*board_hole_s/2"}} for c in (1, -1) for t in (1, -1)]
    return {"name": "board_stub", "units": "mm",
            "params": {"board_lx": v["board_lx"], "board_ly": v["board_ly"], "board_t": v["board_t"], "chip_h": v["chip_h"],
                       "board_hole_s": v["board_hole_s"], "board_hole_d": v["board_hole_d"]},
            "features": [
                {"id": "board", "op": "extrude", "plane": {"z": "chip_h"}, "depth": "board_t",
                 "profile": [{"rect": {"w": "board_lx", "h": "board_ly", "cx": 0, "cy": 0}}] + holes},
                {"id": "chip", "op": "extrude", "plane": {"z": 0}, "depth": "chip_h", "profile": {"rect": {"w": 4.9, "h": 3.9, "cx": 0, "cy": 0}}},
            ]}


def assembly(name: str, boom_part: str, radius: float) -> dict:
    v, lv = V, levels()
    top = v["leg_h"] + v["plate_t"]                      # the stand's top face
    return {"name": name, "kind": "assembly",
            "params": {"TOP": top, "BOOM_Z": lv["boom_z"], "CHIP_Z": lv["chip_face"], "SERVO_Z": top - v["below_tab"],
                       "RADIUS": radius, "BOOM_T": v["boom_t"], "BOARD_TOP": lv["board_top"]},
            "components": [
                {"id": "stand", "part": "stand", "fixed": True},
                {"id": "servo", "part": "servo_stub", "ref": "stand", "at": [0, 0, "SERVO_Z"], "color": "#4060C0"},
                {"id": "boom", "part": boom_part, "ref": "stand", "at": [0, 0, "TOP + BOOM_Z"], "color": "#E0A030"},
                {"id": "adapter", "part": "adapter_plate_1in", "ref": "stand", "at": ["RADIUS", 0, "TOP + BOOM_Z + BOOM_T"], "color": "#8060B0"},
                {"id": "bracket", "part": "encoder_bracket", "ref": "stand", "at": [0, 0, "TOP"], "color": "#50A060"},
                {"id": "board", "part": "board_stub", "ref": "stand", "at": [0, 0, "TOP + CHIP_Z"], "color": "#C04040"},
            ] + [{"id": f"spacer{n}", "part": "board_spacer", "ref": "stand", "at": [c * v["board_hole_s"] / 2, t * v["board_hole_s"] / 2, "TOP + BOARD_TOP"],
                  "color": "#D0D0D0"} for n, (c, t) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1)), 1)] + [
            ],
            "explode": [{"components": ["boom"], "move": [0, 0, 25]}, {"components": ["adapter"], "move": [0, 0, 45]}, {"components": ["bracket", "board"], "move": [-30, 0, 45]}]}


def _write(path, text: str) -> None:
    """Leaves a file alone when it would not change, so that its date says when the part last changed."""
    if not path.exists() or path.read_text(encoding="utf-8") != text:
        path.write_text(text, encoding="utf-8")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.json"):
        old.unlink()
    specs = [stand(), boom("boom_100", V["radius"]), boom("boom_050", 50.0), adapter_plate(), encoder_bracket(), board_spacer(), servo_stub(), board_stub()]
    for spec in specs:
        _write(OUT / f"{spec['name']}.json", json.dumps(spec, indent=1) + "\n")
    for asm in (assembly("shaker_100", "boom_100", V["radius"]), assembly("shaker_050", "boom_050", 50.0)):
        _write(OUT / f"{asm['name']}.asm.json", json.dumps(asm, indent=1) + "\n")
    rows = ["# Dimensions of bought parts", "",
            "Written by `design.py` from its table. Measure every row marked *assumed* or *calculated* with a caliper before printing,",
            "put the value in `design.py` and run it again.", "", "| Name | mm | | Source, or what to measure |", "| --- | --- | --- | --- |"]
    rows += [f"| `{k}` | {x:g} | *{kind}* | {what} |" for k, (x, kind, what) in BOUGHT.items()]
    lv = levels()
    rows += ["", "Heights above the stand's top face that follow from these (*calculated*):", "", "| | mm |", "| --- | --- |"]
    rows += [f"| {label} | {lv[k]:g} |" for k, label in (("boom_z", "Underside of the arm"), ("magnet_top", "Top of the magnet"), ("chip_face", "Face of the encoder chip"), ("board_top", "Back of the encoder board"),
                                                         ("neck_under", "Underside of the encoder bracket's arm"))]
    (OUT.parent / "MEASURE.md").write_text("\n".join(rows) + "\n", encoding="utf-8")
    print("wrote", len(specs), "parts and 2 assemblies to", OUT)
    print("levels above the stand's top face:", {k: round(x, 2) for k, x in levels().items()})


if __name__ == "__main__":
    main()
