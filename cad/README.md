# Printed parts

First layout of the shaker's mechanical parts. Nothing has been printed, and most dimensions of the bought parts are placeholders: see [MEASURE.md](MEASURE.md).

| Part | Spec | What it is |
| --- | --- | --- |
| Stand | `specs/stand.json` | A table the servo hangs through, on two legs with feet for bolts or clamps. Laid on its long side, the shaft is horizontal. Printed upside down, no supports |
| Arm, 100 mm | `specs/boom_100.json` | A 20 × 6 mm bar bolted on the horn, wide side along the swing, with a pad for a sensor board at 100 mm and a boss over the shaft that holds the encoder's magnet |
| Arm, 50 mm | `specs/boom_050.json` | The same with the pad at 50 mm, for the top of the frequency range |
| Encoder bracket | `specs/encoder_bracket.json` | A post behind the servo with an arm over the shaft; the AS5600 board hangs under it, chip down, 1.5 mm above the magnet. Printed on its side, no supports |
| Servo, encoder board | `specs/servo_stub.json`, `specs/board_stub.json` | Plain blocks standing in for the bought parts, to check clearances |
| Assemblies | `specs/shaker_100.asm.json`, `specs/shaker_050.asm.json` | Where each part sits; checked for interference |

`drafts/` holds a picture and the volumes of each part and assembly.

## How these are made

`design.py` holds every dimension in one table and writes the specs, in the partspec format of [sw-claude-kit](https://github.com/ticohannan/sw-claude-kit), which previews them with build123d and can build them as native SolidWorks parts. To change a dimension, change it in `design.py` and run:

```
python cad/design.py
cd <sw-claude-kit>
python -m partspec preview <this repo>/cad/specs/stand.json
python -m partspec asm <this repo>/cad/specs/shaker_100.asm.json
```

## Choices so far

- **Arm section.** 20 × 6 mm printed solid in PLA bends first at about 165 Hz at 100 mm and 480 Hz at 50 mm with a 30 g sensor (*calculated* with `servoshaker.boom`, stiffness *assumed*), against the 100 Hz wanted for a 10 Hz swing.
- **Magnet over a steel screw.** The horn's centre screw sits under the magnet. The boss leaves 5 mm of plastic between the screw's head and the magnet (*assumed* enough; the encoder's status register says whether the field is in range).
- **Gap.** 1.5 mm from magnet to chip, inside the AS5600's 0.5 to 3 mm; set with washers under the bracket's foot.
- **Sweep.** The arm reaches 12 mm behind the shaft and the bracket's post starts 42 mm behind it, so the arm clears the post at any angle.
- **Fasteners.** M3 through the servo's tabs and the bracket's foot into nuts under the plate; M3 into the horn; M2.5 for the boards; M6 through the feet.
