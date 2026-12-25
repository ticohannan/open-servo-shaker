# State of the project

What exists, how far each piece has been taken, and what is still open. As of the latest change to this page: **nothing has run on hardware.**

## 1. What has been done to each piece

| Piece | Written | Tested without hardware | Run on hardware |
| --- | --- | --- | --- |
| Formulas and expected readings (`kinematics`) | Yes | Against hand calculation | No |
| Checks (`checks`, `fit`, `track`) | Yes | Against made-up swings with known gain, lag and clock offset | No |
| Bench runner (`bench`, `python -m servoshaker`) | Yes | Against a stand-in for the controller's port | No |
| Arm stiffness estimates (`boom`) and the [arm analysis](arm-analysis.md) | Yes | Against beam formulas | No |
| Firmware: commands, limits, the sine | Yes | The board-independent part on a PC | No |
| Firmware: pulse, timers, pins | Yes | Compiles for Mega, Uno and Teensy 4.1 | No |
| Firmware: encoder over two ordinary pins | Yes | Compiles for Mega and Uno; its bus code run on a PC against a made-up chip | No |
| Arm at the horn's holes, blocked and pushed | Yes | Finite elements, CalculiX: [arm analysis](arm-analysis.md), section 8 | No |
| Files to print (`cad/print/`) | Yes | From sizes that are partly assumed: not to be printed yet | No |
| Printed parts | Drawn | Assemblies checked for interference | Not printed |
| Wiring | Drawn | | Not built |
| Encoder mounting | Drawn around the seller's photo of the board | | Board not yet in hand |

## 2. Numbers still assumed

These carry the design and have not been measured on this rig:

| Number | Present value | How it will be settled |
| --- | --- | --- |
| How the servo follows above a few hertz | Unknown; top of the range taken as about 10 Hz at ±3° to ±5° | The gain and lag table of the first run |
| Pulse width per degree | 11.11 µs (data sheet); 10.26 to 10.36 µs measured on other hardware | [First run](first-run.md), step 4 |
| The controller's clock error | Unknown | Against a second clock over a long swing |
| Most sizes of the servo, horn and magnet | [Parts](parts.md), section 3 | Caliper |
| Encoder board's hole spacing | 16.2 mm, from a photo | Caliper |
| Arm's bending frequency | 206 Hz at 100 mm along the swing, 103 Hz along the shaft, from handbook stiffness for printed PLA | A tap test with the sensor mounted |
| Time for an encoder reading over two ordinary pins | About 1 ms | The `late` count; an oscilloscope if one is at hand |
| That a 3.3 V high is read reliably on those pins | Inside the data-sheet limits with 0.3 V to spare | Count of −1 readings over a long run |
| Encoder's error over a few degrees | Unknown; ±1° over a full turn by its sheet | Against gravity and against the camera |
| Margin on the servo's speed | 65 % of no-load | The same table |

## 3. Open questions

1. Is the blue or the red servo the better mover at small swings? Their dead bands differ.
2. Does a Teensy's 3.3 V signal drive this servo reliably, or is the buffer needed?
3. How much of the 1.6 to 1.8° of play measured elsewhere is in the servo itself, and how much in the horn?
4. Does the horn's steel screw under the magnet disturb the encoder?
5. Is a longer arm for the low end worth a third print, or does the tilt test cover it?
6. The finite-element check of the arm holds it rigidly at the hole walls. How do real screws and a printed part's layers change the picture?
7. The encoder's filter is set to its shortest, about 0.3 ms. What is its real delay for a sine at each setting? The same swing with `filter 0` and `filter 3` gives the difference.

## 4. What comes next

1. Measure the bought parts; print the stand, one arm, the bracket and a plate.
2. The [first run](first-run.md), in its order.
3. Replace the assumed numbers above with measured ones, on this site and in the code's defaults.
4. A first set of real plots: gain and lag against frequency, and one sensor checked end to end.
