# Copyright (c) 2026, Tico Hannan. BSD 3-Clause License, see LICENSE.
"""Kinematics and fits against hand calculation."""
import numpy as np
import pytest

import servoshaker as ss
from servoshaker import fit


def test_kinematics_against_hand_calculation():
    t = np.arange(0, 20, 1 / 500.0)
    r, a_deg, f = 0.15, 30.0, 1.0
    a, w = np.radians(a_deg), 2 * np.pi * f
    flat = ss.expected(t, r, a_deg, f, "horizontal")
    assert np.allclose(flat["axial_g"], 1.0) and np.abs(flat["rate_dps"]).max() == pytest.approx(a_deg * w, rel=1e-4)
    assert fit.harmonics(t, flat["tangential_g"], f)["amplitude"][0, 0] == pytest.approx(r * a * w * w / ss.G, rel=1e-6)
    centripetal = fit.harmonics(t, flat["radial_g"], f)
    assert centripetal["mean"][0] == pytest.approx(-r * a * a * w * w / 2 / ss.G, rel=1e-6)       # always toward the shaft
    assert centripetal["amplitude"][1, 0] == pytest.approx(r * a * a * w * w / 2 / ss.G, rel=1e-6)
    hanging = ss.expected(np.array([0.0]), r, 0.0, f, "vertical")
    assert hanging["radial_g"][0] == pytest.approx(-1.0) and hanging["tangential_g"][0] == pytest.approx(0.0)
    # in a vertical plane the reading along the swing vanishes at the arm's own pendulum frequency (small swing)
    f0 = ss.pendulum_hz(r)
    assert f0 == pytest.approx(1.2869, abs=1e-3)
    still = ss.expected(t, r, 2.0, f0, "vertical")
    assert np.abs(still["tangential_g"]).max() < 1e-4
    with pytest.raises(ValueError):
        ss.expected(t, r, a_deg, f, "sideways")


def test_fits_and_limits():
    t = np.arange(0, 20, 1 / 500.0)
    rate = ss.expected(t, 0.15, 30.0, 1.0, "horizontal")["rate_dps"]
    assert fit.find_frequency(t, rate, 1.04) == pytest.approx(1.0, abs=2e-3)
    cx, cy, radius = fit.fit_circle(3 + 5 * np.cos(np.linspace(0, 1, 20)), -2 + 5 * np.sin(np.linspace(0, 1, 20)))
    assert (cx, cy, radius) == pytest.approx((3.0, -2.0, 5.0), abs=1e-6)
    assert fit.time_offset_ms(0.0, 2 * np.pi * 0.05, 1.0) == pytest.approx(50.0)
    limits = ss.servo_limits(30.0, 1.0)
    assert limits["within"] and limits["peak_rate_dps"] == pytest.approx(188.5, abs=0.1) and limits["servo_speed_dps"] == 460.0
    assert not ss.servo_limits(45.0, 2.0)["within"]
    assert ss.servo_limits(5.0, 5.0)["highest_frequency_hz"] == pytest.approx(9.5, abs=0.1)


def test_operating_points_in_the_guide():
    """The table in docs/guide.md, section 2."""
    for radius, amplitude, hz, g, dps in [(0.05, 5, 5, 0.44, 157), (0.10, 5, 5, 0.88, 157), (0.05, 3, 10, 1.05, 188),
                                          (0.10, 30, 1, 0.21, 188), (0.30, 30, 1, 0.63, 188), (0.30, 30, 0.5, 0.16, 94)]:
        s = ss.swing_summary(radius, amplitude, hz)
        assert s["tangential_g"] == pytest.approx(g, abs=0.006) and s["peak_rate_dps"] == pytest.approx(dps, abs=0.6)
    assert [round(ss.pendulum_hz(r), 2) for r in (0.05, 0.10, 0.30)] == [2.23, 1.58, 0.91]
