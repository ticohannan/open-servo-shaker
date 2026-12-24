# Copyright (c) 2026, Tico Hannan. BSD 3-Clause License, see LICENSE.
"""The servo's response from a video with the sync LED in it, and the arm as a beam."""
import numpy as np
import pytest

from servoshaker import boom, checks, fit, log, practice


def test_flash_times_to_a_share_of_a_frame():
    t = np.arange(0, 4, 1 / 120.0)
    for on in (1.0, 1.0031, 1.0079):
        lit = np.clip((t - on) * 120.0, 0, 1) * (t - 1 / 120.0 < on + 0.1)          # a frame gathers light over the period before its time
        got = fit.flash_edges(t, 20 + 200 * lit)
        assert len(got) == 1 and got[0] == pytest.approx(on, abs=2e-4)
    assert fit.flash_edges(t, np.full(len(t), 20.0)) == []
    assert fit.flash_edges(t, 20 + np.random.default_rng(0).standard_normal(len(t))) == []      # noise is not a flash


@pytest.mark.parametrize("options, hz, deg, sign", [({}, 5.0, 5.0, 1), ({"side": -1, "frequency_hz": 10.0, "amplitude_deg": 3.0}, 10.0, 3.0, -1),
                                                    ({"camera_fps": 60.0, "frequency_hz": 1.0, "amplitude_deg": 30.0, "camera_clock": 0.9995}, 1.0, 30.0, 1)])
def test_response_from_a_video(options, hz, deg, sign):
    made = practice.make_camera_run(**options)
    cam, truth = made["camera"], made["truth"]
    got = checks.camera_response(cam["t"], cam["led"], hz, deg, truth["seconds"], angle_deg=cam["angle_deg"], sign=sign)
    assert got["flashes"] == 2 and got["camera_clock"] == pytest.approx(truth["camera_clock"], abs=2e-5)       # the camera's clock error is found
    assert got["gain"] == pytest.approx(truth["follow"], abs=0.005) and got["lag_ms"] == pytest.approx(1000 * truth["lag_s"], abs=0.3)
    by_position = checks.camera_response(cam["t"], cam["led"], hz, deg, truth["seconds"], x_px=cam["x_px"], y_px=cam["y_px"],
                                         pivot_px=truth["pivot_px"], sign=sign)
    assert by_position["gain"] == pytest.approx(truth["follow"], abs=0.005) and by_position["lag_ms"] == pytest.approx(got["lag_ms"], abs=0.2)


def test_what_a_video_cannot_tell():
    made = practice.make_camera_run(side=-1, frequency_hz=10.0, amplitude_deg=3.0)
    cam, truth = made["camera"], made["truth"]
    blind = checks.camera_response(cam["t"], cam["led"], 10.0, 3.0, truth["seconds"], angle_deg=cam["angle_deg"])
    assert blind["blind_to_ms"] == 50.0 and blind["lag_ms"] == pytest.approx(30.0 - 50.0, abs=0.3)   # without the side: half a period off
    # a short arc does not fix its own circle: without the pivot the amplitude is wrong, and the docs say so
    loose = checks.tag_swing(cam["t"], cam["x_px"], cam["y_px"], 10.0)
    assert abs(loose["radius_px"] - 220.0) > 20.0
    with pytest.raises(ValueError):
        checks.camera_response(cam["t"], np.full(len(cam["t"]), 20.0), 10.0, 3.0, truth["seconds"], angle_deg=cam["angle_deg"])
    with pytest.raises(ValueError):
        checks.camera_response(cam["t"], cam["led"], 10.0, 3.0, truth["seconds"])
    with pytest.raises(ValueError):                      # the flashes of some other swing
        checks.camera_response(cam["t"], cam["led"], 10.0, 3.0, truth["seconds"] / 2, angle_deg=cam["angle_deg"])


def test_log_gives_the_time_a_swing_ran():
    swing = log.parse(practice.make_swing(seconds=10.0)["log"])["swings"][0]
    assert swing["k_done"] == 4499 and swing["ran_s"] == pytest.approx(2999 / 299.985)
    assert "k_done" not in log.parse(practice.make_swing(seconds=10.0)["log"][:2000])["swings"][0]


def test_boom_against_hand_calculation():
    # aluminium bar 12.7 x 3.2 mm, 0.10 m, 30 g at the end, wide side along the swing
    b = boom.boom(0.10, 0.0127, 0.0032, "aluminium 6061-T6", 0.030)
    second_moment = 0.0032 * 0.0127**3 / 12
    mass = 2700 * 0.10 * 0.0127 * 0.0032
    by_hand = np.sqrt(3 * 68.9e9 * second_moment / (0.10**3 * (0.030 + 33 / 140 * mass))) / (2 * np.pi)
    assert b["mass_kg"] == pytest.approx(mass) and b["bending_hz"] == pytest.approx(by_hand) and b["bending_hz"] == pytest.approx(296, abs=1)
    assert b["bending_hz_across"] == pytest.approx(b["bending_hz"] * 0.0032 / 0.0127)          # the thin way is softer in proportion
    assert b["inertia_kgm2"] == pytest.approx(0.030 * 0.01 + mass * 0.01 / 3)
    # without a tip mass the estimate is within 2 % of the exact first mode of a clamped beam, 3.516 sqrt(EI / m L^3) / 2 pi
    bare = boom.boom(0.10, 0.0127, 0.0032, "aluminium 6061-T6", 0.0)
    assert bare["bending_hz"] == pytest.approx(3.516 * np.sqrt(68.9e9 * second_moment / (mass * 0.10**3)) / (2 * np.pi), rel=0.02)
    load = boom.swing_load(0.10, 0.0127, 0.0032, "aluminium 6061-T6", 0.030, 5.0, 5.0)
    alpha = np.radians(5.0) * (2 * np.pi * 5.0) ** 2
    assert load["torque_nm"] == pytest.approx(b["inertia_kgm2"] * alpha) and load["torque_kgcm"] == pytest.approx(0.296, abs=0.001)
    assert load["stress_pa"] == pytest.approx(load["torque_nm"] * 0.00635 / second_moment) and load["margin"] > 500
    # a point load alone bends the tip by F L^3 / 3EI
    light = {"e_pa": 68.9e9, "density": 1e-9}
    assert boom.swing_load(0.10, 0.0127, 0.0032, light, 0.030, 5.0, 5.0)["tip_flex_m"] == pytest.approx(
        0.030 * alpha * 0.10 * 0.10**3 / (3 * 68.9e9 * second_moment), rel=1e-6)
    assert "margin" not in boom.swing_load(0.10, 0.0127, 0.0032, light, 0.030, 5.0, 5.0)
    assert boom.boom(0.30, 0.015, 0.005, "PLA, printed solid", 0.030)["bending_hz"] == pytest.approx(18.0, abs=0.1)   # too soft for a long boom
