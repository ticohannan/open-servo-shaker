# Guide

Goal: without a shaker table, give motion sensors and cameras a motion whose size follows from geometry, and use it to check scale, sign, axes and timing. An arm on a servo swings to and fro as a sine; a sensor at a measured distance from the shaft reads accelerations that follow from that distance and the swing; a tag on the arm lets a camera measure the same swing.

Nothing here has run on hardware. Sources: **[DS]** DSSERVO DS3235 data sheet, copy in `datasheets/ds3235/`. Numbers not from it are marked *assumed*, *calculated* or *measured*.

## 1. What the sensors should read

With the sensor at distance r from the shaft and the angle θ(t) = A sin(2πft):

| Quantity | Formula | At r = 0.10 m, A = 5°, f = 5 Hz (*calculated*) |
| --- | --- | --- |
| Rotation rate about the shaft (gyroscope) | A·2πf | 157 °/s peak |
| Along the direction of swing, at f, shaft vertical | r·A·(2πf)² | 0.88 g peak |
| Along the arm, at 2f, shaft vertical | r·(A·2πf)²/2 | 0.038 g about a mean of −0.038 g |
| Along the direction of swing, at f, shaft horizontal | swing term and gravity term opposed: g·sin θ − r·A·(2πf)² | 0.79 g peak |

`servoshaker.expected` gives these as waveforms for any r, A, f and either plane.

**Shaft vertical or horizontal.** With the shaft vertical the arm swings in a horizontal plane and gravity stays on one axis: use this for swing tests. With the shaft horizontal the arm tilts through gravity, and the swing term and the gravity term along the direction of swing cancel at the arm's own pendulum frequency, √(g/r)/2π: 2.23 Hz at 0.05 m, 1.58 Hz at 0.10 m, 0.91 Hz at 0.30 m (*calculated*). Below about 0.5 Hz the shaft-horizontal arrangement is the better test: a ±30° tilt gives ±0.5 g at any frequency down to a hold, while the swing's own acceleration falls with the square of the frequency.

## 2. What one servo can do

| Limit | Value | Kind |
| --- | --- | --- |
| Speed without load at 5 V | 0.13 s per 60° [DS]: 460 °/s | *calculated* |
| Fastest rate the sketch accepts | 300 °/s, 65 % of that, because the arm is a load | *assumed* margin |
| Highest frequency at that rate | 1.6 Hz at ±30°, 4.8 Hz at ±10°, 9.5 Hz at ±5°, 15.9 Hz at ±3°, 23.9 Hz at ±2° | *calculated*: 300 / (2π·A) |
| Smallest step | 2 µs dead band [DS]: 0.18° on a 180° servo | *calculated* |
| Play at every reversal | 1.6 to 1.8° in an arm joint, horn and bracket included (see [wiring.md](wiring.md), section 4); the servo's own share is not known | *measured* elsewhere |
| How well the servo follows a sine above a few hertz | Not in the data sheet. Section 4 measures it | unknown |

Swings of ±2° and less are mostly dead band and play, so the useful top of the range is expected near 10 Hz at ±3° to ±5° (*assumed* until section 4 is done). Operating points (*calculated*, shaft vertical):

| Boom r | Swing | Frequency | Along the swing | Peak rate |
| --- | --- | --- | --- | --- |
| 0.05 m | ±5° | 5 Hz | 0.44 g | 157 °/s |
| 0.10 m | ±5° | 5 Hz | 0.88 g | 157 °/s |
| 0.05 m | ±3° | 10 Hz | 1.05 g | 188 °/s |
| 0.10 m | ±30° | 1 Hz | 0.21 g | 188 °/s |
| 0.30 m | ±30° | 1 Hz | 0.63 g | 188 °/s |
| 0.30 m | ±30° | 0.5 Hz | 0.16 g | 94 °/s |

`servoshaker.swing_summary(r, A, f)` gives a row for any choice and `servoshaker.servo_limits(A, f)` says whether the servo's speed allows it. A short boom suits the high end (stiffer, so it rings higher); a long boom triples the signal between 0.5 and 1 Hz. [wiring.md](wiring.md), section 4, has first estimates of how stiff a boom has to be.

## 3. The sketch

`firmware/servo_shaker/servo_shaker.ino`, for an Arduino Mega 2560 or Uno or a Teensy 4.1 ([wiring.md](wiring.md)). Over serial at 115200, one command per line:

