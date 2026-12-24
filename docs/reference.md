# Python reference

Every public function of the `servoshaker` package, with its signature and its own description. This page is written by `tools/make_reference.py` from the code; how the functions fit together is in the [guide](guide.md) and the [software page](software.md).

## servoshaker.kinematics

What a sensor on a swinging arm reads, from geometry alone.

With the sensor at radius r and the angle theta(t) = centre + A sin(2 pi f t):

    rotation rate about the shaft      theta'                       (gyroscope)
    along the arm's direction of swing r theta'' (+ g sin theta in a vertical plane)
    along the arm, outward             -r theta'^2 (- g cos theta in a vertical plane)

In a vertical plane the swing term and the gravity term along the direction of swing oppose each other
and cancel at the arm's own pendulum frequency, sqrt(g / r) / (2 pi) (1.58 Hz at 0.10 m, calculated):
swing well above or below it, or in a horizontal plane.

### pendulum_hz

```python
pendulum_hz(radius_m: float) -> float
```

The frequency at which, in a vertical plane, the reading along the direction of swing vanishes.

### expected

```python
expected(t, radius_m: float, amplitude_deg: float, frequency_hz: float, plane: str = 'vertical', phase_rad: float = 0.0, centre_deg: float = 0.0) -> dict
```

What a sensor at ``radius_m`` reads while the arm swings: arrays over the times ``t``.

``angle_deg`` (from straight down in a vertical plane), ``rate_dps`` about the shaft, and the
accelerometer's reading in g along three axes of the arm: ``radial_g`` (outward from the shaft),
``tangential_g`` (the direction of increasing angle) and ``axial_g`` (along the shaft). ``plane``:
``"vertical"`` (shaft horizontal, the arm hangs) or ``"horizontal"`` (shaft vertical and pointing up).

### servo_limits

```python
servo_limits(amplitude_deg: float, frequency_hz: float, servo_speed_dps: float = 460.0, margin: float = 0.65) -> dict
```

Can a servo make this swing? The swing's fastest rate against the servo's speed without load
(default 460 deg/s: calculated from the 0.13 s per 60 degrees at 5 V in the DS3235 data sheet, copy in
datasheets/ds3235/), and the highest frequency at which this amplitude stays within ``margin`` of it
(assumed: the arm is a load; 0.65 of 460 is the 300 deg/s the firmware refuses above). Near the limit
the swing turns from a sine into a triangle, which a fit shows as third-order content.

### swing_summary

```python
swing_summary(radius_m: float, amplitude_deg: float, frequency_hz: float) -> dict
```

The peak values of one swing with the shaft vertical: for choosing a boom, an amplitude and a frequency.

## servoshaker.checks

Measured against expected, for a sensor on the swinging arm, a camera looking at it, and the servo itself.

Every function takes plain arrays: times in seconds, accelerations in g, rotation rates in deg/s,
angles in degrees, picture positions in pixels. Sensor arrays are (n, 3) in the sensor's own x, y, z.

A hobby servo does not follow its command exactly (it lags, falls short at speed and has play in its
gears), so the commanded amplitude is not the reference. The real swing comes from a gyroscope on the
arm, an angle sensor on the shaft, or a camera. All of this is at a few hertz and a fraction of a g to
a few g: a check of scale, sign, axes and timing, not a calibration at the frequencies of machinery.

### row

```python
row(result: dict, quantity: str) -> dict
```

One row of a check's ``rows`` by its quantity.

### gyro_swing

```python
gyro_swing(t, rate_dps, frequency_hz: float) -> dict
```

