# AS5600: what this project takes from its data sheet

The facts about the encoder chip that the design, the firmware and the wiring rest on, in this project's own words and tables, each with the page of the data sheet it comes from. Source: ams AG, AS5600 data sheet v1-00, 2014-08-11 (*documented* throughout; copy in [`datasheets/as5600/`](https://github.com/ticohannan/open-servo-shaker/tree/main/datasheets/as5600)). This page is meant to stand on its own if the copy is ever taken out of the repository. For anything not here, go to the maker's current sheet.

What the project does with these: [angle sensing](angle-sensing.md), [controllers and voltages](controllers-and-voltages.md), [firmware](firmware.md).

## 1. What it is

A magnetic angle sensor in an SOIC-8 package. Hall elements in the chip measure the field of a small magnet that turns above it, magnetised across its diameter, and the chip works out the absolute angle over a full turn to 12 bits. The angle can be read over I2C, or taken from one pin as a voltage or as a pulse width. (pages 1, 9)

## 2. Pins

| Pin | Name | What it is | Page |
| --- | --- | --- | --- |
| 1 | VDD5V | Supply in 5 V mode | 3 |
| 2 | VDD3V3 | Supply in 3.3 V mode; in 5 V mode the output of the chip's own regulator, which needs 1 µF to ground | 3, 9 |
| 3 | OUT | The angle as a voltage or a pulse width | 3 |
| 4 | GND | Ground | 3 |
| 5 | PGO | Programming option; pulled up inside the chip. To ground: zero and range can be stored through the OUT pin | 3, 23 |
| 6 | SDA | I2C data | 3 |
| 7 | SCL | I2C clock | 3 |
| 8 | DIR | Direction: to ground, the value rises clockwise seen from above the chip; to the supply, the other way. It has to be tied to one of them | 3, 29 |

## 3. Supply and limits

| Item | Value | Page |
| --- | --- | --- |
| 5 V mode | 4.5 to 5.5 V on VDD5V; 100 nF on VDD5V and 1 µF on VDD3V3 | 5, 9, 33 |
| 3.3 V mode | 3.0 to 3.6 V, with VDD5V and VDD3V3 joined; 100 nF | 5, 9 |
| Current, always on | 6.5 mA at most | 5 |
| Current in the three low-power modes | 3.4, 1.8 and 1.5 mA at most, polling every 5, 20 and 100 ms | 5 |
| Absolute maximum, VDD5V | −0.3 to 6.1 V | 4 |
| Absolute maximum, VDD3V3 | −0.3 to 4.0 V | 4 |
| Absolute maximum, any other pin | −0.3 V to the supply + 0.3 V | 4 |
| Operating temperature | −40 to 125 °C | 5 |
| Ready after power-up | 10 ms at most | 7 |
| Electrostatic discharge | ±2 kV, human-body model: handle the bare board as a static-sensitive part | 4 |

## 4. I2C

| Item | Value | Page |
| --- | --- | --- |
| Address | 0x36, fixed. Two of these chips cannot share a bus | 10 |
| Clock | Up to 1 MHz; standard, fast and fast-plus modes | 10, 12 |
| Clock stretching | None | 10 |
| Reads a line as high above / low below | 0.7 × supply / 0.3 × supply | 11 |
| Pulls a line low to | 0.4 V at 3 mA | 11 |
| Pull-up resistors | 4.7 kΩ suggested; optional on the sheet's own diagram, needed by the bus | 33 |
| Reading a register | Write the register's address, then read. The address steps on after each byte, except in the angle and magnitude registers: after the low byte of one of those it goes back to its high byte, so the angle can be read again and again without writing the address | 13 |
| A register address that does not exist | Not acknowledged; reads give zeros | 13 |

## 5. Registers

