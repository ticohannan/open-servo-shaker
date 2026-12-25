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
| Encoder board | AS5600 module with its magnet | A 3.3 V board. The magnet must be magnetised across its diameter; the ones sold with the module are |
| Servo supply | 5 to 6 V, 3 A or more | Its own supply, not the controller's |
| Fuse and holder | About 5 A, inline | In the servo's positive lead |
| Switch | Rated for the fuse | In the servo's positive lead, within reach |
| Capacitor | 1000 µF, 10 V or more | Across the servo's power and ground, near the servo |
| Level shifter | Two-channel, for I2C | Only for the hardware I2C pins of a Mega or Uno; not needed on D22 and D23 |
| Buffer | 74AHCT125, through-hole | Only with a Teensy, for a 5 V servo signal |
| Sync LED and resistor | Any LED, about 1 kΩ | Only with a Teensy; a Mega uses its on-board LED |
| Screws | M3: servo tabs, bracket foot, horn, adapter plate, encoder board. M2.5: sensor board. M6 or clamps: feet | Lengths to be set once the parts are measured |
| Nuts and washers | M3 nuts; M3 washers to set the encoder's gap | |

## 2. Printed parts

Each view turns with a drag and zooms with the wheel or a pinch. They are made from the part specs each time the design changes.

### Stand

<iframe src="viewer/?part=stand&embed=1" title="3D view of the part: Stand" loading="lazy" style="width:100%;height:340px;border:1px solid #cfd6dd;border-radius:6px"></iframe>

