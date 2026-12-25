# Design and reasons

What the shaker is for, what it has to do, and why each part of it is the way it is, with the alternatives that were passed over. Nothing has been built yet: this is the reasoning behind the first build. Numbers are marked *documented*, *assumed*, *calculated* or *measured*.

## 1. Purpose

A motion sensor is checked by giving it a motion that is known from something other than the sensor. A shaker table does that and costs accordingly. A hobby servo swinging an arm does a small part of it for the price of the servo: at a distance r from the shaft, a swing of amplitude A at frequency f gives r·A·(2πf)² along the swing ([guide](guide.md), section 1), and r, A and f can each be measured independently.

| It is for | It is not for |
| --- | --- |
| Scale, sign and axis of accelerometers and gyroscopes at 0.2 to about 10 Hz | Anything at machinery frequencies, tens of hertz and up |
| Timing between sensors, loggers and cameras | Calibration to a traceable standard |
| How well a camera follows a printed tag, and how late its clock is | Shock, random vibration, more than about 1 g |
| Finding wiring and configuration mistakes before a sensor goes somewhere hard to reach | Motion along a straight line (the arm swings on an arc) |

## 2. The one rule

**The servo's command is not the reference.** A servo lags its command, falls short of it at speed, moves in steps of its dead band and has play in its gears and horn. Every check sets a sensor beside something that measured the motion: an encoder on the shaft, a camera, or the gyroscope riding on the arm. The command is logged only to learn how the servo follows it.

## 3. Requirements

| Requirement | Value | Label |
| --- | --- | --- |
| Axes | One. Room left for more | Choice |
| Goal | ±5° at 5 Hz: 0.88 g at 0.10 m, 157 °/s peak | *calculated* |
| Top of the range | About 10 Hz at ±3° to ±5° | *assumed* until the servo's response is measured |
| Bottom of the range | 0.2 Hz swings; below about 0.5 Hz, tilt through gravity with the shaft level | Choice |
| Angle known to | A small share of a degree: the servo's own step is 0.18° | *calculated* from the 2 µs dead band (*documented*) |
| Command and measured angle | On one clock | Choice (section 6) |
| Parts | Modules and through-hole parts only; printable on an ordinary printer | Choice |
| Cost | What is in a drawer, plus an encoder board | Choice |

## 4. The servo

A DS3235 (35 kg·cm class, metal gears, 180°), because two were in hand.

| Fact | Value | Label |
| --- | --- | --- |
| Speed without load at 5 V | 0.13 s per 60°: 460 °/s | *documented*; rate *calculated* |
| Stall current at 5 V | 1.9 A (blue coreless DS3235SG); 3.1 A for a red brushed DS3235MG | *documented*: data sheet; seller's listing |
| Dead band | 2 µs, 0.18° (3 µs on the red one) | *documented*; angle *calculated* |
| Pulse rate | 50 to 330 Hz | *documented* |
| Holds position when the pulses stop | Yes, both | *measured* on other hardware |
| Play in an arm joint with horn and bracket | 1.6 to 1.8° | *measured* on other hardware |

What follows from these:

- **The speed limit.** A swing's fastest point is 2πf·A. The sketch refuses swings above 300 °/s, 65 % of the no-load speed, because an arm is a load (*assumed* margin). That allows ±5° up to 9.5 Hz and ±3° up to 15.9 Hz (*calculated*); how well the servo really follows up there is the first thing to measure.
- **Small swings are mostly play.** At ±2° the 1.6° of play and the 0.18° steps are a large share of the motion. The useful swings are ±3° and up.
- **Torque is not the limit.** The servo is far stronger than a 30 g sensor on a 100 mm arm needs. Stiffness and speed are what matter.
- **A switch is part of the design.** Since the servo holds when the pulses stop, only cutting its power frees the arm.

Passed over:

| Alternative | Why not |
| --- | --- |
| A servo with a position wire (feedback servo) | Would replace the encoder. None could be bought in time: the listings found were ordinary three-wire servos under a wrong description. Its potentiometer would also give coarser steps than the encoder |
| A serial-bus servo with a 12-bit encoder inside | A good fit on paper. Needs 7.4 V, a bus adapter and different firmware. A later option |
| A stepper motor | Steps of its own, resonances in the test range, no position unless an encoder is added anyway |
| A loudspeaker-type exciter with an amplifier | The usual low-cost way above tens of hertz, with a reference accelerometer back to back. A different instrument; not this one |

## 5. The controller

An Arduino Mega 2560 (or Uno), with a Teensy 4.1 as a second build of the same sketch.

