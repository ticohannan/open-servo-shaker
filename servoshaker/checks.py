# Copyright (c) 2026, Tico Hannan. BSD 3-Clause License, see LICENSE.
"""Measured against expected, for a sensor on the swinging arm, a camera looking at it, and the servo itself.

Every function takes plain arrays: times in seconds, accelerations in g, rotation rates in deg/s,
angles in degrees, picture positions in pixels. Sensor arrays are (n, 3) in the sensor's own x, y, z.

A hobby servo does not follow its command exactly (it lags, falls short at speed and has play in its
gears), so the commanded amplitude is not the reference. The real swing comes from a gyroscope on the
arm, an angle sensor on the shaft, or a camera. All of this is at a few hertz and a fraction of a g to
a few g: a check of scale, sign, axes and timing, not a calibration at the frequencies of machinery.
"""

from __future__ import annotations

import numpy as np

from .fit import find_frequency, fit_circle, flash_edges, harmonics, time_offset_ms
from .kinematics import expected, pendulum_hz


def _axis(xyz, name: str):
    """One axis of an (n, 3) array by name: "x", "y", "z", or "-x" for the axis pointing the other way."""
    return (-1.0 if name.startswith("-") else 1.0) * np.asarray(xyz, dtype=float)[:, "xyz".index(name.lstrip("+-"))]


def _swing_rows(t, radial, tangential, frequency_hz, radius_m, swing_deg, plane, centre_deg, phase_rad):
    """Measured against expected for the two accelerometer axes that the swing drives."""
    model = expected(t, radius_m, swing_deg, frequency_hz, plane, phase_rad, centre_deg)
    rows = []
    for name, got, want, order in (("along the swing, at f", tangential, model["tangential_g"], 0),
                                   ("along the arm, at 2f", radial, model["radial_g"], 1),
                                   ("along the arm, mean", radial, model["radial_g"], None)):
        fit_got, fit_want = harmonics(t, got, frequency_hz), harmonics(t, want, frequency_hz)
        if order is None:
            measured, wanted = float(fit_got["mean"][0]), float(fit_want["mean"][0])
        else:
            measured, wanted = float(fit_got["amplitude"][order, 0]), float(fit_want["amplitude"][order, 0])
        rows.append({"quantity": name, "unit": "g", "measured": measured, "expected": wanted,
                     "ratio": measured / wanted if abs(wanted) > 1e-9 else float("nan")})
    return rows


def row(result: dict, quantity: str) -> dict:
    """One row of a check's ``rows`` by its quantity."""
    return next(r for r in result["rows"] if r["quantity"] == quantity)


def gyro_swing(t, rate_dps, frequency_hz: float) -> dict:
    """The real swing from the rotation rate about the shaft: ``frequency_hz`` (found near the one given),
    ``swing_deg`` (rate amplitude / 2 pi f), ``phase_rad`` of the angle, ``rate_dps`` (the rate's amplitude)
    and ``third_order`` (share of third-order content in the rate: a servo at its speed limit)."""
    t, rate = np.asarray(t, dtype=float), np.asarray(rate_dps, dtype=float)
    f = find_frequency(t, rate, frequency_hz)
    fit = harmonics(t, rate, f)
    amp = float(fit["amplitude"][0, 0])
    return {"frequency_hz": f, "swing_deg": amp / (2 * np.pi * f), "rate_dps": amp,
            "phase_rad": float(fit["phase_rad"][0, 0]) - np.pi / 2,       # the angle lags its rate by a quarter cycle
            "third_order": float(fit["amplitude"][2, 0] / amp) if amp else float("nan")}


