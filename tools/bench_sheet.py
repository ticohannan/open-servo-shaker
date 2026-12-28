# Copyright (c) 2026, Tico Hannan. BSD 3-Clause License, see LICENSE.
"""Writes docs/bench-sheet.md: one sheet to print and fill in at the bench.

    python tools/bench_sheet.py

The caliper rows come from the table of bought parts in cad/design.py.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "cad"))

import design  # noqa: E402

BLANK = "&nbsp;" * 14


def main() -> None:
    rows = ["# Bench sheet", "",
            "To print and fill in at the bench, in this order. The reasons are on the pages named in each part. Written by `tools/bench_sheet.py`; "
            "the caliper rows follow the design.", "",
            "Date: ____________ &nbsp; Servo (colour, marking): ____________________ &nbsp; Controller: ____________ &nbsp; Sketch setting `ANGLE_SOURCE`: ____________", "",
            "## 1. Caliper", "",
            "The rows not yet measured. Afterwards the values go into the table in `cad/design.py`. ([Parts](parts.md), section 3)", "",
            "| What to measure | Name in `design.py` | Drawn as (mm) | Measured (mm) |", "| --- | --- | --- | --- |"]
    for name, (value, kind, what) in design.BOUGHT.items():
        if kind not in ("documented", "measured"):
            rows.append(f"| {what[0].upper() + what[1:]} | `{name}` | {value:g} | {BLANK} |")
    rows += [f"| Mass of sensor, adapter plate, screws and the moving part of the cable, together (g) | | 30 | {BLANK} |",
             f"| Shaft's axis to the sensor's chip, as mounted | `radius` | {design.CHOICE['radius']:g} | {BLANK} |", "",
             "## 2. Multimeter, before the encoder is connected", "",
             "([Controllers and voltages](controllers-and-voltages.md), section 10)", "",
             "| Check | Should be | Read |", "| --- | --- | --- |",
             f"| Controller's 3.3 V pin | 3.2 to 3.4 V | {BLANK} |",
             f"| Controller's 5 V pin | 4.75 to 5.25 V | {BLANK} |",
             f"| Mega D20 to the 5 V pin, board unpowered (ohms): is there a resistor on the board? | about 10 kΩ on a genuine Mega | {BLANK} |",
             f"| Encoder board: part at R1 | 0 Ω link: a 3.3 V board | {BLANK} |",
             f"| Sketch loaded, encoder not connected: SDA pin, SCL pin | not at 5 V | {BLANK} |",
             f"| Encoder connected: SDA and SCL at rest | the 3.3 V pin's voltage, within 0.1 V | {BLANK} |",
             f"| Servo supply, no load | 5 to 6 V | {BLANK} |",
             f"| Fuse fitted (A) | about 5 | {BLANK} |", "",
             "## 3. First line of the sketch", "",
             "([Firmware](firmware.md), section 7)", "",
             "| Item | Read |", "| --- | --- |",
             f"| `board=` | {BLANK} |", f"| `update_hz=` | {BLANK} |", f"| `magnet=` (ok, weak, strong, none, silent) | {BLANK} |",
             f"| `filter=` (3 expected) | {BLANK} |", f"| `agc=` at the gap as built | {BLANK} |", f"| Washers under the bracket's foot | {BLANK} |", f"| `agc=` after adjusting | {BLANK} |", "",
             "## 4. Pulse width per degree", "",
             "([First run](first-run.md), section 4)", "",
             "| Try | `slope` sent (µs per degree) | Angle between `to 30` and `to -30` (degrees) |", "| --- | --- | --- |",
             f"| 1 | 11.111 | {BLANK} |", f"| 2 | {BLANK} | {BLANK} |", f"| 3 | {BLANK} | {BLANK} |", "",
             "Slope kept: ____________ µs per degree", "",
             "## 5. Encoder against gravity", "",
             "Shaft level, accelerometer on the arm, 5 s at each angle. (`servoshaker.checks.against_gravity`)", "",
             "| `to` | Encoder counts (mean) | Accelerometer along the swing (g) | Along the arm (g) |", "| --- | --- | --- | --- |"]
    rows += [f"| {angle} | {BLANK} | {BLANK} | {BLANK} |" for angle in range(-40, 41, 10)]
    rows += ["", "## 6. The table of swings", "",
             "`python -m servoshaker run --port ____ --out runs/____ --slope ____`, then `report runs/____ --plot runs/____/response.svg`.", "",
             "| | |", "| --- | --- |",
             f"| Folder of the run | {BLANK} |", f"| Arm (length, sensor on it) | {BLANK} |", f"| Shaft upright or level | {BLANK} |",
             f"| `late=` after the run | {BLANK} |", f"| Lag at ±5°, 5 Hz with `filter 0`, then with `filter 3` (ms) | {BLANK} |", f"| Swings refused or cut short | {BLANK} |", f"| Readings missed | {BLANK} |",
             f"| Anything heard or seen (buzz, heat, a loose screw) | {BLANK} |", ""]
    (ROOT / "docs" / "bench-sheet.md").write_text("\n".join(rows), encoding="utf-8")
    print("wrote docs/bench-sheet.md")


if __name__ == "__main__":
    main()
