# Printing the parts

One file holds every printed part, as many of each as one rig needs, each lying the way it prints: [`cad/print/open-servo-shaker_plate.3mf`](https://github.com/ticohannan/open-servo-shaker/blob/main/cad/print/open-servo-shaker_plate.3mf), in millimetres. The same parts one by one, as STL and STEP, are beside it. All are written from the part specs each time the design changes. Nothing has been printed yet: what follows is the plan, to be corrected by the first print.

## 1. Printer and material

| | Used here | Label |
| --- | --- | --- |
| Printer | Bambu Lab X2D, 0.4 mm nozzle | The lab's printer |
| Bed the plate is laid out for | 235 × 256 mm, 256 mm high: the smaller of that printer's two heads | *documented*: reviews of the printer |
| Material | PLA | Choice: stiff, easy, and what the [arm analysis](arm-analysis.md) assumes |
| Layers | 0.2 mm | Choice |
| Walls | 3 or more | Choice |
| Infill | Arms and adapter plates solid (100 %); stand and bracket 30 % or more | The arm analysis takes a solid bar |
| Supports | On, for the stand only (inside the servo's opening) | Section 2 |
| Hole compensation in the slicer | Off; the holes are drawn oversize instead (section 3) | Choice |

Any printer with a bed of 235 × 180 mm or more takes the same plate; a smaller one takes the parts one by one.

## 2. How each part lies

| Part | Copies | Lies on | Supports | Why |
| --- | --- | --- | --- | --- |
| Stand | 1 | Its long side | Inside the servo's opening: a 41 mm span, 6 mm deep | On its side the stand is one profile from bottom to top. Upright, the top plate would bridge 100 mm between the legs; upside down, the feet would hang in the air |
| Encoder bracket | 1 | Its back (the face away from the servo) | None | Foot and post share that face; the arm that carries the board rises straight up |
| Arm, 100 mm | 1 | Flat, magnet's boss up | None | Its lines run along the arm, the strong way. The recess for the horn is on the bed side: its roof is a 20 mm bridge, 1.2 mm up. If the roof sags, scrape it flat, so the arm sits square on the horn |
| Arm, 50 mm | 1 | Flat, boss up | None | |
| Adapter plates, three | 1 each | Flat, counterbores up | None | Nut pockets open onto the bed |
| Board spacer | 4 | Flat | None | |

Earlier pages of this project said the stand prints upside down and the bracket on its side, both without supports. Neither holds, and the table above replaces them.

The bracket's arm is printed across its layers, the weak way. The encoder board weighs a few grams, so it carries nothing; a knock from the side can snap it. If that happens, print it again or print it upside down with supports under the foot's two wings.

## 3. Holes

Printed holes come out small, by 0.1 to 0.5 mm on this kind of printer, and holes with a level axis less round than upright ones (*assumed* from published figures; no test piece has been measured for this project). The parts allow for it:

| Hole | Drawn | For |
| --- | --- | --- |
| M3 clearance | 3.6 mm | M3 screws: servo tabs, bracket foot, horn, tip grid, adapter plates |
| M2 clearance | 2.6 mm | M2 screws through a sensor board into its plate |
| M3 head counterbore | 6.5 mm across | Socket-head screws sunk into the arm and the plates |
| Nut pockets | 5.8 and 4.4 mm across flats | M3 and M2 nuts (5.5 and 4.0 mm) |
| Encoder board holes in the bracket | 4.0 mm | M3 screws with room to slide the board |
| Magnet's pocket | 4.27 mm | The 3.97 mm magnet |

If a screw will not pass, run a drill bit through by hand: 9/64 in (3.6 mm) for M3, 3/32 in (2.4 mm) for M2. If the magnet is loose, a drop of glue; if it will not go in, scrape the pocket's rim.

## 4. Screws

Only M2 and M3 socket-head screws with nuts are needed, in common lengths. Nothing threads into plastic.

| Joint | Screws | Notes |
| --- | --- | --- |
| Servo's tabs to the stand | 4 × M3 × 12, nuts | From above; nuts under the stand's top |
| Arm to the horn | 4 × M3 × 8 | Into the horn's own threads. The arm's underside has a round recess 1.2 mm deep that fits over the horn's disc and centres the arm on the shaft; press the arm down onto the horn before the screws go in. The heads sit 4.8 mm deep in the arm, so the screws reach 4 mm into the horn. The horn's holes sit at 45° to the arm |
| Encoder bracket to the stand | 2 × M3 × 16, nuts | Washers under the foot set the magnet's gap |
| Encoder board to the bracket | 4 × M3 × 16, nuts | **From below**, heads under the board, a spacer on each between board and bracket, nuts on top of the bracket. Heads below keep clear of the arm; screw ends pointing down would not |
| Adapter plate to the arm's tip | 4 × M3 × 16 for the IIS3DWB plate, 2 for the others; nuts | Heads sunk in the plate, nuts under the arm |
| IIS3DWB board to its plate | 4 × M2 × 6, nuts | Nuts in the pockets under the plate, put in before the plate goes on the arm |
| ADXL375 board to its plate | 4 × M2 × 6, nuts | M2 screws in the board's 2.5 mm holes |
| LSM6DSV16X board to its plate | 1 × M3 × 8, nut | The board lies in a recess that keeps it from turning. Its hole's size is *assumed*: try the screw first |
| Stand to the bench | 4 × M6, or clamps | |

## 5. After printing

1. Check each hole with its screw before assembling.
2. Drop the servo into the stand: if it does not go, the body's 40 × 20 mm and the tab holes' 49.5 × 10 mm were not measured and are the first to check ([measurements](measurements.md)).
3. Then [parts and assembly](parts.md), section 5.