def check_imu(t, acc_g, gyro_dps, radius_m: float, frequency_hz: float, plane: str = "vertical", radial: str = "x",
              tangential: str = "y", axial: str = "z", centre_deg: float = 0.0) -> dict:
    """A six-channel inertial sensor on the arm: its accelerometer against its own gyroscope.

    ``radial``, ``tangential`` and ``axial`` name the sensor's axis that points outward along the arm, in
    the direction of increasing angle, and along the shaft (``"-x"`` for an axis pointing the other way).
    The gyroscope gives the real swing; ``rows`` then sets the accelerometer's readings beside what that
    swing and ``radius_m`` give. A ratio away from 1 on both rows by the same factor points at the radius
    or at one of the two scales; a ratio away from 1 on one row at an axis or its sign.

    Returns ``rows`` and ``frequency_hz``, ``swing_deg`` (the real amplitude), ``phase_rad`` of the angle
    counted from t = 0, ``third_order``, ``pendulum_hz`` (vertical plane only), ``radius_m``, ``plane``.
    """
    t = np.asarray(t, dtype=float)
    if len(t) < 64:
        raise ValueError("fewer than 64 samples")
    swing = gyro_swing(t, _axis(gyro_dps, axial), frequency_hz)
    rows = [{"quantity": "rotation rate about the shaft, at f", "unit": "deg/s", "measured": swing["rate_dps"],
             "expected": float("nan"), "ratio": float("nan")}]
    rows += _swing_rows(t, _axis(acc_g, radial), _axis(acc_g, tangential), swing["frequency_hz"], radius_m, swing["swing_deg"],
                        plane, centre_deg, swing["phase_rad"])
    return {"rows": rows, "frequency_hz": swing["frequency_hz"], "swing_deg": swing["swing_deg"], "phase_rad": swing["phase_rad"],
            "third_order": swing["third_order"], "pendulum_hz": pendulum_hz(radius_m) if plane == "vertical" else None,
            "radius_m": radius_m, "plane": plane}


def check_accelerometer(t, acc_g, radius_m: float, swing_deg: float, frequency_hz: float, plane: str = "vertical",
                        radial: str = "x", tangential: str = "y", centre_deg: float = 0.0) -> dict:
    """An accelerometer on the arm against a swing known from elsewhere: ``swing_deg`` from the camera
    (``tag_swing``), the shaft's angle sensor (``response``) or an inertial sensor on the same arm
    (``check_imu``). The swing's frequency and phase are found in the sensor's own reading along the
    direction of swing. Returns ``rows``, ``frequency_hz``, ``swing_deg``, ``phase_rad``."""
    t = np.asarray(t, dtype=float)
    if len(t) < 64:
        raise ValueError("fewer than 64 samples")
    tang, rad = _axis(acc_g, tangential), _axis(acc_g, radial)
    f = find_frequency(t, tang, frequency_hz)
    fit = harmonics(t, tang, f)
    # along the swing the reading is in step with the angle or against it, depending on which side of the pendulum frequency
    above = plane == "horizontal" or f > pendulum_hz(radius_m)
    phase = float(fit["phase_rad"][0, 0]) + (np.pi if above else 0.0)
    return {"rows": _swing_rows(t, rad, tang, f, radius_m, swing_deg, plane, centre_deg, phase), "frequency_hz": f,
            "swing_deg": swing_deg, "phase_rad": phase, "pendulum_hz": pendulum_hz(radius_m) if plane == "vertical" else None,
            "radius_m": radius_m, "plane": plane}


def tag_swing(t, x_px, y_px, frequency_hz: float, radius_m: float | None = None, fixed: bool = False, pivot_px=None) -> dict:
    """The swing as a camera saw it, from the picture positions of a mark on the arm (an AprilTag's centre).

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
    """
    t, x, y = np.asarray(t, dtype=float), np.asarray(x_px, dtype=float), np.asarray(y_px, dtype=float)
    if len(t) < 16:
        raise ValueError("fewer than 16 frames with the mark in them")
    if pivot_px is None:
        cx, cy, r = fit_circle(x, y)
    else:
        cx, cy = float(pivot_px[0]), float(pivot_px[1])
        r = float(np.hypot(x - cx, y - cy).mean())
    angle = np.degrees(np.unwrap(np.arctan2(x - cx, y - cy)))   # from straight down in the picture
    out = angle_swing(t, angle, frequency_hz, fixed)
    out.update({"pivot_px": (cx, cy), "radius_px": r})
    if radius_m:
        out["px_per_m"] = r / radius_m
    return out


