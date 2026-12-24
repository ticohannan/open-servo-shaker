# Controllers and voltages

Which controller goes with which encoder connection, which combinations to avoid, and why. Three different voltages meet on this rig, and most of the ways to damage a part or to get readings that fail now and then come from mixing them up.

Nothing on this page has been tried on hardware yet. Every limit is marked with where it comes from; *calculated* values follow from those limits.

## 1. The short version

| Controller | Encoder connection | Verdict |
| --- | --- | --- |
| Mega 2560 or Uno | Two ordinary pins, I2C done by the sketch (`ANGLE_AS5600_SOFT`) | **Use this.** No extra parts. Inside every rating, with a small margin (section 5) |
| Mega 2560 or Uno | The board's I2C pins through a level shifter (`ANGLE_AS5600`) | **Good.** Full margin. Needs a level-shifter module (section 6) |
| Teensy 4.1 | Its I2C pins, direct (`ANGLE_AS5600`) | **Good.** Everything is 3.3 V |
| Mega 2560 or Uno | The encoder's analog output to A0 (`ANGLE_ANALOG`) | **Works, coarse.** 0.53° a count instead of 0.088° (section 7) |
| Mega 2560 or Uno | The board's I2C pins, direct | **Do not.** Puts more on the chip's pins than they allow, and the Mega is not specified to read the result (section 4) |
| Any | Encoder board powered from 5 V | **Do not.** Above the chip's absolute maximum on this board (section 3) |
| Teensy 4.1 | Anything that idles at 5 V on its pins | **Do not.** Its pins are 3.3 V only |
| Raspberry Pi | Its I2C pins, direct | Electrically fine; **not supported**, for timing reasons (section 8) |

## 2. The three voltages

| Where | Voltage | Set by |
| --- | --- | --- |
| Servo power | 5 to 7.4 V, amperes | The servo's own supply. Never the controller (section 9) |
| Controller logic | 5 V on a Mega or Uno; 3.3 V on a Teensy 4.1 or a Raspberry Pi | The controller |
| Encoder board | 3.3 V only, for the board described in [angle-sensing.md](angle-sensing.md), section 5 | A 0 Ω link on the board that joins the chip's two supply pins |

The servo's signal wire and the encoder's two I2C wires each cross from one of these to another. Those crossings are what the rest of this page is about.

## 3. The limits

**AS5600 encoder chip** (*documented*: ams data sheet v1-00, copy in `datasheets/as5600/`):

| Limit | Value | Where in the sheet |
| --- | --- | --- |
| Supply in 3.3 V mode (VDD5V and VDD3V3 joined) | 3.0 to 3.6 V | Operating conditions |
| Absolute maximum on the VDD3V3 pin | 4.0 V | Absolute maximum ratings |
| Absolute maximum on any other pin, SDA and SCL included | Supply + 0.3 V: **3.6 V** with a 3.3 V supply | Absolute maximum ratings |
| Reads a line as high above | 0.7 × supply: 2.31 V | I2C electrical specification |
| Reads a line as low below | 0.3 × supply: 0.99 V | I2C electrical specification |
| Clock stretching | None | I2C interface |

