# Measuring the shaft's real angle

The servo's command is not what the arm did. This page lists the ways to measure the real angle and says which of them the firmware reads. The sensor chosen is an AS5600 module (section 5); none has been fitted yet.

## 1. Options

| Way | Resolution | On the controller's clock | Needs | Weak points |
| --- | --- | --- | --- | --- |
| **Magnetic encoder on the axis** (AS5600 module: a small magnet turns with the arm above a chip that stays still) | 12 bits a turn, 0.088° (*calculated*: 360° / 4096) | Yes, over I2C or its analog output | A module on a header, a diametrically magnetised disc magnet, a printed holder that puts the magnet on the shaft's axis and a bracket that holds the chip 0.5 to 3 mm from it | Reads wrong if the magnet is off-centre or tilted; its linearity over a few degrees has to be checked against something else (section 3) |
| **Gyroscope on the arm** | By the sensor | Only if the controller reads it; usually it is the sensor under test, on the logger's clock | Nothing extra when the sensor under test has one | It is the thing being checked, so it cannot also be the reference for its own scale |
| **Camera and a printed tag on the arm** | A small share of a degree over many cycles | Through the sync LED in the picture, to about one frame period (`checks.camera_response`) | A camera that looks along the shaft, 60 frames a second or more for 5 Hz | Frame rate limits the frequency; foreshortening if the view is oblique; its timing is one of the things being checked |
| **Potentiometer turned by the arm** | 10 bits over its travel on a Mega: about 0.3° for a 300° part (*calculated*) | Yes, analog | A coupling in line with the shaft | Friction and wear; coarser than the servo's own steps |
| **Incremental optical encoder** (600 lines, counted on both edges of both channels) | 0.15° (*calculated*: 360° / 2400) | Yes, two interrupt pins | A coupling in line with the shaft; a count that starts from a known position | Bulk and inertia on a small arm; not yet in the firmware |
| **The servo's own feedback potentiometer** | Unknown | Yes, analog | Opening the servo and soldering a wire to the wiper | Breaks the case's seal; soldering inside the case; the unit is no longer a stock servo |

## 2. What the firmware reads

`ANGLE_SOURCE` near the top of `servo_shaker.ino`:

| Setting | Reads | Column `angle_raw` |
| --- | --- | --- |
| `ANGLE_NONE` (as shipped) | Nothing | −1 |
| `ANGLE_ANALOG` | The analog pin: a potentiometer's wiper, or an AS5600's analog output | 0 to 1023 on a Mega or Uno, 0 to 4095 on a Teensy |
| `ANGLE_AS5600` | The AS5600's raw angle over I2C | 0 to 4095 a turn |

The reading is taken in the same pulse period as the command it is printed beside. `servoshaker.log.angle_deg` turns the counts into degrees and `servoshaker.checks.response` gives the arm's gain and lag against the command.

**The AS5600** (*documented*: ams AS5600 data sheet v1-00, 2014-08-11, copy in `datasheets/as5600/`):

| Item | Value |
| --- | --- |
| Resolution | 12 bits a turn |
| I2C | Fixed address 0x36, clock up to 1 MHz |
| Raw angle | Register 0x0C (bits 11 to 8) and 0x0D (bits 7 to 0): what the sketch reads |
| Status | Register 0x0B: magnet detected, magnet too weak, magnet too strong |
| Supply, 5 V | 4.5 to 5.5 V on VDD5V, with 1 µF from VDD3V3 to ground; 6.1 V is the absolute maximum |
| Supply, 3.3 V | 3.0 to 3.6 V on VDD5V and VDD3V3 tied together; 4.0 V on VDD3V3 is the absolute maximum |
| Any other pin | No more than the supply + 0.3 V |
| Magnet | Diametrically magnetised; 30 to 90 mT at the chip; air gap typically 0.5 to 3 mm, by the magnet; its axis within 0.25 mm of the package's centre |
| Direction | DIR to ground: the value rises for a clockwise turn seen from the chip's top; DIR to the supply: the other way |
| Noise | 0.015° RMS with the slowest filter (as delivered), settled after 2.2 ms |
| Linearity | ±1° over a full turn, as a system with its magnet |
| New reading | Every 150 µs |

