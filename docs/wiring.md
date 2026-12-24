# Wiring

![Wiring for an Arduino Mega 2560: servo on its own supply through a switch and a fuse, signal on D11, common ground, the 3.3 V encoder board on the Mega's 3.3 V pin and on the ordinary pins D22 and D23](wiring.svg)

Which controller goes with which encoder connection, and which combinations to avoid: [controllers-and-voltages.md](controllers-and-voltages.md).

Nothing here has been built. Sources: **[DS]** DSSERVO DS3235 data sheet, copy in `datasheets/ds3235/`. Other numbers are marked *assumed* or *calculated*.

## 1. Servo

The data sheet covers the DS3235, DS3235-180 and DS3235-270 [DS]:

| Item | Value [DS] |
| --- | --- |
| Operating voltage | 5 to 7.4 V |
| Stall current | 1.9 A at 5 V, 2.1 A at 6 V, 2.3 A at 7.4 V |
| No-load speed | 0.13 s/60° at 5 V, 0.12 at 6 V, 0.11 at 7.4 V |
| Stall torque | 29 kg·cm at 5 V |
| Pulse width | 500 to 2500 µs, neutral 1500 µs |
| Travel | 180° or 270° over 500 to 2500 µs (by model) |
| Dead band | 2 µs |
| Pulse rate | 50 to 330 Hz |
| Idle current | 5 mA |

Servos sold as "DS3235" differ. Read the case: a red DS3235MG (brushed motor, 4.8 to 6.8 V printed) is listed with 3.1 A stall at 5 V and a 3 µs dead band; a blue DS3235SG coreless matches the sheet above (seller listings as recorded in [rot3u-finalproject](https://github.com/ticohannan/rot3u-finalproject), `docs/robots/servos.md`, section 1). Size the fuse and the supply for the one in hand.

## 2. Power

| Servo wire | Connects to | Notes |
| --- | --- | --- |
| Power (red) | Its own 5 to 6 V supply, through a switch and an inline fuse | Never from the board's 5 V pin: the servo can draw its stall current at every reversal. Fuse about 5 A (*assumed*: above the stall current, well below what a large supply can deliver) |
| Ground (brown or black) | The supply's ground **and** a board GND | The signal needs a common ground |
| Signal (orange, yellow or white) | The board's servo pin, section 3 | |

- **Switch.** A DS3235 keeps holding its last position when the pulses stop (*measured* on a red and a blue unit, 2026-12-09: rot3u-finalproject, `docs/robots/servos.md`, section 4). The sketch's `stop` returns the arm to rest but cannot free it. The switch in the servo's supply line is the only way to do that, so put it within reach.
- **Capacitor.** 1000 µF or more, 10 V or higher, across the servo's power and ground near the servo (*assumed* value) to absorb current spikes.
- **Wire.** The supply may deliver far more than thin jumpers can carry; the fuse protects the wiring.

## 3. Pins

| | Mega 2560 | Uno | Teensy 4.1 |
| --- | --- | --- | --- |
| Servo signal | D11 | D9 | 5 |
| Sync LED | D13 (on board) | D13 (on board) | 2, through a resistor |
| Angle sensor, analog | A0 | A0 | 15 (A1), 3.3 V at most |
| Angle sensor, 3.3 V AS5600 board, I2C by the sketch (`ANGLE_AS5600_SOFT`) | D22 SDA, D23 SCL, direct | D4 SDA, D5 SCL, direct | Not offered |
| Angle sensor, AS5600 on the I2C hardware (`ANGLE_AS5600`) | D20 SDA, D21 SCL, through a level shifter | A4 SDA, A5 SCL, through a level shifter | 18 SDA, 19 SCL, direct |

The pins are set in `firmware/servo_shaker/board.h`.

- **Mega and Uno.** The pin is the output of Timer1 (OC1A), which makes the pulse in hardware: one step is 0.5 µs (*calculated*: 16 MHz / 8). The board's logic is 5 V, so the servo's signal wire connects directly.
- **Teensy 4.1.** Its outputs are 3.3 V, and the data sheet gives no signal level [DS]. A 5 V buffer (a through-hole 74AHCT125, powered from 5 V) between pin 5 and the servo avoids marginal operation; try it direct first if no buffer is on hand. One step is 0.10 µs (*calculated*: 3333 µs / 2¹⁵).
- **A board that also does something else.** The sketch uses only the pins above. A Teensy that is a data logger at other times can keep its sensors connected while it runs this sketch, as long as these pins are free on it; it does not log while it drives the servo.

## 4. Arm

- Measure r from the shaft's axis to the sensor chip, not to the board's edge: every acceleration scales with it.
- A stiff, light arm (aluminium bar or tube, or a printed beam) on a metal servo horn that clamps the spline. Play between horn and shaft is crossed at every reversal: in an arm joint with these servos it measured 1.6 to 1.8° (*measured* with a camera, horn and bracket included; rot3u-finalproject, `studies/arm-precision/docs/observations.md`, 2026-12-08).
- The arm's first bending frequency has to sit well above the swing, or the sensor reads the arm ringing: ten times the highest swing frequency is a common margin (*assumed*), so 100 Hz for a 10 Hz swing. `servoshaker.boom` gives first estimates for a solid rectangular bar clamped at the horn with the sensor as a point mass at its end. With a 30 g sensor and cable (*assumed*), all *calculated* from handbook stiffness (*assumed*):

  | Bar, wide side along the swing | Length | Bends at, along the swing | Along the shaft | Bar's mass |
  | --- | --- | --- | --- | --- |
  | Aluminium 12.7 × 3.2 mm | 0.05 m | 855 Hz | 215 Hz | 5 g |
  | Aluminium 12.7 × 3.2 mm | 0.10 m | 296 Hz | 75 Hz | 11 g |
  | Aluminium 12.7 × 3.2 mm | 0.30 m | 53 Hz | 13 Hz | 33 g |
  | Aluminium 25.4 × 3.2 mm | 0.30 m | 136 Hz | 17 Hz | 66 g |
  | PLA 15 × 5 mm, printed solid | 0.05 m | 287 Hz | 96 Hz | 5 g |
  | PLA 15 × 5 mm, printed solid | 0.10 m | 100 Hz | 33 Hz | 9 g |
  | PLA 15 × 5 mm, printed solid | 0.30 m | 18 Hz | 6 Hz | 28 g |

  A printed bar is enough up to about 0.10 m; a 0.30 m boom has to be metal, and a flat bar that long stays soft along the shaft, so a tube or an angle section is the better long boom. Turned the wrong way (thin side along the swing) the 0.10 m aluminium bar drops from 296 to 75 Hz. A real arm with holes, a clamp and less than solid infill is softer than these: tap the arm with the sensor mounted and read the ringing from its record before trusting a boom near the limit.
- The swing itself hardly loads the arm: ±5° at 5 Hz on the 0.10 m aluminium bar asks 0.03 N·m (0.3 kg·cm) of the servo and stresses the bar to 0.3 MPa, against a strength of some 280 MPa, and bends the tip by 0.003 mm (*calculated*, `boom.swing_load`). Stiffness sets the arm's section, not strength.
- Tie the sensor's cable to the arm near the axis, so it bends in one place and does not pull on the sensor.
- Clamp the servo to a heavy base, so the base does not rock.
