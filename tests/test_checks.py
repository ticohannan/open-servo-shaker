# Copyright (c) 2026, Tico Hannan. BSD 3-Clause License, see LICENSE.
"""The checks against a made-up swing whose content is known."""
import numpy as np
import pytest

from servoshaker import checks, log, practice


@pytest.fixture(scope="module")
def swing():
    return practice.make_swing(radius_m=0.15, amplitude_deg=30.0, frequency_hz=1.0, seconds=12.0, plane="vertical", acc_scale=1.05)


def test_imu_on_the_arm_checks_itself(swing):
    imu, truth = swing["imu"], swing["truth"]
    result = checks.check_imu(imu["t"], imu["acc_g"], imu["gyro_dps"], radius_m=truth["radius_m"], frequency_hz=1.02)
    assert result["frequency_hz"] == pytest.approx(truth["frequency_hz"], abs=2e-3)
    assert result["swing_deg"] == pytest.approx(truth["swing_deg"], rel=0.01)          # the real swing, not the command
    assert result["third_order"] < 0.01 and result["pendulum_hz"] == pytest.approx(1.287, abs=1e-3)
    assert checks.row(result, "along the swing, at f")["ratio"] == pytest.approx(1.0, abs=0.02)
    assert checks.row(result, "along the arm, at 2f")["ratio"] == pytest.approx(1.0, abs=0.03)
    assert checks.row(result, "along the arm, mean")["ratio"] == pytest.approx(1.0, abs=0.005)
    wrong = checks.check_imu(imu["t"], imu["acc_g"], imu["gyro_dps"], radius_m=2 * truth["radius_m"], frequency_hz=1.0)
    assert abs(checks.row(wrong, "along the swing, at f")["ratio"] - 1.0) > 0.3          # a wrong radius shows
    flipped = checks.check_imu(imu["t"], imu["acc_g"], imu["gyro_dps"], radius_m=truth["radius_m"], frequency_hz=1.0, radial="-x")
    assert checks.row(flipped, "along the arm, mean")["ratio"] == pytest.approx(-1.0, abs=0.01)    # and so does an axis the wrong way round
    with pytest.raises(ValueError):
        checks.check_imu(imu["t"][:10], imu["acc_g"][:10], imu["gyro_dps"][:10], radius_m=0.15, frequency_hz=1.0)


def test_accelerometer_against_the_swing_seen_elsewhere(swing):
    acc, truth = swing["accelerometer"], swing["truth"]
    result = checks.check_accelerometer(acc["t"], acc["acc_g"], truth["radius_m"], truth["swing_deg"], 1.0)
    assert checks.row(result, "along the swing, at f")["ratio"] == pytest.approx(truth["acc_scale"], abs=0.02)      # reads 5 % high: found
    assert checks.row(result, "along the arm, mean")["ratio"] == pytest.approx(truth["acc_scale"], abs=0.01)


def test_camera_sees_the_same_swing_and_its_delay(swing):
    cam, imu, truth = swing["camera"], swing["imu"], swing["truth"]
    seen = checks.tag_swing(cam["t"], cam["x_px"], cam["y_px"], 1.0, radius_m=truth["radius_m"])
    assert seen["frames"] > 300 and seen["swing_deg"] == pytest.approx(truth["swing_deg"], rel=0.02)
    assert seen["radius_px"] == pytest.approx(truth["radius_px"], rel=0.02)
    assert seen["pivot_px"] == pytest.approx(truth["pivot_px"], abs=4.0)
    assert seen["px_per_m"] == pytest.approx(truth["radius_px"] / truth["radius_m"], rel=0.02) and seen["residual_deg"] < 0.5
    offset = checks.camera_offset_ms(imu["t"], imu["gyro_dps"][:, 2], cam["t"], cam["x_px"], cam["y_px"], 1.0)
    assert offset["offset_ms"] == pytest.approx(1000 * truth["camera_late_s"], abs=2.0)       # a small share of a frame
    assert offset["camera_swing_deg"] == pytest.approx(offset["sensor_swing_deg"], rel=0.02)
    with pytest.raises(ValueError):
        checks.tag_swing(cam["t"][:5], cam["x_px"][:5], cam["y_px"][:5], 1.0)


def test_short_swing_at_five_hertz_in_a_horizontal_plane():
    made = practice.make_swing()                         # 5 degrees at 5 Hz, 0.10 m, shaft vertical
    imu, truth = made["imu"], made["truth"]
    result = checks.check_imu(imu["t"], imu["acc_g"], imu["gyro_dps"], truth["radius_m"], 5.0, plane="horizontal")
    assert result["swing_deg"] == pytest.approx(4.5, rel=0.01) and result["pendulum_hz"] is None
    along = checks.row(result, "along the swing, at f")
    assert along["expected"] == pytest.approx(0.79, abs=0.01) and along["ratio"] == pytest.approx(1.0, abs=0.02)


def test_controller_log_and_servo_response():
    made = practice.make_swing(seconds=10.0)
    truth = made["truth"]
    parsed = log.parse(made["log"])
    assert parsed["info"]["board"] == "practice" and parsed["info"]["update_hz"] == pytest.approx(299.985)
    assert parsed["info"]["version"] == "0.1" and parsed["notes"] == ["done k=4499"]
    (swing,) = parsed["swings"]
    assert (swing["amplitude_deg"], swing["frequency_hz"], swing["seconds"], swing["k0"], swing["log_every"]) == (5.0, 5.0, 10.0, 1500, 3)
    assert len(swing["k"]) == 1000 and swing["t_s"][0] == 0.0 and swing["t_s"][1] == pytest.approx(3 / 299.985)
    assert np.abs(swing["cmd_deg"]).max() == pytest.approx(5.0, abs=0.01) and swing["pulse_us"].max() == pytest.approx(1555.6, abs=0.1)
    keep = log.steady(swing)
    angle = log.angle_deg(swing["angle_raw"][keep])
    got = checks.response(swing["t_s"][keep], swing["cmd_deg"][keep], angle, 5.0)
    assert got["gain"] == pytest.approx(truth["follow"], abs=0.01)                 # the arm reaches 90 % of the command
    assert got["lag_ms"] == pytest.approx(1000 * truth["lag_s"], abs=0.5)          # and is 30 ms late
    assert got["third_order"] < 0.02 and got["residual_deg"] < 0.05                # 12 bits a turn: 0.088 degree steps
    with pytest.raises(ValueError):
        log.angle_deg([-1, -1, -1])
    # a log cut off mid-line, and lines before any swing, do no harm
    cut = log.parse("garbage\n12,0.1\n" + made["log"][: len(made["log"]) // 2])
    assert len(cut["swings"]) == 1 and 400 < len(cut["swings"][0]["k"]) < 520