| Address | Name | Read or write | Holds | Page |
| --- | --- | --- | --- | --- |
| 0x00 | ZMCO | Read | How many times a zero has been stored for good (0 to 3) | 18, 20 |
| 0x01, 0x02 | ZPOS | Read, write, can be stored | Start of the range, 12 bits | 18, 19 |
| 0x03, 0x04 | MPOS | Read, write, can be stored | End of the range, 12 bits | 18, 19 |
| 0x05, 0x06 | MANG | Read, write, can be stored | Size of the range, 12 bits | 18, 19 |
| 0x07, 0x08 | CONF | Read, write, can be stored | Settings, below | 18, 19 |
| 0x0B | STATUS | Read | Bit 5 MD: a magnet is detected. Bit 4 ML: too weak. Bit 3 MH: too strong | 18, 20 |
| 0x0C, 0x0D | RAW ANGLE | Read | The angle, 12 bits, before the range settings: bits 11 to 8, then bits 7 to 0. **What the sketch reads** | 18, 19 |
| 0x0E, 0x0F | ANGLE | Read | The angle after the range settings and filter | 18, 19 |
| 0x1A | AGC | Read | The gain the chip has settled on. Mid-range is best; the gap sets it | 18, 20 |
| 0x1B, 0x1C | MAGNITUDE | Read | Strength of the field as the chip computes it, 12 bits | 18, 20 |
| 0xFF | BURN | Write | 0x80 stores zero and end for good; 0x40 stores range and settings for good | 18, 20, 21 |

The sketch reads RAW ANGLE, so nothing stored in ZPOS, MPOS, MANG or by a burn changes what it gets. The raw angle counts 0 to 4095 over a turn: 0.088° a count (*calculated*).

CONF, two bytes (page 19):

| Bits | Name | Choices |
| --- | --- | --- |
| 1:0 | PM, power mode | Always on; three low-power modes |
| 3:2 | HYST, hysteresis | Off; 1, 2 or 3 counts |
| 5:4 | OUTS, what the OUT pin gives | Voltage over the full supply; voltage over 10 to 90 % of it; pulse width |
| 7:6 | PWMF, pulse frequency | 115, 230, 460 or 920 Hz |
| 9:8 | SF, slow filter | 16×, 8×, 4× or 2× |
| 12:10 | FTH, fast filter threshold | Slow filter only, or a threshold of 6 to 24 counts above which the fast filter takes over |
| 13 | WD, watchdog | Off or on: drops to the slowest low-power mode when the angle stays within 4 counts for a minute |

As delivered every bit is zero: always on, no hysteresis, voltage output over the full supply, slowest filter, no fast filter, no watchdog. The sketch changes the slow filter and nothing else (section 12).

## 6. Timing and noise

| Slow filter setting | Settled after | Noise, RMS | Page |
| --- | --- | --- | --- |
| 16× (as delivered) | 2.2 ms | 0.015° | 7, 8, 28 |
| 8× | 1.1 ms | 0.021° | 28 |
| 4× | 0.55 ms | 0.030° | 28 |
| 2× | 0.286 ms | 0.043° | 7, 8, 28 |

The chip takes a new sample every 150 µs (page 7). What follows for the shaker: with the filter as delivered, the reading trails the shaft by a time of the order of 2 ms, which is part of every lag measured through it. The sketch therefore sets the shortest filter at each start: section 12.

## 7. The magnet

| Item | Value | Page |
| --- | --- | --- |
| Kind | Magnetised across its diameter, on the axis above the chip | 1, 33 |
| Field wanted at the chip | 30 to 90 mT, measured on a 1 mm circle at the chip's surface | 8 |
| Below this the chip reports no magnet | 8 mT | 8 |
| Air gap | Typically 0.5 to 3 mm, by the magnet; a larger, stronger magnet allows more. Set it so that AGC sits mid-range | 33 |
| Magnet's axis from the package's centre | 0.25 mm at most | 33 |
| Where the Hall elements are | On a circle of 1 mm radius at the package's centre | 34 |
| Uniform outside fields | Cancelled by the way the chip measures | 1 |
| No magnet | STATUS bit MD is 0 and the OUT pin is driven low | 30 |

The steel screw under the magnet in this design, and the servo's motor nearby, are not uniform fields. Whether they matter is to be found out with the status and gain readings and the check against gravity.

## 8. Accuracy

