# Parts and assembly

What to buy, what to print, what to measure before printing, and the order to put it together. Nothing has been printed yet. Sizes of bought parts are marked with where they come from; those marked *assumed* are placeholders to be replaced by caliper readings.

![The rig assembled: stand, servo, arm, encoder bracket](img/shaker_100.png)

![The same, pulled apart](img/shaker_100_exploded.png)

A view to turn and pull apart: [3D view](viewer/).

## 1. Bought parts

| Part | What | Notes |
| --- | --- | --- |
| Servo | DS3235, 180° | A blue coreless DS3235SG matches the data sheet in the repository; a red DS3235MG draws more. Comes with a metal horn |
| Controller | Arduino Mega 2560 (or Uno), or Teensy 4.1 | [Controllers and voltages](controllers-and-voltages.md) |
| Encoder board | AS5600 module with its magnet (the one in hand is marked HW-993) | A 3.3 V board. The magnet must be magnetised across its diameter; the ones sold with the module are. [Photo and details](angle-sensing.md) |
| Servo supply | 5 to 6 V, 3 A or more | Its own supply, not the controller's |
| Fuse and holder | About 5 A, inline | In the servo's positive lead |
| Switch | Rated for the fuse | In the servo's positive lead, within reach |
| Capacitor | 1000 µF, 10 V or more | Across the servo's power and ground, near the servo |
| Level shifter | Two-channel, for I2C | Only for the hardware I2C pins of a Mega or Uno; not needed on D22 and D23 |
| Buffer | 74AHCT125, through-hole | Only with a Teensy, for a 5 V servo signal |
| Sync LED and resistor | Any LED, about 1 kΩ | Only with a Teensy; a Mega uses its on-board LED |
| Screws | M3 socket head × 8, × 12 and × 16; M2 socket head × 6; M6 or clamps for the feet | Which goes where: [printing](printing.md), section 4 |
| Nuts and washers | M3 and M2 nuts; M3 washers to set the encoder's gap | |

## 2. Printed parts

Each view turns with a drag and zooms with the wheel or a pinch. They are made from the part specs each time the design changes. All of them on one bed, ready to print: [printing](printing.md).

### Stand

<iframe src="viewer/?part=stand&embed=1" title="3D view of the part: Stand" loading="lazy" style="width:100%;height:340px;border:1px solid #cfd6dd;border-radius:6px"></iframe>

A table the servo hangs through by its tabs, on two legs with feet for bolts or clamps. On its long side, the shaft lies level. Printing: on its long side, with supports inside the servo's opening. [The view on its own page](viewer/?part=stand) · [spec](https://github.com/ticohannan/open-servo-shaker/blob/main/cad/specs/stand.json) · [flat picture](img/stand.png)

### Arm, 100 mm

<iframe src="viewer/?part=boom_100&embed=1" title="3D view of the part: Arm, 100 mm" loading="lazy" style="width:100%;height:340px;border:1px solid #cfd6dd;border-radius:6px"></iframe>

A 20 × 10 mm bar with a round hub that bolts on the horn with four sunk M3 screws, wide side along the swing. A boss over the shaft holds the magnet. The tip is a 32 mm pad with a 3 × 3 grid of M3 holes at 10 mm; the grid's middle hole is 100 mm from the shaft. How stiff and strong it is: [arm analysis](arm-analysis.md). Printing: flat, solid infill. [The view on its own page](viewer/?part=boom_100) · [spec](https://github.com/ticohannan/open-servo-shaker/blob/main/cad/specs/boom_100.json) · [flat picture](img/boom_100.png)

### Arm, 50 mm

<iframe src="viewer/?part=boom_050&embed=1" title="3D view of the part: Arm, 50 mm" loading="lazy" style="width:100%;height:340px;border:1px solid #cfd6dd;border-radius:6px"></iframe>

The same with the grid's middle at 50 mm, for the top of the frequency range. Printing: flat, solid infill. [The view on its own page](viewer/?part=boom_050) · [spec](https://github.com/ticohannan/open-servo-shaker/blob/main/cad/specs/boom_050.json) · [flat picture](img/boom_050.png)

### Encoder bracket

<iframe src="viewer/?part=encoder_bracket&embed=1" title="3D view of the part: Encoder bracket" loading="lazy" style="width:100%;height:340px;border:1px solid #cfd6dd;border-radius:6px"></iframe>