On the board in hand the two supply pins are joined by a 0 Ω link (*documented*: seller's schematic). So **5 V on the board's VCC pad is 5 V on the VDD3V3 pin, 1 V over its absolute maximum.** A board without that link, wired for 5 V, would be a different part with different rules: read the board before powering it. Changing the link is surface-mount work and is not part of this project.

**ATmega2560 (Mega) and ATmega328P (Uno) at 5 V** (*documented*: Atmel ATmega640/1280/2560 data sheet 2549Q, section 31; the ATmega328P's figures are *assumed* the same, not re-read):

| Limit | Value | Where in the sheet |
| --- | --- | --- |
| An ordinary pin is guaranteed to read high above | 0.6 × VCC: **3.0 V** | DC characteristics, VIH |
| The I2C hardware is guaranteed to read high above | 0.7 × VCC: **3.5 V** | Two-wire serial interface characteristics, table 31-7 |
| Either reads low below | 0.3 × VCC: 1.5 V | Same tables |
| A pin's built-in pull-up resistor | 20 to 50 kΩ, to 5 V | DC characteristics |
| I2C hardware clock | Up to 400 kHz | Table 31-7 |

**The boards around those chips:**

| Fact | Source |
| --- | --- |
| The Arduino Wire library switches on the built-in pull-ups of SDA and SCL, to 5 V | *Documented*: Arduino AVR core 1.8.6, `Wire/src/utility/twi.c` |
| A Mega 2560 also has 10 kΩ resistors from D20 and D21 to 5 V on the board itself | Arduino's Mega 2560 Rev3 schematic, as reported from it on the Arduino forum; not re-read here. Clones may differ: measure D20 to the 5 V pin with the board unpowered |
| An Uno has no such resistors on A4 and A5 | *Assumed* |
| A Teensy 4.1's pins are 3.3 V and must never see 5 V | PJRC's Teensy 4.1 page, not re-read here |
| A Raspberry Pi has 1.8 kΩ from GPIO 2 and GPIO 3 to 3.3 V | Raspberry Pi pinout references |

**The encoder board's own parts** (*documented*: seller's schematic): 10 kΩ from SDA and from SCL to its supply; 1 kΩ from GPO to ground; DIR not connected to anything.

## 4. Why the board's I2C pins, direct, are wrong on a Mega or Uno

An I2C line is never driven high. It is pulled high by resistors and pulled low by whichever chip is talking. With the encoder board on a Mega's D20 and D21, each line has resistors pulling it two ways at once: the encoder board's 10 kΩ towards 3.3 V, and the Mega's towards 5 V. The line rests in between.

| Case | Resistance to 5 V | Line rests at (*calculated*) | Over the chip's 3.6 V limit by |
| --- | --- | --- | --- |
| Mega, Wire library as it comes | 10 kΩ on the board, in parallel with 20 to 50 kΩ in the chip | 4.2 to 4.3 V | 0.6 to 0.7 V |
| Mega, built-in pull-ups switched off in code | 10 kΩ on the board | 4.15 V | 0.55 V |
| Uno, Wire library as it comes | 20 to 50 kΩ in the chip | 3.6 to 3.9 V | 0 to 0.3 V |
| Uno, built-in pull-ups switched off in code | None | 3.3 V | Nothing, but see below |

Two separate faults:

1. **Too high for the encoder.** In the first three cases the line rests above what the encoder's pins allow. The chip's protection clamps the line and carries the difference, up to about 0.2 mA through the Mega's resistors (*calculated*: 1.4 V across 10 kΩ in parallel with 20 kΩ), and that current flows on into the 3.3 V supply. It is small, and such a hookup often appears to work. It is still outside the part's ratings, for as long as the rig is powered.
2. **Too low for the Mega.** In the last case nothing is over-stressed, but the line's high level is 3.3 V and the ATmega's I2C hardware is only guaranteed to see a high above 3.5 V. It usually does read it. "Usually" in a reference sensor means a wrong angle now and then with nothing to show for it.

No setting fixes both on the hardware I2C pins of a Mega: the on-board resistors are soldered down.

## 5. The way without extra parts: two ordinary pins

`ANGLE_AS5600_SOFT` moves the encoder to two ordinary pins (Mega D22 and D23; Uno D4 and D5) and has the sketch do I2C itself.

Why this is inside the ratings where the hardware pins are not:

- **Nothing pulls the line to 5 V.** These pins have no resistors on the board, and the sketch never switches on their built-in pull-ups. Each pin is only ever an input (line let go) or an output at low (line pulled down). The encoder board's own 10 kΩ to 3.3 V is the only pull-up, so the line rests at 3.3 V: 0.3 V inside the encoder's limit.
- **An ordinary pin reads lower levels.** Its guaranteed-high level is 3.0 V, not the I2C hardware's 3.5 V. A 3.3 V high is 0.3 V above it.
- **Lows are no problem either way.** Each side pulls the line to near 0 V.

The margin is real but small, so:

| Keep | Reason |
| --- | --- |
| Wires to the encoder short, 20 cm or less, away from the servo's leads | After a line is let go it climbs through 10 kΩ, and it has to pass 3.0 V of its 3.3 V, which takes 2.4 time constants (*calculated*). With 100 pF of wiring that is 2.4 µs; the sketch waits 4 µs. Long wires climb slower and pick up the servo's switching |
| The Mega's 5 V near 5.0 V and its 3.3 V pin near 3.3 V: measure both | The high level needed is 0.6 × the Mega's supply. At 5.25 V it is 3.15 V; a 3.3 V regulator a few percent low leaves almost nothing |
| The sketch's pin handling as it is | An output set high on either pin would put 5 V straight on the encoder |

What it costs: a reading takes about 1 ms (*calculated* from typical Arduino call times, to be measured), on the pulse periods that are logged: every third 3.3 ms period as shipped. The `late=` count in the sketch's first line shows periods that overran. The servo pulse itself comes from a hardware timer and is not disturbed.

## 6. The way with full margin: a level shifter

The common small module has one transistor and two 10 kΩ resistors per line, a 3.3 V side and a 5 V side. Each side's line is pulled up to its own supply, and a low on either side pulls the other low. It was designed for I2C and works at 100 and 400 kHz.

- Low side: 3.3 V from the Mega's 3.3 V pin, the encoder's SDA and SCL.
- High side: 5 V, the Mega's D20 and D21 (Uno: A4 and A5).
- Ground on both sides.
- Sketch: `ANGLE_AS5600`.

With it, each chip sees its own voltage and the full margin of its ratings. A voltage divider is not a substitute: I2C lines carry signals both ways.

## 7. The analog output

The encoder's OUT pad gives 0 V to its supply over a turn. On a 3.3 V board that is 0 to 3.3 V, which a 5 V Mega may read on A0 without any risk.

- Resolution: about 675 counts a turn, 0.53° a count (*calculated*: 1023 × 3.3 / 5; 360° / 675). A ±5° swing covers 19 counts.
- **Never let OUT touch ground.** On this board GPO is tied low, which puts the chip in the mode where holding OUT at ground for 100 ms stores the present angle as zero permanently, and that can be done once (*documented*: data sheet, angle programming through the OUT pin).
- With I2C in use, leave OUT unconnected.

## 8. Other controllers

**Teensy 4.1.** 3.3 V throughout, so the encoder connects to pins 18 and 19 with nothing between, and the sketch uses the I2C hardware at 400 kHz. The crossing moves to the servo's signal instead (section 9). Do not power the encoder board, or anything else that connects to a Teensy pin, from 5 V.

**Raspberry Pi.** The encoder would connect directly: 3.3 V pins, pull-ups already on the board. There is no program for it here, and the reason is timing, not voltage. This design has one small processor make each servo pulse and read the angle inside the same pulse period, so command and measurement share a clock to within a few milliseconds at worst and the servo's lag can be read from their difference. On a Pi the pulse can come from a hardware timer, but each new pulse width is set by a program that the operating system may hold up by a fraction of a millisecond, sometimes more. At 5 Hz and ±5° the arm moves up to 157° a second, so 1 ms is 0.16° (*calculated*), about the servo's own dead band of 0.18°.

**A Pi or laptop reading the encoder while a Mega drives the servo.** Two clocks. The lag measurement then depends on lining them up, which is the problem the single controller avoids.

**3.3 V Arduino-style boards** (Due, Zero, the 3.3 V Pro Mini and others). Electrically like the Teensy. The sketch does not have their timers; they are not supported.

## 9. The servo's side

| Combination | Verdict | Why |
| --- | --- | --- |
| Servo powered from the controller's 5 V pin or from USB | **Do not** | A DS3235 stalls at 1.9 A at 5 V, a red DS3235MG at 3.1 A by its listing; USB gives 0.5 A. The controller resets, or its regulator or the USB port suffers |
| Servo's supply joined to the controller's 5 V pin | **Do not** | Two supplies fighting; with the servo's supply above 5 V it feeds the controller and the USB port backwards |
| Servo and controller without a shared ground | **Does not work** | The signal has no return path; the servo twitches or ignores it |
| Servo's supply above 5.5 V with anything else on it | **Do not** | The servo takes up to 7.4 V. The encoder and the controller do not |
| Mega or Uno signal, direct | **Good** | 5 V signal |
| Teensy signal, direct | **Try it; not guaranteed** | 3.3 V signal. The servo's data sheet gives no signal level |
| Teensy signal through a 5 V buffer (through-hole 74AHCT125, powered from 5 V) | **Good** | The buffer reads 3.3 V as high and puts out 5 V |

The supply, fuse, switch and capacitor are in [wiring.md](wiring.md).

## 10. Checks with a multimeter before the first reading

1. Controller on USB, encoder board **not yet connected**: the 3.3 V pin reads 3.2 to 3.4 V, the 5 V pin 4.75 to 5.25 V.
2. Still unconnected, sketch loaded with `ANGLE_AS5600_SOFT`: D22 and D23 (Uno: D4 and D5) each read near 0 V to ground and are not at 5 V. A pin at 5 V means the wrong sketch setting or the wrong pin: stop.
3. Connect VCC, GND, SDA, SCL, and DIR to GND. SDA and SCL each rest at the 3.3 V pin's voltage, within 0.1 V. Higher means something is pulling towards 5 V; much lower means a short or a missing supply.
4. The sketch's first line says `angle=as5600`, and during `swing 5 0.5 10` the last column changes smoothly. A steady −1 means no answer from the chip.
