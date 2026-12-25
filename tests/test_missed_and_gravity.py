# Copyright (c) 2026, Tico Hannan. BSD 3-Clause License, see LICENSE.
"""Readings the sensor did not answer, the shaft sensor against gravity, and the plot of a bench table."""

import numpy as np
import pytest

from servoshaker import bench, checks, log


def test_missed_readings_are_left_out_not_fatal():
    t = np.arange(3000) / 100.0
    command = 5.0 * np.sin(2 * np.pi * 2.0 * t)
    true = 0.9 * 5.0 * np.sin(2 * np.pi * 2.0 * (t - 0.030))
    raw = np.round((true + 359.0) / 360.0 * 4096).astype(int) % 4096        # crosses the sensor's zero
    missed = np.zeros(len(t), dtype=bool)
    missed[::37] = True
    raw[missed] = -1
    deg = log.angle_deg(raw)
    assert np.isnan(deg[missed]).all() and np.isfinite(deg[~missed]).all()
    got = checks.response(t, command, deg, 2.0)
    assert abs(got["gain"] - 0.9) < 0.005 and abs(got["lag_ms"] - 30.0) < 0.5
    with pytest.raises(ValueError):
        log.angle_deg(np.full(10, -1))


def test_against_gravity():
    rng = np.random.default_rng(3)
    arm = np.arange(-40.0, 41.0, 10.0)                                       # from straight down
    sensor = 1.02 * (arm - 12.0) + 0.05 * np.sin(np.radians(4 * arm))        # 2 % scale error, a zero 12 degrees off, a ripple
    along, outward = np.sin(np.radians(arm)) + rng.normal(0, 0.001, len(arm)), -np.cos(np.radians(arm))
    for got in (checks.against_gravity(sensor, along), checks.against_gravity(sensor, along, outward)):
        assert abs(got["slope"] - 1 / 1.02) < 0.003 and abs(got["offset_deg"] + 12.0 * 1.02) < 0.3
        assert got["residual_max_deg"] < 0.2 and got["n"] == len(arm)
    assert checks.against_gravity(-sensor, along)["slope"] < 0                # a sensor that counts the other way


def test_bench_plot(tmp_path):
    pytest.importorskip("matplotlib")
    rows = [{"amplitude_deg": a, "frequency_hz": f, "gain": 1.0 / (1 + (f / 8.0) ** 2), "lag_ms": 25.0 + f} for a in (3.0, 5.0) for f in (0.5, 1.0, 2.0, 5.0)]
    rows.append({"amplitude_deg": 5.0, "frequency_hz": 10.0, "note": "refused"})
    bench.plot(rows, tmp_path / "response.svg")
    assert (tmp_path / "response.svg").stat().st_size > 2000
    with pytest.raises(ValueError):
        bench.plot([{"note": "refused"}], tmp_path / "none.svg")