def angle_swing(t, angle_deg, frequency_hz: float, fixed: bool = False) -> dict:
    """A sine fitted to any measured angle against time: a tag's own rotation in the picture, a shaft
    sensor's reading, an angle found by hand. Returns ``frequency_hz``, ``swing_deg``, ``phase_rad``
    (counted from t = 0), ``centre_deg``, ``frames`` and ``residual_deg``."""
    t, angle = np.asarray(t, dtype=float), np.asarray(angle_deg, dtype=float)
    if len(t) < 16:
        raise ValueError("fewer than 16 frames with the mark in them")
    f = frequency_hz if fixed else find_frequency(t, angle, frequency_hz)
    fit = harmonics(t, angle, f)
    return {"frequency_hz": f, "swing_deg": float(fit["amplitude"][0, 0]), "phase_rad": float(fit["phase_rad"][0, 0]),
            "centre_deg": float(fit["mean"][0]), "frames": int(len(t)), "residual_deg": float(fit["residual_rms"][0])}


def camera_offset_ms(t_gyro, rate_dps, t_camera, x_px, y_px, frequency_hz: float) -> dict:
    """How much later the camera saw the swing than the gyroscope on the arm measured it.

    ``t_gyro`` and ``t_camera`` count from the same instant. Both swings are fitted with one frequency
    (the gyroscope's), and the difference of the two phases is turned into time. Over many cycles this
    resolves a small share of a frame, which a single flash cannot. It cannot tell an offset from the
    same offset plus half a period (the camera may look at the arm from either side), so it returns the
    smallest: for clocks already known to agree within a quarter period.
    """
    swing = gyro_swing(t_gyro, rate_dps, frequency_hz)
    f = swing["frequency_hz"]
    seen = tag_swing(t_camera, x_px, y_px, f, fixed=True)
    half = 500.0 / f
    offset = time_offset_ms(seen["phase_rad"], swing["phase_rad"], f)
    offset = (offset + half / 2) % half - half / 2             # either side of the arm: half a period is no difference
    return {"offset_ms": float(offset), "frequency_hz": f, "sensor_swing_deg": swing["swing_deg"],
            "camera_swing_deg": seen["swing_deg"], "frames": seen["frames"], "blind_to_ms": half}


def response(t, command_deg, angle_deg, frequency_hz: float) -> dict:
    """How the arm followed the command at one frequency, from the controller's log with an angle sensor
    on the shaft (``servoshaker.log``): both on the controller's clock.

    Returns ``gain`` (measured amplitude / commanded), ``lag_ms`` and ``lag_deg`` of phase (positive: the
    arm is late), ``swing_deg`` and ``commanded_deg`` (amplitudes), ``third_order`` (share of third-order
    content in the measured angle: the speed limit turning the sine into a triangle) and ``residual_deg``
    (what a sine with its second and third orders leaves: steps, play, noise). Use a stretch of whole
    cycles at full amplitude, after the first cycle. Samples whose measured angle is NaN (readings the
    sensor did not answer) are left out.
    """
    t, command_deg, angle_deg = (np.asarray(x, dtype=float) for x in (t, command_deg, angle_deg))
    ok = np.isfinite(angle_deg)
    t, command_deg, angle_deg = t[ok], command_deg[ok], angle_deg[ok]
    if len(t) < 16:
        raise ValueError("fewer than 16 samples")
    f = find_frequency(t, np.asarray(command_deg, dtype=float), frequency_hz)
    cmd, got = harmonics(t, command_deg, f), harmonics(t, angle_deg, f)
    a_cmd, a_got = float(cmd["amplitude"][0, 0]), float(got["amplitude"][0, 0])
    lag = (float(cmd["phase_rad"][0, 0]) - float(got["phase_rad"][0, 0]) + np.pi) % (2 * np.pi) - np.pi
    return {"frequency_hz": f, "gain": a_got / a_cmd if a_cmd else float("nan"), "lag_deg": float(np.degrees(lag)),
            "lag_ms": float(lag / (2 * np.pi * f) * 1000.0), "swing_deg": a_got, "commanded_deg": a_cmd,
            "third_order": float(got["amplitude"][2, 0] / a_got) if a_got else float("nan"),
            "residual_deg": float(got["residual_rms"][0])}


