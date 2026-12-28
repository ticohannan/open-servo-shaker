# open-servo-shaker

A hobby servo swings an arm as a sine of chosen amplitude and frequency, 0.1 to about 10 Hz. A motion sensor at a measured distance from the shaft then reads accelerations and rotation rates whose size follows from geometry, and a camera looking along the shaft sees the same swing. That is enough to check an accelerometer's or gyroscope's scale, sign, axes and timing, and a camera's tracking and delay, without a shaker table.

![The rig: a grey printed stand with the servo hanging through it, an amber arm on the servo's horn with a violet adapter plate at its tip, and a green bracket holding the angle sensor over the shaft](docs/shaker.png)

First layout, nothing printed yet: [parts](cad/README.md), [3D view](docs/viewer/index.html) (as a page: https://ticohannan.github.io/open-servo-shaker/viewer/), [wiring](docs/wiring.md).

It is not a vibration shaker: a servo does not reach the frequencies of machinery. See [what this does not show](docs/guide.md#6-what-this-does-not-show).

**State:** the Python package and the board-independent part of the firmware are tested on a PC, and the sketch compiles for the Mega 2560, the Uno and the Teensy 4.1 with each angle-sensor setting. It has not run on any board. Nothing has been built or measured yet.

## What is here

| Part | Where | What it does |
| --- | --- | --- |
| Firmware | `firmware/servo_shaker/` | One sketch for an Arduino Mega 2560 (or Uno) and a Teensy 4.1. Swings the servo with pulses 300 times a second in steps of 0.5 µs or finer, and prints the commanded angle and, with a sensor on the shaft, the measured one |
| Python package | `servoshaker/` | What a sensor on the arm should read; checks that set measurements beside that; the servo's gain and lag from the controller's log or from a video; the arm's angle frame by frame from a tag on it, against the command and after each move; first estimates of the arm's bending frequency. Takes plain arrays; needs only numpy |
| Guide | [docs/guide.md](docs/guide.md) | Formulas, operating points, how to use the sketch and the checks |
| Wiring | [docs/wiring.md](docs/wiring.md) | Diagram, supply, fuse, switch, pins for each board |
| Controllers and voltages | [docs/controllers-and-voltages.md](docs/controllers-and-voltages.md) | Which controller goes with which encoder connection, which combinations to avoid, and why |
| Design and reasons | [docs/design.md](docs/design.md) | What it is for, the requirements, and why each part is the way it is |
| Parts and assembly | [docs/parts.md](docs/parts.md) | What to buy, print and measure, and the order of assembly |
| Printing, measurements | [docs/printing.md](docs/printing.md), [docs/measurements.md](docs/measurements.md) | One file with every part on one bed and how to print it; the caliper readings the parts are drawn from |
| Arm analysis | [docs/arm-analysis.md](docs/arm-analysis.md) | Stiffness, deflection and stress of every arm drawn and proposed, by material, length and load case |
| Firmware, software | [docs/firmware.md](docs/firmware.md), [docs/software.md](docs/software.md), [docs/reference.md](docs/reference.md) | How the sketch works; the Python package by task; every function |
| When something is wrong | [docs/troubleshooting.md](docs/troubleshooting.md) | What each fault should look like |
| AS5600 notes, bench sheet, results | [docs/as5600-notes.md](docs/as5600-notes.md), [docs/bench-sheet.md](docs/bench-sheet.md), [docs/results.md](docs/results.md) | The encoder chip's facts in one place; a sheet to fill in at the bench; where results will go |
| State | [docs/status.md](docs/status.md) | What is written, tested and run, and what is still assumed |
| First run | [docs/first-run.md](docs/first-run.md) | The order of work for the first session with hardware |
| Printed parts | [cad/](cad/README.md) | Stand, arms and encoder bracket as part specs, with the dimensions still to be measured |
| Angle sensor | [docs/angle-sensing.md](docs/angle-sensing.md) | Ways to measure the shaft's real angle, and which the firmware reads |
| Data sheets | `datasheets/` | DSSERVO DS3235 servo and ams AS5600 encoder, unmodified, each with a manifest; not covered by the license |

## Quick start

Without hardware:

```
pip install -e .[test]
python -m pytest -q
```

```python
import servoshaker as ss
from servoshaker import checks, practice

ss.swing_summary(radius_m=0.10, amplitude_deg=5, frequency_hz=5)
# {'tangential_g': 0.88, 'radial_g': 0.077, 'peak_rate_dps': 157, 'pendulum_hz': 1.58}

made = practice.make_swing()            # a made-up swing: the arm reaches 90 % of the command
imu = made["imu"]
result = checks.check_imu(imu["t"], imu["acc_g"], imu["gyro_dps"], radius_m=0.10, frequency_hz=5.0, plane="horizontal")
result["swing_deg"], result["rows"]
```

With hardware: follow [docs/first-run.md](docs/first-run.md). In short: wire it as in [docs/wiring.md](docs/wiring.md), load `firmware/servo_shaker/servo_shaker.ino` from the Arduino IDE, open the serial monitor at 115200 and send `swing 5 0.5 10`; then `python -m servoshaker run --port <port> --out runs/first` runs a table of swings and reports how the arm followed. Read [the guide](docs/guide.md) first: the arm moves fast, and a DS3235 does not let go when the pulses stop.

## Wiring

![Wiring for an Arduino Mega 2560: servo on its own supply through a switch and a fuse, signal on D11, common ground, the 3.3 V encoder board on the Mega's 3.3 V pin and on the ordinary pins D22 and D23](docs/wiring.svg)

The servo runs from its own supply, never from the board. Pins for the Uno and the Teensy 4.1, and the reasons: [docs/wiring.md](docs/wiring.md).

## The idea in one table

With the sensor at distance r from the shaft and the angle θ(t) = A sin(2πft), shaft vertical:

| Quantity | Formula | r = 0.10 m, A = 5°, f = 5 Hz (*calculated*) |
| --- | --- | --- |
| Rotation rate about the shaft | A·2πf | 157 °/s peak |
| Acceleration along the swing, at f | r·A·(2πf)² | 0.88 g peak |
| Acceleration along the arm, at 2f | r·(A·2πf)²/2 | 0.038 g about a mean of −0.038 g |

The servo's command is not the reference. A servo lags, falls short at speed and has play in its gears, so the real swing is taken from a gyroscope on the arm, an angle sensor on the shaft or a camera.

## Numbers

Every number in the documents is marked *documented* (a data sheet), *assumed*, *calculated* or *measured*.

## License

BSD 3-Clause, copyright Tico Hannan: see [LICENSE](LICENSE). The files under `datasheets/` belong to their publishers and are not covered by it; each folder's `MANIFEST.md` names the source. Where code came from: [SOURCES.md](SOURCES.md).