| Command | Does |
| --- | --- |
| `swing 5 5 20` | Swings ±5° at 5 Hz for 20 s about the angle held now, growing over the first cycle and shrinking over the last |
| `to 20` | Moves at 60 °/s to 20° from the centre and holds it |
| `center` | Moves at 60 °/s back to the centre |
| `stop` | Ends a swing over one more cycle, or halts a move |
| `slope 10.4` | Sets the pulse width per degree, in µs |
| `log 1` | Prints every pulse while swinging (as shipped: every third) |
| `flash` | Lights the sync LED for 0.1 s and prints the pulse count it began at |
| `status` | Prints the first line again |

It refuses a swing that goes beyond 45° from the centre, has fewer than ten pulses per cycle, or peaks above 300 °/s.

**Safety.**

- When the board starts, the servo goes to the centre at full speed. A Mega or Uno starts again each time its serial port is opened. Keep clear of the arm.
- A DS3235 keeps holding when the pulses stop ([wiring.md](wiring.md), section 2). `stop` brings the arm to rest; only the switch in the servo's supply frees it.

**What it prints.** A first line with the board, the pulse rate `update_hz` and the settings; then, while it swings, `k,cmd_deg,pulse_us,angle_raw`:

| Column | Meaning |
| --- | --- |
| `k` | Servo pulses since the board started. Time is k / `update_hz`, on the board's clock |
| `cmd_deg` | The commanded angle from the centre |
| `pulse_us` | The pulse width sent |
| `angle_raw` | The shaft sensor's reading in counts, taken in the same pulse period; −1 without a sensor ([angle-sensing.md](angle-sensing.md)) |

The pulses come 300 times a second ([DS] allows 50 to 330), so a 5 Hz swing has 60 steps per cycle. The sine comes from a 32-bit phase counter, so its frequency does not drift over a long swing; the line that confirms a swing gives the frequency really made. On a Mega or Uno a commanded angle leaves the pin exactly one pulse period (3.3 ms) after its `k`; on a Teensy between zero and one period. The board's clock is as good as its resonator or crystal, which is not known until it is compared with another clock: the sync LED lights for 0.1 s from each swing's first pulse and again from its end, so that a camera, or a logger watching the LED, can tie its own time to `k` and find its own clock's rate against the board's.

`servoshaker.log.capture(port, seconds, send="swing 5 5 20\n")` reads the text from the port and `servoshaker.log.parse` turns it into arrays.

**Before the first swing.**

1. Find the pulse width per degree. `to 30`, then `to -30`, and measure the angle between the two positions with a protractor, a phone level or a photo. The sketch starts with 11.1 µs/° (180° over 2000 µs [DS]); two DS3235 units in an arm measured about 10.3 to 10.4 (*measured* with a phone level, good to about 4 %: rot3u-finalproject, `studies/arm-precision/docs/observations.md`, 2026-12-08). Send `slope` with the result, and put it in `shaker_core.h` to keep it.
2. Measure r from the shaft's axis to the sensor chip.
3. Start small and slow: `swing 5 0.5 10`.

## 4. First measurement: how the servo follows

With an angle sensor on the shaft, the controller's log holds the command and the real angle on one clock. For each frequency and amplitude of interest:

```python
from servoshaker import checks, log

swing = log.parse(log.capture("COM5", 25, send="swing 5 5 20\n"))["swings"][0]
keep = log.steady(swing)                                  # without the growing and shrinking cycles
got = checks.response(swing["t_s"][keep], swing["cmd_deg"][keep], log.angle_deg(swing["angle_raw"][keep]), 5.0)
got["gain"], got["lag_ms"], got["third_order"], got["residual_deg"]
```

| Result | Reads as |
| --- | --- |
| `gain` near 1, `lag_ms` constant across frequencies | The servo follows; the lag is a delay |
| `gain` falling with frequency | The position loop's limit: the top of the usable range |
| `third_order` above a few percent | The speed limit: the sine is turning into a triangle. Lower f or A |
| `residual_deg` large against the swing | Steps, play or a loose horn |

A table of these over 0.2 to 10 Hz at ±3°, ±5° and ±10°, with the arm and sensor mounted, sets the range in which the shaker can be used. `python -m servoshaker run --port <port> --out <folder>` runs that table and prints it (`servoshaker.bench`); `python -m servoshaker plan` shows the swings first.

**Without an angle sensor: a video.** Film the arm along the shaft with a tag on it and the sync LED in the same picture, at the highest frame rate the camera has. From each frame take the tag's rotation (or its centre) and the mean brightness of the pixels around the LED:

