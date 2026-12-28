# Measurements of the bought parts

The caliper readings the printed parts are drawn from, as taken, with what each one gives. A caliper measures from one edge to another, not from the middle of a hole or from an axis, so every reading here is between two edges or across one hole, and the centre distances follow by subtraction.

*Measured*: Tico, digital caliper, 2026-12-28, on a blue DS3235SG servo with its 25-tooth metal horn pressed on and its centre screw fitted, and on an HW-993 AS5600 module with the magnet supplied with it.

![Where each reading is taken: A to F on the servo from the side, G to K on the horn from above, L and M on the encoder board, N and P on the magnet](img/caliper_map.svg)

| | From edge to edge | Reading (mm) | Gives | Value (mm) |
| --- | --- | --- | --- | --- |
| A | End of one mounting tab to the end of the other | 54.52 | Length over the tabs | 54.52 |
| B | A tab's top and bottom faces | 3.17 | Tab thickness | 3.17 |
| C | Bottom of the case to the top face of a tab | 28.30 | Case below the tabs' underside: C − B | 25.13 |
| D | Bottom of the case to the top face of the horn | 45.03 | Horn's top above the tabs' underside: D − C + B | 19.90 |
| E | Bottom of the case to the top of the horn screw's head | 46.62 | Screw head above the horn: E − D | 1.59 |
| F | End of the tab farther from the shaft to the far edge of the horn | 47.31 | Shaft's axis from that tab end: F − G/2 = 37.39; from the tabs' middle: 37.39 − A/2 | 10.13 |
| G | Across the horn | 19.84 | Horn's outside diameter | 19.84 |
| H | Outside edge to outside edge of two opposite horn holes | 16.67 | Circle the four holes lie on: H − J | 14.11 |
| J | Across one horn hole | 2.56 | An M3 thread's hole; an M3 screw goes in | 2.56 |
| K | Across the horn screw's head | 4.96 | Its recess in the arm | 4.96 |
| L | Outside edge to outside edge of two neighbouring board holes | 19.82 | Hole spacing: L − M | 15.63 |
| M | Across one board hole | 4.19 | Hole size | 4.19 |
| N | Across the magnet | 3.97 | Magnet's diameter | 3.97 |
| P | The magnet's thickness | 1.60 | Magnet's thickness | 1.60 |

Seen, not measured: the horn has four threaded holes; the encoder board has a part marked 0 at R1 ([photo](angle-sensing.md)).

## Not measured

| Size | Value used | From |
| --- | --- | --- |
| Servo's body | 40 × 20 mm | *documented*: DS3235 data sheet |
| Holes in the servo's tabs | 49.5 × 10 mm apart | *documented*: seller's listing |
| Encoder board's outline | 23.2 × 22.7 mm | *documented*: seller's photo. Tico's photo of the board would put the holes nearer 16.1 mm apart if the board is 23.2 mm wide; the bracket's oversize holes cover both |
| Encoder board's thickness | 1.6 mm | *assumed* |
| Top of the servo's case above the tabs' underside | 11 mm | *assumed*; only the drawing of the servo uses it |
| Thickness of the horn | not known | The arm's screws reach 4 mm into it |

## The sensor boards for the arm's tip

Not measured: taken from their makers' drawings and files.

| Board | Size (mm) | Mounting holes | From |
| --- | --- | --- | --- |
| IIS3DWB vibration sensor on ST's STEVAL-MKI208V1K board | 24.5 × 24.5 | Four, 20.4 mm apart both ways, drilled 2 mm for M2 | *documented*: answers by ST staff on ST's community forum (2020-09-16), from the board's Gerber files; the data brief gives no sizes. A later answer there says 25 ± 0.5 mm for the outline |
| ADXL375 on Adafruit's board 5374 | 25.4 × 17.78 | Four, 20.32 × 12.7 mm apart, 2.5 mm | *documented*: Adafruit's Eagle board file for the product |
| LSM6DSV16X on SparkFun's Micro 6DoF board (SEN-21336) | 19.05 × 7.62 | One, 2.54 mm from a short edge on the centre line; its diameter *assumed* 3.3 mm | *documented*: SparkFun's board outline drawing |

All of these are in the table of `cad/design.py`, each with its label, and [`cad/MEASURE.md`](https://github.com/ticohannan/open-servo-shaker/blob/main/cad/MEASURE.md) is written from that table.
