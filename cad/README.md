# Printed parts

First layout of the shaker's mechanical parts. Nothing has been printed, and most dimensions of the bought parts are placeholders: see [MEASURE.md](MEASURE.md).

| Part | Spec | What it is |
| --- | --- | --- |
| Stand | `specs/stand.json` | A table the servo hangs through, on two legs with feet for bolts or clamps. Laid on its long side, the shaft is horizontal. Printed on its long side, supports inside the servo's opening |
| Arm, 100 mm | `specs/boom_100.json` | A 20 × 10 mm bar bolted on the horn, wide side along the swing, with a boss over the shaft that holds the encoder's magnet and, at its tip, a 32 mm pad with a 3 × 3 grid of M3 holes at 10 mm, its middle hole 100 mm from the shaft |
| Adapter plates | `specs/adapter_iis3dwb.json`, `adapter_adxl375.json`, `adapter_lsm6dsv16x.json` | 6 or 8 mm plates held on the tip's grid by sunk M3 screws; each carries one sensor board on screws into nuts held under the plate |
| Arm, 50 mm | `specs/boom_050.json` | The same with the grid's middle at 50 mm, for the top of the frequency range |
| Encoder bracket | `specs/encoder_bracket.json` | A post behind the servo with an arm over the shaft; the AS5600 board hangs under it on four M3 screws and spacers, chip down, 0.8 mm above the magnet. Printed on its back, no supports |
| Board spacer | `specs/board_spacer.json` | Four 3 mm tubes between the board and the bracket: room for the solder joints and wires on the board's back. M3 nuts or washers do the same |
| Servo, encoder board | `specs/servo_stub.json`, `specs/board_stub.json` | Plain blocks standing in for the bought parts, to check clearances |
| Assemblies | `specs/shaker_100.asm.json`, `specs/shaker_050.asm.json` | Where each part sits; checked for interference |

`drafts/` holds a picture and the volumes of each part and assembly. `python cad/mesh.py <sw-claude-kit>` writes the meshes for the 3D view in `docs/viewer/`.

## After every change to the design

```
python tools/build_docs.py <sw-claude-kit>
```

That writes the specs and `MEASURE.md` again, a 3D view of every part and assembly for the site (`docs/viewer/parts/`), the [arm analysis](../docs/arm-analysis.md) with its plots, and the Python reference, and records what they were made from. The repository's tests fail while the design and those pages disagree. To propose another arm, add a row to `ARM_VARIANTS` in `design.py`; to add a part, write its function there and add it to `main()`.

## Finite-element studies

`sim/<study>/study.json` is a study in the kit's format; `summary.json` beside it is what a run gave, and the [arm analysis](../docs/arm-analysis.md) prints it. To run one again after the arm has changed (needs Gmsh and CalculiX):

```
cd <sw-claude-kit>
python -m swbridge.ccxrun <this repo>/cad/sim/arm_100_blocked/study.json --no-reuse
python <this repo>/tools/build_docs.py <sw-claude-kit>
```

The page says so when a study is older than its part.

## How these are made

`design.py` holds every dimension in one table and writes the specs, in the partspec format of [sw-claude-kit](https://github.com/ticohannan/sw-claude-kit), which previews them with build123d and can build them as native SolidWorks parts. To change a dimension, change it in `design.py` and run:

```
python cad/design.py
cd <sw-claude-kit>
python -m partspec preview <this repo>/cad/specs/stand.json
python -m partspec asm <this repo>/cad/specs/shaker_100.asm.json
```

## Choices so far

- **Sensors go on adapter plates.** No sensor bolts to the arm itself. Each kind of sensor gets its own plate that picks up the tip's grid, so the arm is printed once. A new plate is a copy of `adapter_plate` in `design.py` with the four grid holes kept and the rest changed; keep the sensor's chip over the grid's middle hole, which is where the radius is measured to. The plate and its screws add to the mass at the tip: weigh sensor, plate and screws together for `servoshaker.boom`.

- **Arm section.** 20 × 10 mm printed solid in PLA bends first at about 206 Hz at 100 mm and 608 Hz at 50 mm with a 30 g sensor, against the 100 Hz wanted for a 10 Hz swing. The 10 mm, up from a first 6 mm, is for a blocked arm with the servo at stall and for a push on the tip (*calculated*, material values *assumed*: [arm analysis](../docs/arm-analysis.md)).
- **Magnet over a steel screw.** The horn's centre screw sits under the magnet, with about 10 mm of plastic between its head and the magnet (*calculated* from the drawing; *assumed* enough: the encoder's status register says whether the field is in range). The four steel screws that hold the encoder board are about 11 mm from the axis and do not turn with the magnet; nylon or brass screws there take that doubt away.
- **Gap.** 0.8 mm from magnet to chip with no washers under the bracket's foot; each washer adds to it. The magnet that came with the module is small (4 × 1.6 mm), so the gap starts at its least.
- **Centring.** The encoder wants the magnet's axis within 0.25 mm of the chip's centre (*documented*). Two things set it. The magnet must turn on the shaft's axis and not circle it: a round recess under the arm's hub, 0.3 mm wider than the horn's 19.84 mm disc, lets the horn centre the arm; the four screws alone, in clearance holes, would leave about 0.3 mm of play. Then the chip must sit over that axis: the bracket's four holes are 4 mm for M3 screws, and a 3 mm sight hole sits on the axis: slide the board until the chip is over the shaft, then tighten.
- **The magnet's kind.** It must be magnetised across its diameter, not through its faces. Two such discs pull together edge to edge and lie side by side; discs magnetised through their faces stack. The firmware's first line (`magnet=ok`, `weak`, `strong` or `none`) tells the field's strength, not its direction: turn the arm by hand and watch the angle follow.
- **Board holes.** 15.63 mm apart and 4.19 mm across (*measured*). The bracket's 4 mm holes and M3 screws leave about a millimetre of slide each way.
- **Sweep.** The arm reaches 12 mm behind the shaft and the bracket's post starts 42 mm behind it, so the arm clears the post at any angle.
- **Fasteners.** M3 through the servo's tabs and the bracket's foot into nuts under the plate; M3 into the horn; M3 through adapter plate and grid into nuts under the arm; M2.5 for the boards; M6 through the feet.
