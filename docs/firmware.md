# Firmware

How the sketch in [`firmware/servo_shaker/`](https://github.com/ticohannan/open-servo-shaker/tree/main/firmware/servo_shaker) works: where the pulse comes from, what happens in each pulse period, what it prints and what it refuses. The commands themselves are also in the [guide](guide.md), section 3. It compiles for every board and setting on each change; it has not yet run on a board.

## 1. Files

| File | Holds |
| --- | --- |
| `servo_shaker.ino` | The loop, the serial port, the angle sensor |
| `board.h` | Pins and timers, one section for Mega and Uno and one for Teensy 4.1 |
| `shaker_core.h` | Commands, limits and the angle to command at each pulse. Uses nothing from Arduino, so `tests/firmware/test_core.cpp` runs it on a PC |
| `as5600.h` | The encoder's registers, what its status means, and I2C done by hand. Also free of Arduino: `tests/firmware/test_as5600.cpp` runs it against a made-up chip on a made-up bus |

## 2. Settings before loading

Near the top of `servo_shaker.ino`:

| `ANGLE_SOURCE` | Reads | For |
| --- | --- | --- |
| `ANGLE_NONE` (as shipped) | Nothing; the last column is −1 | Camera or gyroscope as the only reference |
| `ANGLE_ANALOG` | The analog pin | A potentiometer, or the encoder's analog output |
| `ANGLE_AS5600` | The encoder over the board's I2C hardware, 400 kHz | Teensy 4.1; Mega or Uno behind a level shifter |
| `ANGLE_AS5600_SOFT` | The encoder over two ordinary pins | A 3.3 V encoder board on a Mega or Uno, no level shifter |

Which to choose: [controllers-and-voltages.md](controllers-and-voltages.md). Pins: [wiring.md](wiring.md), section 3.

## 3. The pulse

| | Mega 2560, Uno | Teensy 4.1 |
| --- | --- | --- |
| Made by | Timer1, fast PWM, output OC1A (Mega D11, Uno D9) | The pin's FlexPWM timer (pin 5), 15 bits a period |
| Pulse period | 6667 counts of 0.5 µs: 3333.5 µs, 299.985 pulses a second | 3333 µs: 300.03 pulses a second |
| Step in pulse width | 0.5 µs | 0.10 µs |
| Period counted by | The same timer's overflow | A second timer, not locked to the first |
| A commanded angle leaves | Exactly one period after its k | Between zero and one period after its k |

All *calculated* from the timer settings. The pulse is made in hardware, so nothing the loop does (printing, reading the encoder) can stretch or shift it. Every time on a board follows from its crystal or resonator, whose error is not known until measured; a Mega's ceramic resonator can be off by a few parts in a thousand (*assumed*).

## 4. One pulse period

Each time the timer reports a new period, the loop:

1. Advances the count k.
2. Works out the angle to command (section 5).
3. Writes the pulse width for the next period.
4. Sets the sync LED.
5. On the periods that are logged (every third, as shipped): reads the angle sensor and prints one row.

If a period arrives while the previous one is still being handled, `late` goes up by one and the loop catches up. `late` is in the first line and in `status`. It should stay at zero; printing every period at a high swing rate, or a slow sensor read, is what would raise it.

## 5. The commanded angle

- **Holding.** The last angle, unchanged.
- **Moving** (`to`, `center`). Towards the target at 60 °/s, then holding.
- **Swinging.** Centre + ramp × A × sin(phase). The phase is a 32-bit counter that advances by a fixed amount each period, so the frequency does not drift; the frequency really made, after rounding to that counter, is printed in the swing's header line. The ramp grows from 0 to 1 over the first cycle and falls back over the last, so the arm is not jerked. A swing is about the angle held when it began, not always about the centre.

The angle becomes a pulse width as centre + slope × angle: 1500 µs and 11.11 µs per degree as shipped (*documented*: 500 to 2500 µs over 180°), kept inside 500 to 2500 µs. `slope` replaces the 11.11 with the value measured on the servo in hand; it is not stored and has to be sent again after a restart.

## 6. What it refuses

| Refusal | When |
| --- | --- |
| Out of range | A swing or move that would go more than 45° from the centre, or outside 500 to 2500 µs; a frequency above a tenth of the pulse rate (30 Hz); zero or negative values |
| Too fast | 2πf·A above 300 °/s |
| Busy | `swing`, `slope` or `filter` while moving or swinging: send `stop` first |
| Value out of range | `slope` outside 2 to 30 µs per degree; `log` outside 1 to 100; `filter` not 0, 1, 2 or 3 |

The 45°, 300 °/s and 60 °/s are settings in `shaker_core.h` (*assumed* limits for an arm).

## 7. What it prints

At 115200 baud. Lines beginning with `#` are information; the rest are rows.

```
# open-servo-shaker 0.1 board=mega2560 update_hz=299.9850 us_per_deg=11.111 angle=as5600 angle_bits=12 magnet=ok agc=121 filter=3 k=0 late=0
# swing 5.00 deg at 5.0000 Hz for 20.0 s, k0=1234 every=3 centre_deg=0.00
k,cmd_deg,pulse_us,angle_raw
1234,0.000,1500.0,2051
1237,0.026,1500.3,2051
...
# done k=7234
```

| Column | Meaning |
| --- | --- |
| `k` | Pulse periods since the board started. Time is k / `update_hz`, on this board's clock |
| `cmd_deg` | The command, in degrees from the centre |
| `pulse_us` | The pulse width written |
| `angle_raw` | The shaft sensor's counts, read in the same period; −1 without a sensor or when a read failed |

With an AS5600 the first line, and `status` at any time, also say what the chip sees of its magnet, read at that moment: `magnet=ok`, `weak` (too far), `strong` (too near), `none` (not detected) or `silent` (the chip did not answer), and `agc=`, the gain the chip has settled on. The gap is right when `agc` sits near the middle of its range; later revisions of the chip's sheet give that range as 0 to 255 on 5 V and 0 to 128 on 3.3 V (not in the copy stored here; *assumed* until read off the board).

`filter=` is the chip's slow filter as the chip holds it at that moment: 3 settles in 0.29 ms, 0 in 2.2 ms. The sketch sets 3 at each start, because the filter's delay is inside every lag measured through the encoder; `filter 0` to `filter 3` changes it between swings. Why, and what was weighed: [AS5600 notes](as5600-notes.md), section 12.

`k0` is the swing's first pulse and `# done k=` the period after its last: the sync LED lights for 0.1 s from each. `flash` lights it on request and prints the k it began at. `servoshaker.log.parse` turns this text into arrays.

## 8. Starting and stopping

- At power-up or reset the pulse starts at once at the centre, and the servo goes there at its full speed. An Arduino Mega resets each time its serial port is opened. Keep clear of the arm, or switch the servo's supply on only after the port is open.
- `stop` ends a swing over one more cycle and halts a move where it is.
- Nothing in the sketch can free the arm: the servo holds its last position even without pulses. The switch in its supply does that.

## 9. The encoder over two ordinary pins

`ANGLE_AS5600_SOFT` does I2C in the sketch. Each pin is either an input (the line is let go and the encoder board's resistor pulls it up to 3.3 V) or an output at low. It is never an output at high. After letting a line go the sketch waits 4 µs for it to rise. A reading is one write of the register's address and one read of two bytes, about 45 clock pulses, about 1 ms (*calculated* from typical Arduino call times; to be measured). If the chip does not answer, the read ends early with −1 and the swing goes on. The same code runs in the repository's tests against a made-up chip that follows the data sheet's bus rules: every bit pattern of the angle comes back right, a missing chip costs ten clock pulses, and the bus is left free each time (*simulated*; the electrical side, levels and rise times, is not in that test).

## 10. Building

Arduino IDE: open `servo_shaker.ino`, choose the board, load. Or with `arduino-cli`:

```
arduino-cli compile --fqbn arduino:avr:mega firmware/servo_shaker
arduino-cli upload  --fqbn arduino:avr:mega -p <port> firmware/servo_shaker
```

Board names: `arduino:avr:mega`, `arduino:avr:uno`, `teensy:avr:teensy41`. The repository's checks compile all three with every `ANGLE_SOURCE` that applies, and run the board-independent part against its test on a PC.
