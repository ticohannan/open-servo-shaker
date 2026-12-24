# Measuring the shaft's real angle

The servo's command is not what the arm did. This page lists the ways to measure the real angle and says which of them the firmware reads. No sensor has been chosen or fitted yet.

## 1. Options

| Way | Resolution | On the controller's clock | Needs | Weak points |
| --- | --- | --- | --- | --- |
| **Magnetic encoder on the axis** (AS5600 module: a small magnet turns with the arm above a chip that stays still) | 12 bits a turn, 0.088° (*calculated*: 360° / 4096) | Yes, over I2C or its analog output | A module on a header, a diametrically magnetised disc magnet, a printed holder that puts the magnet on the shaft's axis and a bracket that holds the chip a millimetre or two from it | Reads wrong if the magnet is off-centre or tilted; its linearity over a few degrees has to be checked against something else (section 3) |
| **Gyroscope on the arm** | By the sensor | Only if the controller reads it; usually it is the sensor under test, on the logger's clock | Nothing extra when the sensor under test has one | It is the thing being checked, so it cannot also be the reference for its own scale |
| **Camera and a printed tag on the arm** | A small share of a degree over many cycles | No: the camera's clock | A camera that looks along the shaft, 60 frames a second or more for 5 Hz | Frame rate limits the frequency; foreshortening if the view is oblique; its timing is one of the things being checked |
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

The AS5600 gives 12 bits over I2C at a fixed address, 0x36, and also as an analog or PWM output, on 3.3 V or 5 V (*documented*: ams OSRAM AS5600 data sheet and product page; no copy is stored here yet). The register the sketch reads (raw angle, 0x0C and 0x0D) is *assumed* until checked against that sheet. On a Mega its 10-bit analog input would throw away two of the sensor's twelve bits, so use I2C there.

## 3. Checking the angle sensor itself

Before it serves as a reference:

1. **Against gravity.** With the shaft horizontal, an accelerometer on the arm reads g·sin θ along the swing when the arm is at rest. Step the arm with `to` over the range in use and set the sensor's angle beside the one gravity gives.
2. **Against the camera.** Swing slowly (0.2 Hz) and compare the amplitude with `checks.tag_swing`.
3. **Against a protractor or two marks a known distance apart**, for the scale of the servo's own pulse width per degree as well (`slope`, in the guide).

## 4. A first choice to try

The magnetic encoder over I2C, read by the same controller that makes the pulses, with the camera as the independent second view. It adds no friction and almost no inertia, its 0.088° steps are small against the 4° travel of a ±2° swing, and it puts the real angle on the same clock as the command, which is what the measurement of the servo's lag needs. Mounting is the work: the servo's shaft comes out on one side only, so the magnet sits on the arm over the horn's centre screw and the chip on a bracket that bridges the arm from the base.
