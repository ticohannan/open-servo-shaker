# open-servo-shaker

A hobby servo swings an arm as a sine of chosen amplitude and frequency, so that a motion sensor on the arm gets a signal whose size follows from geometry. Code, part specs and data sheets: [github.com/ticohannan/open-servo-shaker](https://github.com/ticohannan/open-servo-shaker).

![The rig: stand, servo, arm with its sensor pad, and the encoder bracket over the shaft](shaker.png)

| Page | What it covers |
| --- | --- |
| [3D view](viewer/) | The rig, to turn, pull apart and swing |
| [Guide](guide.md) | Formulas, operating points, how to use the sketch and the checks |
| [Wiring](wiring.md) | Diagram, supply, fuse, switch, pins for each board |
| [Controllers and voltages](controllers-and-voltages.md) | Which controller goes with which encoder connection, which combinations to avoid, and why |
| [Measuring the shaft's angle](angle-sensing.md) | The options, what the firmware reads, the encoder board in hand |
| [First run](first-run.md) | The order of work for the first time with hardware |

![Wiring for an Arduino Mega 2560](wiring.svg)