The ±1° is over a whole turn and depends on how well the magnet is centred. Over the few degrees of a swing the error is a slope and a curve, not the whole degree, but how much is not known until it is checked (section 3).

## 3. Checking the angle sensor itself

Before it serves as a reference:

1. **Against gravity.** With the shaft horizontal, an accelerometer on the arm reads g·sin θ along the swing when the arm is at rest. Step the arm with `to` over the range in use and set the sensor's angle beside the one gravity gives.
2. **Against the camera.** Swing slowly (0.2 Hz) and compare the amplitude with `checks.tag_swing`.
3. **Against a protractor or two marks a known distance apart**, for the scale of the servo's own pulse width per degree as well (`slope`, in the guide).

## 4. A first choice to try

The magnetic encoder over I2C, read by the same controller that makes the pulses, with the camera as the independent second view. It adds no friction and almost no inertia, its 0.088° steps are small against the 4° travel of a ±2° swing, and it puts the real angle on the same clock as the command, which is what the measurement of the servo's lag needs. Mounting is the work: the servo's shaft comes out on one side only, so the magnet sits on the arm over the horn's centre screw and the chip on a bracket that bridges the arm from the base.

## 5. The module in hand

A square board sold as "AS5600 magnetic encoder module", with four corner holes, a row of three pads (VCC, OUT, GND) and a row of four (DIR, SCL, SDA, GPO). The seller's pictures are not copied here; what they show:

| Item | Value | Label |
| --- | --- | --- |
| Board | 23.2 × 22.7 mm | *documented*: seller's dimensioned photo |
| Corner holes | A 16.2 mm square, within about 0.3 mm; 3.6 mm across; the chip at its middle | *calculated* from the same photo's scale |
| Pad rows | 6.7 mm either side of the chip | *calculated*, same photo |
| Supply | 3.3 V only: a 0 Ω link (R1) joins the chip's VDD5V and VDD3V3 pins | *documented*: seller's schematic and pin picture |
| Pull-ups | 10 kΩ from SDA and from SCL to the board's supply (R2, R3) | *documented*: seller's schematic |
| GPO | 1 kΩ to ground (R4) | *documented*: seller's schematic |
| DIR | Brought to its pad only; nothing on the board sets it | *documented*: seller's schematic |
| Capacitors | 100 nF and 10 µF on the supply | *documented*: seller's schematic |

What follows for wiring (data sheet for the limits):

- **Power it from 3.3 V, never 5 V.** With the two supply pins joined, 5 V is above the 4.0 V maximum of the VDD3V3 pin.
- **Mega or Uno: a level shifter on SDA and SCL.** Their I2C pins idle at 5 V, more than the chip's pins allow with a 3.3 V supply, and a 3.3 V high is below what a 5 V ATmega's I2C input is specified to read as high (0.7 × 5 V = 3.5 V, *documented*: ATmega2560 data sheet, two-wire interface characteristics). A two-channel MOSFET level-shifter module on a header does it: its low side to 3.3 V and the board, its high side to 5 V and the Mega.
- **Teensy 4.1: direct.** Its pins are 3.3 V.
- **Link DIR to GND** (or to 3.3 V for the other direction). Left open, the direction is undefined.
- **Leave OUT and GPO unconnected.** With GPO held low the chip is in the mode where pulling OUT to ground for 100 ms stores the present angle as its zero for good, and that can be done once. Never short OUT to ground.
- **Without a level shifter on a Mega**, the fallback is OUT to A0 with `ANGLE_ANALOG`: OUT swings 0 to 3.3 V over a turn, which a 5 V Mega reads as about 675 counts a turn, 0.53° a count (*calculated*: 1023 × 3.3 / 5; 360° / 675). Coarse, and the wire on OUT then needs the care above.

Mounting: [cad/README.md](../cad/README.md). The pads face away from the chip, so the wires are soldered to the board's back and leave sideways between the spacers; pin headers pointing down would sit in the arm's path.