def against_gravity(sensor_deg, along_g, outward_g=None) -> dict:
    """The shaft sensor against gravity, with the shaft level and the arm at rest at several angles.

    Step the arm with ``to`` over the range in use and hold at each angle; give one value per hold:
    ``sensor_deg``, the shaft sensor's angle (``servoshaker.log.angle_deg`` or the mean of it), and
    ``along_g``, the mean reading of an accelerometer on the arm along the direction of swing, in g.
    At rest that reading is sin of the arm's angle from straight down. With ``outward_g`` (the reading
    along the arm, outward) the angle comes from both axes and does not depend on the accelerometer's
    scale; without it, from ``along_g`` alone, which needs angles well inside 90 degrees.

    Returns ``slope`` (gravity's degrees per sensor degree: 1 for a sensor whose scale is right, -1 for
    one that counts the other way), ``offset_deg`` (where the sensor's zero lies from straight down),
    ``residual_rms_deg`` and ``residual_max_deg`` (what a straight line leaves: the sensor's error of
    shape over this range, with the accelerometer's noise and misalignment in it), ``residual_deg`` (per
    hold) and ``n``.
    """
    sensor, along = np.asarray(sensor_deg, dtype=float), np.asarray(along_g, dtype=float)
    if len(sensor) != len(along) or len(sensor) < 3:
        raise ValueError("at least three holds, one sensor angle and one reading each")
    if outward_g is None:
        gravity = np.degrees(np.arcsin(np.clip(along, -1.0, 1.0)))
    else:
        gravity = np.degrees(np.arctan2(along, -np.asarray(outward_g, dtype=float)))
    slope, offset = np.polyfit(sensor, gravity, 1)
    left = gravity - (offset + slope * sensor)
    return {"slope": float(slope), "offset_deg": float(-offset / slope), "residual_rms_deg": float(np.sqrt(np.mean(left**2))),
            "residual_max_deg": float(np.max(np.abs(left))), "residual_deg": left, "n": int(len(sensor))}


def camera_response(t, led, frequency_hz: float, commanded_deg: float, seconds: float, x_px=None, y_px=None, pivot_px=None,
                    angle_deg=None, sign: int | None = None, cycles_off: float = 1.5) -> dict:
    """How the arm followed the command, from a video alone: a mark on the arm and the sync LED in one picture.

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
    """
    t = np.asarray(t, dtype=float)
    flashes = flash_edges(t, led)
    if not flashes:
        raise ValueError("no flash of the sync LED found in the brightness given")
    scale = 1.0
    if len(flashes) >= 2:
        scale = (flashes[1] - flashes[0]) / seconds
        if abs(scale - 1.0) > 0.02:
            raise ValueError("the two flashes are not one swing apart: wrong swing, or a flash missed")
    on_controller = (t - flashes[0]) / scale
    edge = cycles_off / frequency_hz
    keep = (on_controller >= edge) & (on_controller <= seconds - edge)
    if angle_deg is not None:
        seen = angle_swing(on_controller[keep], np.asarray(angle_deg, dtype=float)[keep], frequency_hz, fixed=True)
    elif x_px is not None and y_px is not None:
        seen = tag_swing(on_controller[keep], np.asarray(x_px, dtype=float)[keep], np.asarray(y_px, dtype=float)[keep], frequency_hz,
                         fixed=True, pivot_px=pivot_px)
    else:
        raise ValueError("give angle_deg, or x_px and y_px")
    phase = seen["phase_rad"] + (np.pi if sign is not None and sign < 0 else 0.0)
    out = {"frequency_hz": frequency_hz, "swing_deg": seen["swing_deg"], "gain": seen["swing_deg"] / commanded_deg,
           "residual_deg": seen["residual_deg"], "frames": seen["frames"], "camera_clock": scale, "flashes": len(flashes)}
    if sign is None:
        lag = (-phase + np.pi / 2) % np.pi - np.pi / 2
        out["blind_to_ms"] = 500.0 / frequency_hz
    else:
        lag = (-phase + np.pi) % (2 * np.pi) - np.pi
    out["lag_deg"], out["lag_ms"] = float(np.degrees(lag)), float(lag / (2 * np.pi * frequency_hz) * 1000.0)
    return out
