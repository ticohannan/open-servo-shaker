# open-servo-shaker

A hobby servo swings an arm as a sine of chosen amplitude and frequency, so that a motion sensor on the arm gets a signal whose size follows from geometry. It checks the scale, sign, axes and timing of accelerometers, gyroscopes and cameras at 0.2 to about 10 Hz, without a shaker table.

Code, part specs and data sheets: [github.com/ticohannan/open-servo-shaker](https://github.com/ticohannan/open-servo-shaker). Nothing has run on hardware yet: [state of the project](status.md).

![The rig: stand, servo, arm with its sensor pad, and the encoder bracket over the shaft](shaker.png)

## Understand it

| Page | What it covers |
| --- | --- |
| [Guide](guide.md) | The formulas, what one servo can do, how to use the sketch and the checks, what this does not show |
| [Design and reasons](design.md) | What it is for, the requirements, and why each part is the way it is, with the alternatives passed over |
| [State of the project](status.md) | What is written, tested and run; the numbers still assumed; open questions |

## Build it

| Page | What it covers |
| --- | --- |
| [3D view](viewer/) | The rig, to turn, pull apart and swing, with its wires and pin names and each sensor board at the tip |
| [Printing](printing.md) | One file with every part on one bed; printer, material, how each part lies, holes and screws |
| [Measurements](measurements.md) | The caliper readings the parts are drawn from, with a map of where each is taken |
| [Parts and assembly](parts.md) | What to buy, what to print (each part to turn in 3D), what to measure first, the order of assembly |
| [The arm: stiffness, deflection, stress](arm-analysis.md) | Plots and tables for every arm drawn and proposed, by material, length and load case |
| [Wiring](wiring.md) | Diagram, supply, fuse, switch, pins for each board |
| [Controllers and voltages](controllers-and-voltages.md) | Which controller goes with which encoder connection, which combinations to avoid, and why |
| [Measuring the shaft's angle](angle-sensing.md) | The options, what the firmware reads, the encoder board in hand |
| [AS5600 notes](as5600-notes.md) | What this project takes from the encoder chip's data sheet: pins, limits, registers, timing, magnet |

## Run it

| Page | What it covers |
| --- | --- |
| [First run](first-run.md) | The order of work for the first time with hardware |
| [Bench sheet](bench-sheet.md) | One sheet to print and fill in: caliper, multimeter, first readings |
| [Results](results.md) | Empty until the first run; what will go there |
| [Firmware](firmware.md) | Where the pulse comes from, what happens each period, what it prints and refuses |
| [Software](software.md) | The Python package, by task |
| [Python reference](reference.md) | Every function, with its arguments |
| [When something is wrong](troubleshooting.md) | What each fault should look like, and where to look |

![Wiring for an Arduino Mega 2560](wiring.svg)