```python
swing = log.parse(text)["swings"][0]
got = checks.camera_response(t_frames, led_brightness, swing["frequency_hz"], swing["amplitude_deg"], swing["ran_s"],
                             angle_deg=tag_rotation_deg, sign=+1)
got["gain"], got["lag_ms"], got["camera_clock"]
```

The LED's two flashes, one swing apart on the board's clock, put every frame on that clock, so the camera's own clock error drops out (`camera_clock` reports it). Three things to know:

- The lag is good to about one frame period (4 ms at 240 frames a second), because where in its exposure a camera stamps a frame is not known. The gain does not depend on that.
- A camera looks at the arm from one side or the other, which turns the angle's sign round. Hold `to 20` once, see which way the measured angle went, and pass `sign`. Without it the lag is ambiguous by half a period.
- A short arc does not fix its own circle. For swings under about ±15° use the tag's own rotation (`angle_deg`), or give the shaft's place in the picture (`pivot_px`), found from one wide slow sweep with the camera left where it is.

A gyroscope on the arm (`checks.gyro_swing`) gives the amplitude too, on the logger's clock, but not the lag.

## 5. The checks

Every function in `servoshaker.checks` takes plain arrays: times in seconds, accelerations in g, rates in °/s, picture positions in pixels.

**An inertial sensor on the arm checks itself.** Its gyroscope measures the real swing; the accelerometer's readings are then set beside what that swing and r give.

```python
result = checks.check_imu(t, acc_g, gyro_dps, radius_m=0.10, frequency_hz=5.0, plane="horizontal",
                          radial="x", tangential="y", axial="z")
```

`radial`, `tangential` and `axial` name the sensor's axis that points outward along the arm, in the direction of increasing angle, and along the shaft; `"-x"` for an axis pointing the other way. Pass: the ratios of measured to expected in `result["rows"]` are within a few percent of 1.

| What the rows show | Likely reason |
| --- | --- |
| Both off by the same factor | r is wrong, or one of the two scales (accelerometer or gyroscope) |
| One off, or a ratio near −1 | An axis named wrongly, or pointing the other way |
| `third_order` above a few percent | The servo is at its speed limit |
| `swing_deg` well under the commanded angle | Normal at speed: the servo falls short. The check uses the real swing |

**An accelerometer without a gyroscope** is checked against a swing known from elsewhere: the shaft's angle sensor, the camera, or an inertial sensor on the same arm.

```python
checks.check_accelerometer(t, acc_g, radius_m=0.10, swing_deg=got["swing_deg"], frequency_hz=5.0, plane="horizontal")
```

**The camera.** Put a tag on the arm and point the camera along the shaft, so that the tag moves on an arc in the picture. From the tag's centre in each frame:

```python
seen = checks.tag_swing(t_frames, x_px, y_px, frequency_hz=5.0, radius_m=0.10)
```

Pass: `seen["swing_deg"]` agrees with the other measurements of the swing; `seen["px_per_m"]` agrees with a ruler in the picture; `seen["residual_deg"]` is small against the swing. A camera that looks at the arc from the side sees it foreshortened and reports too small a swing.

**Camera against sensor, in time.**

```python
checks.camera_offset_ms(t_gyro, rate_dps, t_frames, x_px, y_px, frequency_hz=5.0)
```

Both see the same sine; the difference of the two fitted phases, turned into time, is how much later the camera's clock puts the swing than the sensor's. Over many cycles this resolves a small share of a frame. It cannot tell an offset from the same offset plus half a period, so it is for clocks already known to agree roughly, which the sync LED settles.

## 6. What this does not show

- Anything above about 10 Hz. This is a check of scale, sign, axes and timing at low frequency and a fraction of a g to about 1 g, not a calibration at the frequencies of machinery vibration.
- The accelerometer's scale on its own. It is tested against the gyroscope's scale or the angle sensor's and the measured r. Gravity is the reference that separates them: hold the sensor still with each axis up, then down; offset = (up + down) / 2, sensitivity = (up − down) / 2 g.
- The servo's own vibration (motor and gears) is in the record at high frequencies. It is not part of the model.
- At 0.1 to 0.2 Hz the arm creeps through the servo's steps, and each step adds a small spike. Judge that range mainly with the tilt test of section 1.

## 7. Without hardware

`servoshaker.practice.make_swing()` returns a made-up swing (an inertial sensor, an accelerometer, a camera's view of a tag, and the controller's log with a 12-bit shaft sensor) in which the arm reaches 90 % of the command, lags it by 30 ms, and the camera's clock is 60 ms late. `make_camera_run()` returns a made-up video with the LED's two flashes and a camera clock that runs fast. The tests run every check above against them.
