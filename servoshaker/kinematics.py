# Copyright (c) 2026, Tico Hannan. BSD 3-Clause License, see LICENSE.
"""What a sensor on a swinging arm reads, from geometry alone.

With the sensor at radius r and the angle theta(t) = centre + A sin(2 pi f t):

    rotation rate about the shaft      theta'                       (gyroscope)
    along the arm's direction of swing r theta'' (+ g sin theta in a vertical plane)
    along the arm, outward             -r theta'^2 (- g cos theta in a vertical plane)

In a vertical plane the swing term and the gravity term along the direction of swing oppose each other
and cancel at the arm's own pendulum frequency, sqrt(g / r) / (2 pi) (1.58 Hz at 0.10 m, calculated):
swing well above or below it, or in a horizontal plane.
"""

from __future__ import annotations

import numpy as np

G = 9.80665     # m/s² per g (standard gravity, by definition)


def pendulum_hz(radius_m: float) -> float:
    """The frequency at which, in a vertical plane, the reading along the direction of swing vanishes."""
    return float(np.sqrt(G / radius_m) / (2 * np.pi))


def expected(t, radius_m: float, amplitude_deg: float, frequency_hz: float, plane: str = "vertical", phase_rad: float = 0.0,
             centre_deg: float = 0.0) -> dict:
    """What a sensor at ``radius_m`` reads while the arm swings: arrays over the times ``t``.

    ``angle_deg`` (from straight down in a vertical plane), ``rate_dps`` about the shaft, and the
    accelerometer's reading in g along three axes of the arm: ``radial_g`` (outward from the shaft),
    ``tangential_g`` (the direction of increasing angle) and ``axial_g`` (along the shaft). ``plane``:
    ``"vertical"`` (shaft horizontal, the arm hangs) or ``"horizontal"`` (shaft vertical and pointing up).
    """
    if plane not in ("vertical", "horizontal"):
        raise ValueError("plane must be 'vertical' or 'horizontal'")
    t = np.asarray(t, dtype=float)
    w, a = 2 * np.pi * frequency_hz, np.radians(amplitude_deg)
    arg = w * t + phase_rad
    theta = np.radians(centre_deg) + a * np.sin(arg)
    rate, accel = a * w * np.cos(arg), -a * w * w * np.sin(arg)
    radial, tangential = -radius_m * rate**2 / G, radius_m * accel / G
    if plane == "vertical":
        radial, tangential, axial = radial - np.cos(theta), tangential + np.sin(theta), np.zeros_like(t)
    else:
        axial = np.ones_like(t)
    return {"angle_deg": np.degrees(theta), "rate_dps": np.degrees(rate), "radial_g": radial, "tangential_g": tangential,
            "axial_g": axial}


def servo_limits(amplitude_deg: float, frequency_hz: float, servo_speed_dps: float = 460.0, margin: float = 0.65) -> dict:
    """Can a servo make this swing? The swing's fastest rate against the servo's speed without load
    (default 460 deg/s: calculated from the 0.13 s per 60 degrees at 5 V in the DS3235 data sheet, copy in
    datasheets/ds3235/), and the highest frequency at which this amplitude stays within ``margin`` of it
    (assumed: the arm is a load; 0.65 of 460 is the 300 deg/s the firmware refuses above). Near the limit
    the swing turns from a sine into a triangle, which a fit shows as third-order content."""
    peak = 2 * np.pi * frequency_hz * amplitude_deg
    return {"peak_rate_dps": float(peak), "servo_speed_dps": servo_speed_dps, "within": bool(peak <= margin * servo_speed_dps),
            "highest_frequency_hz": float(margin * servo_speed_dps / (2 * np.pi * amplitude_deg)) if amplitude_deg else float("inf")}


def swing_summary(radius_m: float, amplitude_deg: float, frequency_hz: float) -> dict:
    """The peak values of one swing with the shaft vertical: for choosing a boom, an amplitude and a frequency."""
    w, a = 2 * np.pi * frequency_hz, np.radians(amplitude_deg)
    return {"tangential_g": float(radius_m * a * w * w / G), "radial_g": float(radius_m * (a * w) ** 2 / G),
            "peak_rate_dps": float(amplitude_deg * w), "pendulum_hz": pendulum_hz(radius_m)}