The real swing from the rotation rate about the shaft: ``frequency_hz`` (found near the one given),
``swing_deg`` (rate amplitude / 2 pi f), ``phase_rad`` of the angle, ``rate_dps`` (the rate's amplitude)
and ``third_order`` (share of third-order content in the rate: a servo at its speed limit).

### check_imu

```python
check_imu(t, acc_g, gyro_dps, radius_m: float, frequency_hz: float, plane: str = 'vertical', radial: str = 'x', tangential: str = 'y', axial: str = 'z', centre_deg: float = 0.0) -> dict
```

A six-channel inertial sensor on the arm: its accelerometer against its own gyroscope.

``radial``, ``tangential`` and ``axial`` name the sensor's axis that points outward along the arm, in
the direction of increasing angle, and along the shaft (``"-x"`` for an axis pointing the other way).
The gyroscope gives the real swing; ``rows`` then sets the accelerometer's readings beside what that
swing and ``radius_m`` give. A ratio away from 1 on both rows by the same factor points at the radius
or at one of the two scales; a ratio away from 1 on one row at an axis or its sign.

Returns ``rows`` and ``frequency_hz``, ``swing_deg`` (the real amplitude), ``phase_rad`` of the angle
counted from t = 0, ``third_order``, ``pendulum_hz`` (vertical plane only), ``radius_m``, ``plane``.

### check_accelerometer

```python
check_accelerometer(t, acc_g, radius_m: float, swing_deg: float, frequency_hz: float, plane: str = 'vertical', radial: str = 'x', tangential: str = 'y', centre_deg: float = 0.0) -> dict
```

An accelerometer on the arm against a swing known from elsewhere: ``swing_deg`` from the camera
(``tag_swing``), the shaft's angle sensor (``response``) or an inertial sensor on the same arm
(``check_imu``). The swing's frequency and phase are found in the sensor's own reading along the
direction of swing. Returns ``rows``, ``frequency_hz``, ``swing_deg``, ``phase_rad``.

### tag_swing

```python
tag_swing(t, x_px, y_px, frequency_hz: float, radius_m: float | None = None, fixed: bool = False, pivot_px=None) -> dict
```

The swing as a camera saw it, from the picture positions of a mark on the arm (an AprilTag's centre).

The positions lie on an arc; a circle through them gives the pivot and the radius in pixels, and
the angle about the pivot against time gives the swing's frequency, amplitude and phase. The camera
has to look along the shaft, or the arc is foreshortened and the amplitude comes out wrong.

A short arc does not fix its own circle: below about ±15 degrees give ``pivot_px``, the shaft's
place in the picture, found once from a wide slow sweep (``fit.fit_circle`` over the mark's positions
while the arm goes from ``to -40`` to ``to 40``) with the camera left where it is. Or skip positions
altogether and fit the tag's own rotation with ``angle_swing``.

Returns ``frequency_hz``, ``swing_deg``, ``phase_rad`` (counted from t = 0), ``centre_deg``,
``pivot_px``, ``radius_px``, ``frames``, ``residual_deg`` (how far the angle strays from a sine with
its second and third orders) and, with ``radius_m``, ``px_per_m``. ``fixed`` keeps ``frequency_hz``
as given, for comparing phases with a fit made elsewhere at that frequency.

### angle_swing

```python
angle_swing(t, angle_deg, frequency_hz: float, fixed: bool = False) -> dict
```

A sine fitted to any measured angle against time: a tag's own rotation in the picture, a shaft
sensor's reading, an angle found by hand. Returns ``frequency_hz``, ``swing_deg``, ``phase_rad``
(counted from t = 0), ``centre_deg``, ``frames`` and ``residual_deg``.

### camera_offset_ms

```python
camera_offset_ms(t_gyro, rate_dps, t_camera, x_px, y_px, frequency_hz: float) -> dict
```

How much later the camera saw the swing than the gyroscope on the arm measured it.

``t_gyro`` and ``t_camera`` count from the same instant. Both swings are fitted with one frequency
(the gyroscope's), and the difference of the two phases is turned into time. Over many cycles this
resolves a small share of a frame, which a single flash cannot. It cannot tell an offset from the
same offset plus half a period (the camera may look at the arm from either side), so it returns the
smallest: for clocks already known to agree within a quarter period.

### response

```python
response(t, command_deg, angle_deg, frequency_hz: float) -> dict
```

How the arm followed the command at one frequency, from the controller's log with an angle sensor
on the shaft (``servoshaker.log``): both on the controller's clock.

Returns ``gain`` (measured amplitude / commanded), ``lag_ms`` and ``lag_deg`` of phase (positive: the
arm is late), ``swing_deg`` and ``commanded_deg`` (amplitudes), ``third_order`` (share of third-order
content in the measured angle: the speed limit turning the sine into a triangle) and ``residual_deg``
(what a sine with its second and third orders leaves: steps, play, noise). Use a stretch of whole
cycles at full amplitude, after the first cycle.

### camera_response

```python
camera_response(t, led, frequency_hz: float, commanded_deg: float, seconds: float, x_px=None, y_px=None, pivot_px=None, angle_deg=None, sign: int | None = None, cycles_off: float = 1.5) -> dict
```

How the arm followed the command, from a video alone: a mark on the arm and the sync LED in one picture.

``t``: frame times. ``led``: the LED's brightness in each frame. The arm's angle comes either from
``angle_deg`` (the tag's own rotation in each frame) or from the mark's position ``x_px``, ``y_px``
with ``pivot_px`` (see ``tag_swing`` for why a small swing needs the pivot). The sketch lights the
LED from a swing's first pulse and again from its end, ``seconds`` later on the controller's clock
(``ran_s`` in the parsed log); the two flashes put the frames on that clock, whatever the camera's
own clock does. ``frequency_hz`` and ``commanded_deg`` are the swing as the sketch confirmed it.

Returns ``gain``, ``lag_ms``, ``lag_deg`` (positive: the arm is late), ``swing_deg``,
``residual_deg``, ``frames``, ``flashes`` and ``camera_clock`` (camera seconds per controller
second). The lag is good to about one frame period (``fit.flash_edges``): use a high frame rate,
and the shaft sensor where finer is needed. A camera sees the arm from one side or the other, which
turns the angle's sign round: pass ``sign`` (+1 or -1, found once by holding ``to 20`` and looking
which way the angle went), or leave it out and the lag is taken as the smaller of the two, with
``blind_to_ms`` saying what that cannot tell apart. With one flash only (a video that ends early)
the camera's clock is taken as right.

## servoshaker.fit

Fits used by the checks: sines at a known frequency, the frequency itself, a circle, a time offset.

### harmonics

```python
harmonics(t, x, frequency_hz: float, orders=(1, 2, 3)) -> dict
```

Least-squares fit of a mean and of sines at multiples of ``frequency_hz`` to ``x`` (n,) or (n, channels).

Returns ``mean``, ``amplitude`` and ``phase_rad`` (each amplitude and phase shaped (orders, channels);
the fitted part of order k is amplitude * sin(2 pi k f t + phase)) and ``residual_rms``.

### find_frequency

```python
find_frequency(t, x, guess_hz: float, span: float = 0.1, steps: int = 201) -> float
```

The frequency near ``guess_hz`` (within ±``span`` as a share) at which a sine fits ``x`` best.

### fit_circle

```python
fit_circle(x, y) -> tuple[float, float, float]
```

Centre and radius of the circle through points (algebraic least squares).

### time_offset_ms

```python
time_offset_ms(phase_a_rad: float, phase_b_rad: float, frequency_hz: float) -> float
```

How much later A saw the same swing than B, from the two fitted phases (both counted from the same
instant). Good to a small share of a cycle, and blind to whole cycles: only for clocks already known
to agree within half a period.

### flash_edges

```python
flash_edges(t, brightness, gap_s: float = 0.5) -> list
```

The times at which a light came on, from its brightness in each frame of a video (the mean of
the pixels around the sync LED).

The first frame that is brighter than dark caught the light for part of its exposure; how bright it
is against a fully lit frame says for what share, and the light is placed that share of a frame
period before the frame's time. This is exact for a camera that exposes for the whole frame period
and stamps a frame at the end of its exposure; a shorter exposure or another stamp moves the answer
by up to one frame period, which is the uncertainty to carry. Flashes closer than ``gap_s`` to the
one before are dropped.

## servoshaker.log

The controller's serial log: reading it from the port, and turning its text into arrays.

The sketch prints lines that start with ``#`` (what it is, what it was told, what it did) and, while it
swings, rows of ``k,cmd_deg,pulse_us,angle_raw``: ``k`` counts servo pulses since the controller
started, so time is k / update_hz on the controller's clock; ``angle_raw`` is the shaft sensor's
reading in counts, or -1 without one.

### parse

```python
parse(text: str) -> dict
```

The log as ``{"info": {...}, "swings": [...], "notes": [...]}``.

``info``: the sketch's first line (``board``, ``update_hz``, ``us_per_deg``, ``angle``, ...). Each
swing: ``amplitude_deg``, ``frequency_hz``, ``seconds`` as the sketch confirmed them, ``k0``,
``k_done`` and ``ran_s`` (the pulse count at which it ended and the time it really ran; absent from a
log cut short), and arrays ``k``, ``t_s`` (from the swing's first pulse), ``cmd_deg``, ``pulse_us``,
``angle_raw``.
``notes``: every other ``#`` line.

### angle_deg

```python
angle_deg(angle_raw, counts_per_turn: int = 4096, sign: float = 1.0)
```

The shaft sensor's counts as degrees about their own mean, unwrapped across the sensor's zero.
``counts_per_turn``: 4096 for a 12-bit magnetic encoder over a full turn; for a potentiometer on an
analog input use counts over its electrical travel, scaled to a turn (for example 1024 * 360 / 300
for a 300 degree potentiometer on a 10-bit input). ``sign``: -1 if the sensor counts the other way.

### steady

```python
steady(swing: dict, cycles_off: float = 1.5) -> np.ndarray
```

A mask over a swing's rows for the stretch at full amplitude: without the first and last
``cycles_off`` cycles (the amplitude grows over the first cycle and shrinks over the last).

### capture

```python
capture(port: str, seconds: float, send: str | None = None, baud: int = 115200, ready_s: float = 4.0) -> str
```

Open the controller's port, wait for its first line (an Arduino Mega restarts when its port is
opened), send ``send`` (for example ``"swing 5 5 20\n"``) and return what it prints in ``seconds``.
Needs pyserial.

## servoshaker.bench

A bench session: a table of swings, run one after another through the controller's serial port,
each one's log kept as it came, and a table of how the arm followed.

    python -m servoshaker plan                              # the table that would be run
    python -m servoshaker run --port COM5 --out runs/first  # run it; one .log per swing
    python -m servoshaker report runs/first                 # gain and lag from the shaft sensor

The report needs an angle sensor in the logs. Without one the logs still hold what a video needs
(``checks.camera_response``): each swing's frequency, amplitude and the time it ran.

### default_plan

```python
default_plan(amplitudes_deg=(3.0, 5.0, 10.0), frequencies_hz=(0.2, 0.5, 1.0, 2.0, 3.0, 5.0, 7.0, 10.0), max_peak_dps: float = 300.0, cycles: float = 30.0, min_s: float = 10.0, max_s: float = 60.0) -> list
```

Swings as (amplitude_deg, frequency_hz, seconds), slowest first within each amplitude, smallest
amplitude first. Swings the sketch would refuse for speed (2 pi f A above ``max_peak_dps``) are left
out. Each runs ``cycles`` cycles, but at least ``min_s`` and at most ``max_s`` seconds.

### run_plan

```python
run_plan(port: str, plan, out_dir, baud: int = 115200, slope_us_per_deg: float | None = None, log_every: int | None = None, pause_s: float = 2.0, link=None, say=<built-in function print>) -> list
```

Run every swing of ``plan`` and write ``NN_<amplitude>deg_<frequency>hz.log`` into ``out_dir``:
the sketch's first line, then everything it printed for that swing. Returns the files written.

The port is opened once (an Arduino Mega restarts when it is opened, and the servo goes to the
centre). ``slope_us_per_deg`` and ``log_every`` are sent first when given. A swing the sketch
refuses is noted in its file and the session goes on. Ctrl-C sends ``stop`` before leaving.
``link``: an already open port-like object (``read``, ``write``, ``close``), for tests.

### summarise

```python
summarise(out_dir, counts_per_turn: int = 4096, sign: float = 1.0) -> list
```

One row per swing in ``out_dir``: what was asked, the frequency made, and, where the log has a
shaft sensor's readings, ``gain``, ``lag_ms``, ``lag_deg``, ``third_order`` and ``residual_deg``
(``checks.response`` over the stretch at full amplitude). Also written as ``summary.csv`` there.

### table

```python
table(rows) -> str
```

The rows of ``summarise`` as text.

## servoshaker.boom

The arm as a beam: will it ring inside the test range, and how hard does the swing bend it?

A straight arm of rectangular section, clamped at the horn, with the sensor as a point mass at its
end. These are first estimates from beam formulas, for choosing a section and a length; a printed
part with holes, infill and a clamp is softer than the formula's solid bar, and its real first
frequency comes from a tap test (the sensor on the arm records it) or a finite element model.

### boom

```python
boom(length_m: float, along_swing_m: float, across_m: float, material: str | dict, tip_mass_kg: float) -> dict
```

A beam's numbers. ``along_swing_m``: the section's size in the direction the arm swings (the
stiff direction should be this one); ``across_m``: its size along the shaft. ``material``: a name
from ``MATERIALS`` or a dict with ``e_pa`` and ``density``.

Returns ``mass_kg``, ``inertia_kgm2`` about the shaft (beam and tip mass), ``bending_hz`` (first
bending frequency in the swing's direction, clamped at the horn: Rayleigh's estimate, the tip mass
plus 33/140 of the beam's on a spring of 3EI/L³) and ``bending_hz_across`` (the same along the shaft).

### swing_load

```python
swing_load(length_m: float, along_swing_m: float, across_m: float, material: str | dict, tip_mass_kg: float, amplitude_deg: float, frequency_hz: float) -> dict
```

What a swing asks of the arm and the servo at its turning points (shaft vertical).

``torque_nm`` and ``torque_kgcm`` at the shaft; ``stress_pa`` in the beam's outer fibre at the horn;
``tip_flex_m``, how far the tip bends from the straight arm under that load (static estimate), and
``tip_flex_deg``, the same as an angle seen from the shaft: an error in the angle a shaft sensor
reports for the tip; and ``margin``, strength over stress, when the material gives a strength.
The static estimate holds while the swing is well below ``bending_hz``: near it the arm rings and
flexes far more.

## servoshaker.practice

A made-up swing whose content is known, for trying the checks without hardware.

### make_swing

```python
make_swing(radius_m: float = 0.1, amplitude_deg: float = 5.0, frequency_hz: float = 5.0, seconds: float = 20.0, plane: str = 'horizontal', follow: float = 0.9, lag_s: float = 0.03, camera_late_s: float = 0.06, acc_scale: float = 1.0, sensor_hz: float = 480.0, camera_fps: float = 60.0, update_hz: float = 299.985, log_every: int = 3, us_per_deg: float = 11.11111111111111, seed: int = 0) -> dict
```

A swing as the sensors, a camera and the controller would record it.

The arm reaches ``follow`` times the commanded amplitude and lags the command by ``lag_s`` (as a
servo does); the accelerometer reads ``acc_scale`` times the truth; the camera's times are
``camera_late_s`` late. Sensor axes: x outward along the arm, y in the direction of swing, z along
the shaft. Every array is marked made-up by the key ``simulated``.

Returns ``imu`` (``t``, ``acc_g``, ``gyro_dps``), ``accelerometer`` (``t``, ``acc_g``), ``camera``
(``t``, ``x_px``, ``y_px``), ``log`` (the controller's text, with a 12-bit shaft sensor) and ``truth``.

### make_camera_run

```python
make_camera_run(amplitude_deg: float = 5.0, frequency_hz: float = 5.0, seconds: float = 20.0, follow: float = 0.9, lag_s: float = 0.03, camera_fps: float = 120.0, camera_clock: float = 1.0002, camera_start_s: float = 3.7, side: int = 1, update_hz: float = 299.985, seed: int = 0) -> dict
```

A video of a swing as a phone would record it, reduced to what ``checks.camera_response`` takes:
frame times on the camera's own clock (which starts ``camera_start_s`` before the swing and runs
``camera_clock`` times as fast as the controller's), the mark's position, and the sync LED's
brightness with its two flashes. The arm grows into the swing over the first cycle and out of it
over the last, reaches ``follow`` times the command and lags it by ``lag_s``. ``side``: -1 for a
camera that looks at the arm from behind. Returns ``camera`` (``t``, ``x_px``, ``y_px``, ``led``, and
``angle_deg``, the tag's own rotation in the picture) and ``truth``.