- **Why a Mega.** It is common, cheap, 5 V (so the servo's signal connects directly), and its 16-bit Timer1 makes the pulse in hardware in 0.5 µs steps (*calculated*: 16 MHz / 8), four times finer than the servo's dead band.
- **Why 300 pulses a second.** At the usual 50 Hz the commanded sine at 5 Hz would be a staircase of ten steps a cycle. At 300 Hz it has sixty. The servo's sheet allows up to 330 Hz.
- **Why not a PCA9685 servo board.** Its 12 bits per period give 4.88 µs steps at 50 Hz, 0.44° on this servo and coarser than the servo's own dead band; at 330 Hz the steps are fine (0.74 µs) but every channel shares that rate and the board's clock is a ±several-percent oscillator that scales every pulse unless measured (*calculated* from 4096 steps a period; oscillator tolerance *assumed*). It earns its place when several servos move together.
- **Why not a Raspberry Pi.** Timing, not voltage: [controllers-and-voltages.md](controllers-and-voltages.md), section 8.
- **Why the sketch is board-independent inside.** Commands, limits and the sine are in `shaker_core.h`, which uses nothing from Arduino, so a test on a PC runs the same code the board runs ([firmware](firmware.md)).

## 6. One clock for command and angle

The same processor that makes each pulse reads the shaft's angle in the same pulse period and prints both on one line, numbered by a pulse count k. Time is k divided by the pulse rate, on that board's crystal.

- The servo's gain and lag at each frequency come from two columns of one file, with no clocks to line up.
- Anything on another clock (a camera, a data logger) ties in through the **sync LED**, which lights for 0.1 s from a swing's first pulse and again from its end. Two flashes a known time apart give both the offset and the rate of the other clock.
- The frequency is exact by construction: the sine comes from a 32-bit phase counter, so a "5 Hz" swing is 5 Hz to within the board's crystal, for as long as it runs.

## 7. The angle sensor

An AS5600 magnetic encoder: a small magnet turns with the arm above a chip that stays still. 12 bits a turn, 0.088° a count (*calculated*), half the servo's own step. No friction, almost no inertia, and nothing to couple in line with a shaft that comes out on one side only. The alternatives are in [angle-sensing.md](angle-sensing.md), section 1; the board in hand and how it meets a 5 V controller are in sections 5 there and in [controllers-and-voltages.md](controllers-and-voltages.md).

The chip filters its readings, and as delivered that filter delays them by about 2 ms, which would sit inside every lag measured. The sketch sets the chip's shortest filter at each start and prints what the chip then holds; the other way, subtracting an assumed delay afterwards, fails without showing it ([AS5600 notes](as5600-notes.md), section 12).

Its ±1° linearity over a turn is a system figure that depends on centring. Over a few degrees of swing the error is a slope and a curve, to be checked against gravity and against the camera before the encoder serves as a reference.

## 8. The arm and the stand

- **Stiffness decides the arm's length.** The arm's first bending frequency has to sit far above the swing, or the sensor reads the arm ringing. Ten times the top frequency is the margin taken (*assumed*): 100 Hz. A printed 20 × 10 mm bar gives about 206 Hz at 100 mm and 608 Hz at 50 mm with a 30 g sensor, and 103 Hz and 304 Hz in its thin direction (*calculated*, handbook stiffness *assumed*).
- **A blocked arm decides its thickness.** Swinging stresses the arm under 0.1 MPa. With the arm held while the servo pushes at stall, a first 20 × 6 mm section came to about 7 MPa, and a 10 N push on its tip to 8 MPa, against a strength of roughly 40 MPa for printed PLA and holes at the horn that raise the stress locally. The arm was thickened to 20 × 10 mm: 4.3 MPa at stall, 3 MPa for the push, and twice the frequency in the thin direction (*calculated*, strength *assumed*). Every arm, material and load case, with plots: [arm analysis](arm-analysis.md).
- **Two arms.** 50 mm for the top of the range (stiffer), 100 mm as the standard. A longer one raises the signal at low frequency, where the acceleration falls with the square of the frequency.
- **Sensors go on adapter plates.** The arm's tip is a 3 × 3 grid of M3 holes at 10 mm. Each kind of sensor board gets a small plate that picks up the grid, so the arm is printed once.
- **The stand holds the servo shaft-up**, and lies on its side for shaft-level work. Shaft up, gravity stays on one axis: use that for swings. Shaft level, the arm tilts through gravity: use that below about 0.5 Hz, and stay away from the arm's pendulum frequency (1.58 Hz at 0.10 m, *calculated*), where the swing and gravity terms cancel along the swing.
- **The encoder bracket bridges the arm** from a post behind the servo, because the shaft has no free end. Details: [parts](parts.md).

## 9. Later directions

| Direction | What it would add |
| --- | --- |
| Straight-line motion (a crank and slider, or a Scotch yoke) | Removes the arc: no acceleration along the arm, no tilt |
| A second and third axis | Combined motion; a PCA9685 or more timer channels |
| A bus servo with its own encoder | Fewer parts; position and load from the servo itself |
| An exciter for tens to hundreds of hertz | The range this rig cannot reach |
