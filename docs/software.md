# Software

The Python package `servoshaker`: what each part is for and how the parts are used together. Every function with its arguments: [reference](reference.md). The formulas and the meaning of each check: [guide](guide.md).

It needs Python 3.10 or later and numpy. Reading the controller's port also needs pyserial. It takes and returns plain arrays and dictionaries, so it works with any logger's files once they are read into arrays.

## 1. Install

```
pip install "servoshaker @ git+https://github.com/ticohannan/open-servo-shaker"
pip install "servoshaker[serial] @ git+https://github.com/ticohannan/open-servo-shaker"   # with the port
```

Or from a copy of the repository: `pip install -e .[test]` and `python -m pytest`.

## 2. The parts

| Module | For |
| --- | --- |
| `kinematics` | What a sensor at radius r should read for a given swing; whether the servo's speed allows a swing |
| `checks` | Measured against expected: an inertial sensor against its own gyroscope, an accelerometer against a known swing, a camera's view of a tag, the arm against the command |
| `track` | The arm frame by frame from a tag: angle two ways, distance off its arc, overshoot and settling after a move |
| `fit` | The fits under the checks: sines at a known frequency, the frequency itself, a circle, a time offset, the sync LED's flashes in a brightness record |
| `log` | The controller's serial text as arrays; reading it from the port |
| `bench` | A table of swings run one after another, and the table of gain and lag that results |
| `boom` | The arm as a beam: its first bending frequency and the stress a swing puts in it |
| `practice` | Made-up swings whose content is known, for trying everything without hardware |

## 3. Before building: what to expect

```python
import servoshaker
servoshaker.swing_summary(0.10, 5, 5)
# {'tangential_g': 0.88, 'radial_g': 0.077, 'peak_rate_dps': 157, 'pendulum_hz': 1.58}
servoshaker.servo_limits(5, 5)          # does the servo's speed allow ±5° at 5 Hz?

from servoshaker import boom
boom.boom(0.10, 0.020, 0.010, "PLA, printed solid", 0.030)   # a 20 × 10 mm printed arm, 30 g at its tip
```

## 4. On the bench: how the servo follows

With an angle sensor on the shaft, one command runs a table of swings and reports the arm's gain and lag at each:

```
python -m servoshaker plan                                  # show the table: 20 swings, about 10 minutes
python -m servoshaker run --port COM5 --out runs/first      # run it; one log file per swing
python -m servoshaker report runs/first                     # the table again from the files
```

`report <folder> --plot response.svg` also draws gain and lag against frequency (needs matplotlib). Readings the encoder did not answer are left out and counted in the table's `missed` column.

`plan` and `run` take `--amplitudes`, `--frequencies` and `--cycles`; `run` takes `--slope` (pulse width per degree, once measured) and `--log-every`; `report` takes `--counts-per-turn` and `--sign`. Swings the servo's speed does not allow are left out of the table. Ctrl-C sends `stop` before leaving.

The same by hand:

```python
from servoshaker import log, checks
text = log.capture("COM5", 25, send="swing 5 5 20\n")
swing = log.parse(text)["swings"][0]
keep = log.steady(swing)                                    # without the first and last cycles
angle = log.angle_deg(swing["angle_raw"])                   # counts to degrees
checks.response(swing["t_s"][keep], swing["cmd_deg"][keep], angle[keep], swing["frequency_hz"])
```

Before the encoder serves as a reference, set it beside gravity: shaft level, the arm held at several angles with `to`, one mean per hold.

```python
checks.against_gravity(sensor_deg, along_g, outward_g)     # slope 1, a zero offset, and what a straight line leaves
```

## 5. A sensor on the arm

```python
checks.check_imu(t, acc_g, gyro_dps, radius_m=0.10, frequency_hz=5)
checks.check_accelerometer(t, acc_g, radius_m=0.10, swing_deg=4.5, frequency_hz=5)
```

`check_imu` takes the swing from the sensor's own gyroscope and sets the accelerometer beside what that swing implies. `check_accelerometer` is for a sensor without a gyroscope: the swing's real amplitude comes from the encoder or the camera. Both return rows of expected, measured and ratio. Units are g and °/s; turning a sensor's raw counts into those is the caller's job.

## 6. A camera

The camera looks along the shaft at a printed tag on the arm, with the sync LED in view. Finding the tag in each frame is not part of this package; it takes the tag's position (and, better, its rotation) per frame.

```python
checks.tag_swing(t, x_px, y_px, frequency_hz=5)             # amplitude from the tag's path
checks.camera_response(t, led, frequency_hz=5, commanded_deg=5, seconds=20, angle_deg=tag_angle)
from servoshaker import track
track.arm_track(t, x_px, y_px, tag_angle_deg)               # every frame, two ways
```

Swings under about ±15° trace too short an arc to locate their own pivot. For those, give the tag's own rotation, or a pivot found from a larger move.

## 7. Without hardware

```python
from servoshaker import practice
made = practice.make_swing()        # sensor, accelerometer, camera and controller log of one swing
```

In it the arm reaches 90 % of the command and lags it by 30 ms, and the camera's clock is 60 ms late: the checks should report those numbers. The tests do exactly that.