A table the servo hangs through by its tabs, on two legs with feet for bolts or clamps. On its long side, the shaft lies level. Printing: upside down, no supports. [The view on its own page](viewer/?part=stand) · [spec](https://github.com/ticohannan/open-servo-shaker/blob/main/cad/specs/stand.json) · [flat picture](img/stand.png)

### Arm, 100 mm

<iframe src="viewer/?part=boom_100&embed=1" title="3D view of the part: Arm, 100 mm" loading="lazy" style="width:100%;height:340px;border:1px solid #cfd6dd;border-radius:6px"></iframe>

A 20 × 10 mm bar bolted on the horn, wide side along the swing. A boss over the shaft holds the magnet. The tip is a 32 mm pad with a 3 × 3 grid of M3 holes at 10 mm; the grid's middle hole is 100 mm from the shaft. How stiff and strong it is: [arm analysis](arm-analysis.md). Printing: flat, solid infill. [The view on its own page](viewer/?part=boom_100) · [spec](https://github.com/ticohannan/open-servo-shaker/blob/main/cad/specs/boom_100.json) · [flat picture](img/boom_100.png)

### Arm, 50 mm

<iframe src="viewer/?part=boom_050&embed=1" title="3D view of the part: Arm, 50 mm" loading="lazy" style="width:100%;height:340px;border:1px solid #cfd6dd;border-radius:6px"></iframe>

The same with the grid's middle at 50 mm, for the top of the frequency range. Printing: flat, solid infill. [The view on its own page](viewer/?part=boom_050) · [spec](https://github.com/ticohannan/open-servo-shaker/blob/main/cad/specs/boom_050.json) · [flat picture](img/boom_050.png)

### Encoder bracket

<iframe src="viewer/?part=encoder_bracket&embed=1" title="3D view of the part: Encoder bracket" loading="lazy" style="width:100%;height:340px;border:1px solid #cfd6dd;border-radius:6px"></iframe>

A post behind the servo with an arm over the shaft. The encoder board hangs under it, chip down, on four M3 screws. Printing: on its side, no supports. [The view on its own page](viewer/?part=encoder_bracket) · [spec](https://github.com/ticohannan/open-servo-shaker/blob/main/cad/specs/encoder_bracket.json) · [flat picture](img/encoder_bracket.png)

### Board spacer, four

<iframe src="viewer/?part=board_spacer&embed=1" title="3D view of the part: Board spacer, four" loading="lazy" style="width:100%;height:340px;border:1px solid #cfd6dd;border-radius:6px"></iframe>

3 mm tubes between the encoder board and the bracket: room for solder joints and wires on the board's back. M3 nuts do the same. Printing: flat. [The view on its own page](viewer/?part=board_spacer) · [spec](https://github.com/ticohannan/open-servo-shaker/blob/main/cad/specs/board_spacer.json) · [flat picture](img/board_spacer.png)

### Adapter plate, 1 inch board

<iframe src="viewer/?part=adapter_plate_1in&embed=1" title="3D view of the part: Adapter plate, 1 inch board" loading="lazy" style="width:100%;height:340px;border:1px solid #cfd6dd;border-radius:6px"></iframe>

A 3 mm plate that bolts to four holes of the tip's grid and carries a 1 × 1 inch sensor board on four M2.5 holes. One per kind of sensor. Printing: flat. [The view on its own page](viewer/?part=adapter_plate_1in) · [spec](https://github.com/ticohannan/open-servo-shaker/blob/main/cad/specs/adapter_plate_1in.json) · [flat picture](img/adapter_plate_1in.png)

### Both rigs

[With the 100 mm arm](viewer/?part=shaker_100) · [with the 50 mm arm](viewer/?part=shaker_050): the whole rig, to turn, pull apart, swing and lay on its side.

Files to print, an STL and a STEP of each part, are in [`cad/print/`](https://github.com/ticohannan/open-servo-shaker/tree/main/cad/print). They follow the present sizes, which are partly guessed: measure first (section 3).

The parts are written as dimensioned specs: every size comes from one table in [`cad/design.py`](https://github.com/ticohannan/open-servo-shaker/blob/main/cad/design.py), which writes the specs in [`cad/specs/`](https://github.com/ticohannan/open-servo-shaker/tree/main/cad/specs). Change a size in the table, run the script, and every part and both assemblies follow. How they are previewed and built: [`cad/README.md`](https://github.com/ticohannan/open-servo-shaker/blob/main/cad/README.md).

## 3. Measure before printing

The stand, arms and bracket are drawn around sizes that are partly guessed. Measure these with a caliper and put them in the table in `cad/design.py`; the full list with present values is [`cad/MEASURE.md`](https://github.com/ticohannan/open-servo-shaker/blob/main/cad/MEASURE.md).

| Measure | Why it matters | Present value |
| --- | --- | --- |
| Shaft axis from the middle of the servo body's length | Puts the shaft under the encoder | 10 mm, *assumed* |
| Underside of the mounting tabs to the top face of the horn | Sets the height of the arm, the magnet and the whole bracket | 18 mm, *assumed* |
| Length over both tabs; tab thickness | The opening and the seats in the stand | 54.5 mm, 2.5 mm, *assumed* |
| Horn: outside diameter, circle of its threaded holes, head of its centre screw | The arm's bolt pattern and the recess under the magnet | 20 mm, 14 mm, 5.7 × 3.0 mm, *assumed* |
| Magnet: diameter and thickness | Its pocket in the arm's boss | 6 × 2.5 mm, *assumed* |
| Encoder board: size, hole spacing, hole size, thickness | The bracket's holes | 23.2 × 22.7 mm (*documented*, seller's photo); 16.2 mm and 3.6 mm (*calculated* from it); 1.6 mm (*assumed*) |
| Sensor board: hole spacing | Its adapter plate | 20.32 mm square, *assumed* |
| Mounting holes of the servo's tabs | The stand's four holes | 49.5 × 10 mm, *documented*, seller's listing |

Heights above the stand's top face that follow from the present values (*calculated*): underside of the arm 18 mm, top of the magnet 33 mm, face of the chip 34.5 mm, back of the encoder board 37.85 mm, underside of the bracket's arm 40.85 mm.

## 4. Choices in the layout

- **Magnet over a steel screw.** The horn's centre screw sits under the magnet. The boss leaves 5 mm of plastic between them (*assumed* enough; a magnet reading too weak or too strong shows as a jumpy or stuck angle).
- **Gap.** 1.5 mm from magnet to chip, inside the encoder's 0.5 to 3 mm (*documented*). Set with washers under the bracket's foot.
- **Centring.** The encoder wants the magnet's axis within 0.25 mm of the chip's centre (*documented*). The bracket's four holes are 4 mm for M3 screws, and a 3 mm sight hole sits on the axis: slide the board until the chip is over the shaft, then tighten.
- **Wires leave sideways.** The encoder board hangs chip-down, so its pads are soldered from the back and the wires run out between the spacers. Pin headers pointing down would be in the arm's path.
- **Sweep.** The arm reaches 12 mm behind the shaft and the bracket's post starts 42 mm behind it, so the arm clears the post at any angle.
- **Radius.** r in every formula is from the shaft's axis to the sensor's chip. The adapter plate puts the chip over the grid's middle hole; measure it anyway.

## 5. Order of assembly

1. Servo into the stand from above, tabs on the plate, four M3 screws into nuts underneath. Lead towards the side away from the bracket's post.
2. Wire the servo and the controller ([wiring](wiring.md)) and send `center`. With the servo holding its centre, press the horn on so that one pair of its holes lies along the stand, and fit its centre screw.
3. Magnet into the arm's boss, flat and centred. A drop of glue if it is loose.
4. Arm onto the horn with M3 screws into the horn's threaded holes, tip away from the post.
5. Solder the encoder board's wires (VCC, GND, SDA, SCL, and a link from DIR to GND) on its back. Do the multimeter checks of [controllers-and-voltages.md](controllers-and-voltages.md), section 10, before connecting it.
6. Board under the bracket's arm, chip down: four M3 screws from above through the bracket, a spacer on each, through the board, nuts below. Leave them loose.
7. Bracket's foot onto the stand behind the servo with two M3 screws, washers under it as needed for the gap.
8. Look down the sight hole, slide the board until the chip is over the shaft's axis, tighten.
9. Sensor on its adapter plate, plate on the tip's grid. Weigh sensor, plate, screws and the moving part of the cable together: that mass goes into `servoshaker.boom`.
10. Fix the cable to the arm near the shaft, so that it bends in one place and does not tug at the tip.
11. Bolt or clamp the stand down. A stand that rocks adds its own motion to every reading.

Then: [first run](first-run.md).