A post behind the servo with an arm over the shaft. The encoder board hangs under it, chip down, on four M3 screws. Printing: on its back, no supports. [The view on its own page](viewer/?part=encoder_bracket) · [spec](https://github.com/ticohannan/open-servo-shaker/blob/main/cad/specs/encoder_bracket.json) · [flat picture](img/encoder_bracket.png)

### Board spacer, four

<iframe src="viewer/?part=board_spacer&embed=1" title="3D view of the part: Board spacer, four" loading="lazy" style="width:100%;height:340px;border:1px solid #cfd6dd;border-radius:6px"></iframe>

3 mm tubes between the encoder board and the bracket: room for solder joints and wires on the board's back. M3 nuts do the same. Printing: flat. [The view on its own page](viewer/?part=board_spacer) · [spec](https://github.com/ticohannan/open-servo-shaker/blob/main/cad/specs/board_spacer.json) · [flat picture](img/board_spacer.png)

### Adapter plate, IIS3DWB board

<iframe src="viewer/?part=adapter_iis3dwb&embed=1" title="3D view of the part: Adapter plate, IIS3DWB board" loading="lazy" style="width:100%;height:340px;border:1px solid #cfd6dd;border-radius:6px"></iframe>

For the IIS3DWB vibration sensor on ST's STEVAL-MKI208V1K board: four M2 screws through the board's corner holes into nuts held under the plate. Four sunk M3 screws hold the plate on the tip's grid. The chip is at the board's middle, so it sits at the radius. Printing: flat, solid infill. [The view on its own page](viewer/?part=adapter_iis3dwb) · [spec](https://github.com/ticohannan/open-servo-shaker/blob/main/cad/specs/adapter_iis3dwb.json) · [flat picture](img/adapter_iis3dwb.png)

### Adapter plate, ADXL375 board

<iframe src="viewer/?part=adapter_adxl375&embed=1" title="3D view of the part: Adapter plate, ADXL375 board" loading="lazy" style="width:100%;height:340px;border:1px solid #cfd6dd;border-radius:6px"></iframe>

For the ADXL375 on Adafruit's board 5374, its long side across the arm: four M2 screws through its 2.5 mm holes. Two sunk M3 screws hold the plate. Printing: flat, solid infill. [The view on its own page](viewer/?part=adapter_adxl375) · [spec](https://github.com/ticohannan/open-servo-shaker/blob/main/cad/specs/adapter_adxl375.json) · [flat picture](img/adapter_adxl375.png)

### Adapter plate, LSM6DSV16X board

<iframe src="viewer/?part=adapter_lsm6dsv16x&embed=1" title="3D view of the part: Adapter plate, LSM6DSV16X board" loading="lazy" style="width:100%;height:340px;border:1px solid #cfd6dd;border-radius:6px"></iframe>

For the LSM6DSV16X on SparkFun's Micro 6DoF board, lying across the arm in a shallow recess that keeps it from turning, held by one M3 screw through its one hole. The chip is within half a millimetre of the plate's middle (*calculated* from the board's outline drawing). Printing: flat, solid infill. [The view on its own page](viewer/?part=adapter_lsm6dsv16x) · [spec](https://github.com/ticohannan/open-servo-shaker/blob/main/cad/specs/adapter_lsm6dsv16x.json) · [flat picture](img/adapter_lsm6dsv16x.png)

### Both rigs

[With the 100 mm arm](viewer/?part=shaker_100) · [with the 50 mm arm](viewer/?part=shaker_050): the whole rig, to turn, pull apart, swing and lay on its side.

Files to print, an STL and a STEP of each part, are in [`cad/print/`](https://github.com/ticohannan/open-servo-shaker/tree/main/cad/print). They follow the present sizes, which are partly guessed: measure first (section 3).

The parts are written as dimensioned specs: every size comes from one table in [`cad/design.py`](https://github.com/ticohannan/open-servo-shaker/blob/main/cad/design.py), which writes the specs in [`cad/specs/`](https://github.com/ticohannan/open-servo-shaker/tree/main/cad/specs). Change a size in the table, run the script, and every part and both assemblies follow. How they are previewed and built: [`cad/README.md`](https://github.com/ticohannan/open-servo-shaker/blob/main/cad/README.md).

## 3. Measured, and still to measure

The stand, arms and bracket are drawn around the sizes of the bought parts. Those of the servo, its horn, the magnet and the encoder board's holes were measured with a caliper on 2026-12-28, on a blue DS3235SG and an HW-993 encoder module (*measured*: Tico). Each is taken between two edges a caliper can reach; centre distances follow by subtraction. The readings as taken, with a map of where: [measurements](measurements.md). The table the parts are built from: [`cad/MEASURE.md`](https://github.com/ticohannan/open-servo-shaker/blob/main/cad/MEASURE.md).

| Size | Value | From |
| --- | --- | --- |
| Length over both mounting tabs | 54.52 mm | *measured* |
| Tab thickness | 3.17 mm | *measured* |
| Underside of the tabs to the bottom of the case | 25.13 mm | *measured*: 28.30 to the tab's top face, less the tab |
| Underside of the tabs to the top face of the horn | 19.90 mm | *measured*: 45.03 from the case's bottom, less 25.13 |
| Shaft's axis from the middle of the tabs' length | 10.13 mm | *measured*: 47.31 from a tab's end to the horn's far edge, less half the horn, less half of 54.52 |
| Horn's outside diameter | 19.84 mm | *measured* |
| Circle of the horn's four M3 threaded holes | 14.11 mm | *measured*: 16.67 over two opposite holes, less one hole's 2.56 |
| Head of the horn's centre screw | 4.96 mm across, 1.59 mm high | *measured* |
| Magnet | 3.97 mm across, 1.60 mm thick | *measured* |
| Encoder board's corner holes | 4.19 mm across, 15.63 mm apart | *measured*: 19.82 over two neighbouring holes, less one hole |
| Encoder board's size | 23.2 × 22.7 mm | *documented*: seller's photo; not measured |
| Servo's body; its tab holes | 40 × 20 mm; 49.5 × 10 mm | *documented*: data sheet; seller's listing; not measured |
| Encoder board's thickness; top of the servo's case above the tabs | 1.6 mm; 11 mm | *assumed* |
| Sensor boards for the tip | [Measurements](measurements.md) | *documented*: their makers' drawings; not measured |

Heights above the stand's top face that follow (*calculated*): underside of the arm 19.9 mm, top of the magnet 34.9 mm, face of the chip 35.7 mm, back of the encoder board 39.05 mm, underside of the bracket's arm 42.05 mm.

## 4. Choices in the layout

- **Magnet over a steel screw.** The horn's centre screw sits under the magnet, with about 10 mm of plastic between its head and the magnet (*calculated* from the drawing; *assumed* enough: a magnet reading too weak or too strong shows as a jumpy or stuck angle). The four steel screws that hold the encoder board are about 11 mm from the axis and do not turn with the magnet; nylon or brass screws there take that doubt away.
- **Gap.** 0.8 mm from magnet to chip with no washers under the bracket's foot, the least it can be: the magnet is small (4 × 1.6 mm), so it starts close, and each washer under the foot adds to it. The encoder's sheet gives 0.5 to 3 mm by the magnet (*documented*); the sketch's `magnet=` and `agc=` say when it is right.
- **Centring.** The encoder wants the magnet's axis within 0.25 mm of the chip's centre (*documented*). Two things set it. The magnet must turn on the shaft's axis and not circle it: a round recess under the arm's hub, 0.3 mm wider than the horn's 19.84 mm disc, lets the horn centre the arm; the four screws alone, in clearance holes, would leave about 0.3 mm of play. Then the chip must sit over that axis: the bracket's four holes are 4 mm for M3 screws, and a 3 mm sight hole sits on the axis: slide the board until the chip is over the shaft, then tighten.
- **The magnet's kind.** It must be magnetised across its diameter, not through its faces. Two such discs pull together edge to edge and lie side by side; discs magnetised through their faces stack. The firmware's first line (`magnet=ok`, `weak`, `strong` or `none`) tells the field's strength, not its direction: turn the arm by hand and watch the angle follow.
- **Wires leave sideways.** The encoder board hangs chip-down, so its pads are soldered from the back and the wires run out between the spacers. Pin headers pointing down would be in the arm's path.
- **Sweep.** The arm reaches 12 mm behind the shaft and the bracket's post starts 42 mm behind it, so the arm clears the post at any angle.
- **Radius.** r in every formula is from the shaft's axis to the sensor's chip. The adapter plate puts the chip over the grid's middle hole; measure it anyway.

## 5. Order of assembly

Which screw goes where: [printing](printing.md), section 4.

1. Servo into the stand from above, tabs on the plate, four M3 × 12 screws into nuts underneath. Lead towards the side away from the bracket's post.
2. Wire the servo and the controller ([wiring](wiring.md)) and send `center`. With the servo holding its centre, press the horn on so that its four holes sit at 45° to the line the arm will take (along the stand, away from the post), and fit its centre screw.
3. Magnet into the pocket in the arm's boss, flat. A drop of glue if it is loose.
4. Arm onto the horn: press the recess under its hub down over the horn's disc until the arm sits flat, which centres the magnet on the shaft. Then four M3 × 8 screws through the sunk holes of its hub into the horn's threads, tip away from the post. Snug, not hard: the threads are short.
5. Solder the encoder board's wires (VCC, GND, SDA, SCL, and a link from DIR to GND) on the side away from the chip. Do the multimeter checks of [controllers-and-voltages.md](controllers-and-voltages.md), section 10, before connecting it.
6. Board under the bracket's arm, chip down: four M3 × 16 screws from below through the board, a spacer on each, up through the bracket, nuts on top. Leave them loose.
7. Bracket's foot onto the stand behind the servo with two M3 × 16 screws and nuts, no washers under it to begin with.
8. Look down the sight hole, slide the board until the chip is over the shaft's axis, tighten. Turn the arm by hand through its travel: nothing may touch.
9. Sensor onto its adapter plate (nuts into the pockets under the plate first), plate onto the tip's grid with M3 × 16 screws, nuts under the arm. Weigh sensor, plate, screws and the moving part of the cable together: that mass goes into `servoshaker.boom`.
10. Fix the cable to the arm near the shaft, so that it bends in one place and does not tug at the tip.
11. Bolt or clamp the stand down. A stand that rocks adds its own motion to every reading.
12. Power up and read the sketch's first line: add washers under the bracket's foot until it says `magnet=ok` with `agc` near mid-range.

Then: [first run](first-run.md).