| Item | Value | Page |
| --- | --- | --- |
| Resolution | 12 bits | 8 |
| Error from a straight line over a full turn, chip and magnet together | ±1°, with the magnet centred | 8 |
| Error of the voltage output's converter | ±5 counts on top | 6 |

## 9. The OUT pin

| Item | Value | Page |
| --- | --- | --- |
| As delivered | A voltage from 0 V to the supply over the turn, in 4096 steps | 24 |
| Load | 100 kΩ or more for the full range; 1 nF at most | 6 |
| At the turn's ends | 10 counts of hysteresis, so the output does not flip at 0 and 360° | 25 |
| As pulse width | A frame of 4351 clock periods: 128 high, 4095 of data, 128 low; duty 2.9 to 97.1 % | 7, 27 |

## 10. Things that cannot be undone

| Action | What it does | How often | Page |
| --- | --- | --- | --- |
| Writing 0x80 to register 0xFF | Stores the zero and end positions for good | Three times | 20, 22 |
| Writing 0x40 to register 0xFF | Stores the range and the settings for good | Once. The range is stored only if no zero has been stored before | 21, 24 |
| With PGO at ground: OUT held at ground for 100 ms, then again after turning the magnet | Stores zero and end for good through the pin | Once | 23 |

The sketch sends none of these: its one write is a settings byte that the chip forgets without power (section 12). On a board that ties PGO to ground, as the one in hand does, the third row is why OUT is left unconnected and never allowed to touch ground. Even then the raw angle the sketch reads is not changed.

## 11. The package

SOIC-8: body 4.9 × 3.9 mm, 6.0 mm over the leads, 1.27 mm between leads, 1.75 mm high at most, 0.10 to 0.25 mm clear of the board (page 35). The top is marked AS5600 with a date and lot code (page 36). The design takes the chip's face as 1.75 mm above the board.

## 12. Why the sketch shortens the chip's filter

As delivered the chip's slow filter settles 2.2 ms after a step, and that delay is inside every lag measured through the encoder: about 4° of phase at 5 Hz, 8° at 10 Hz (*calculated*: 360° × f × 2.2 ms). There were two ways to deal with it.

| | Shorten the filter in the chip (chosen) | Leave it, subtract the delay afterwards |
| --- | --- | --- |
| Delay left in the data | About 0.29 ms: 0.5° at 5 Hz, 1° at 10 Hz | About 2.2 ms: 4° at 5 Hz, 8° at 10 Hz |
| What a correction would rest on | Almost nothing is left to correct | A number the data sheet does not give: it states the time to settle after a step, not the delay of a sine |
| Noise in each reading | 0.043° RMS | 0.015° RMS |
| Does the noise matter | Little: it is half of one count, and each result is a fit over many cycles | No |
| What can go wrong | The write fails and the filter stays slow | The assumed delay is off, and every lag is off by the same hidden amount |
| How that shows | The setting is read back from the chip and printed in the first line of every log | Only against a second reference, such as a camera |
| Firmware | Writes one settings byte to the chip | Writes nothing |
| After power is cut | The chip goes back to slow; the sketch sets it again at each start | Nothing to redo |

The first column was chosen because its failure is visible in the data and the other's is not. What keeps it safe:

- The sketch writes one byte, the upper settings byte (register 0x07), and changes only its two filter bits. The chip forgets it without power. The commands that store anything for good (section 10) are never sent, and a test runs the write against a made-up chip and checks that nothing else was touched.
- `filter=` in the first line, and in `status`, is what the chip holds when asked, not what was requested. `report` carries it into its table, so lags taken with different settings are not mixed unnoticed.
- `filter 0` to `filter 3` changes it between swings. 3 is the shortest and the sketch's choice at start; 0 is the chip's own default.

The two settings also measure each other: the same swing run with `filter 0` and with `filter 3` differs in lag by the filter's real delay for a sine. That is worth doing once on the bench, and its result belongs in the [results](results.md).

The fast filter (the FTH bits), which switches filters by how fast the angle changes, is left off: a filter that changes with the signal would put a step in the lag somewhere in the middle of the table of swings.
