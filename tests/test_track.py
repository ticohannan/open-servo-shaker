# Copyright (c) 2026, Tico Hannan. BSD 3-Clause License, see LICENSE.
"""The arm frame by frame: its angle two ways, against the command, and how it arrives after a move."""
import numpy as np
import pytest

from servoshaker import practice, track


def test_arm_track_gives_the_angle_two_ways():
    made = practice.make_camera_run(camera_fps=60.0, frequency_hz=1.0, amplitude_deg=30.0)
    cam, truth = made["camera"], made["truth"]
    arm = track.arm_track(cam["t"], cam["x_px"], cam["y_px"], turn_deg=cam["angle_deg"], radius_m=0.10)
    swing = truth["follow"] * truth["commanded_deg"]
    assert arm["pivot_px"] == pytest.approx(truth["pivot_px"], abs=1.0) and arm["radius_px"] == pytest.approx(220.0, abs=1.0)
    assert arm["frame_s"] == pytest.approx(truth["camera_clock"] / 60.0, rel=1e-3)
    assert arm["angle_deg"].max() == pytest.approx(swing, abs=0.3) and arm["angle_deg"].min() == pytest.approx(-swing, abs=0.3)
    assert np.abs(arm["turn_deg"] - arm["angle_deg"]).max() < 0.5           # the tag's own turning says the same
    assert arm["twist_deg"].std() < 0.1 and np.abs(arm["off_arc_mm"]).max() < 0.3        # a stiff arm on a sound pivot
    assert np.abs(arm["rate_dps"]).max() == pytest.approx(swing * 2 * np.pi * 1.0, rel=0.1)
    # an arm that bends and a tag that is not stiff with the shaft both show
    t = cam["t"]
    cx, cy = truth["pivot_px"]
    stretch = 1.0 + 0.01 * np.sin(2 * np.pi * 2.0 * t)
    bent = track.arm_track(t, cx + (cam["x_px"] - cx) * stretch, cy + (cam["y_px"] - cy) * stretch,
                           turn_deg=cam["angle_deg"] + 0.5 * np.sin(2 * np.pi * 2.0 * t), pivot_px=truth["pivot_px"], radius_m=0.10)
    assert bent["off_arc_mm"].std() == pytest.approx(0.01 * 100.0 / np.sqrt(2), rel=0.1)     # 1 % of 100 mm, as a sine
    assert bent["twist_deg"].std() == pytest.approx(0.5 / np.sqrt(2), rel=0.1)
    # out of its plane, where the camera gives a distance
    wobble = track.arm_track(t, cam["x_px"], cam["y_px"], z_mm=300.0 + 2.0 * np.sin(2 * np.pi * t))
    assert wobble["out_of_plane_mm"].max() == pytest.approx(2.0, abs=0.05) and "turn_deg" not in wobble


def test_a_short_arc_needs_the_pivot():
    made = practice.make_camera_run()                                        # 5 degrees at 5 Hz
    cam, truth = made["camera"], made["truth"]
    swing = truth["follow"] * truth["commanded_deg"]
    known = track.arm_track(cam["t"], cam["x_px"], cam["y_px"], turn_deg=cam["angle_deg"], pivot_px=truth["pivot_px"])
    assert known["angle_deg"].max() == pytest.approx(swing, abs=0.15) and known["twist_deg"].std() < 0.1
    loose = track.arm_track(cam["t"], cam["x_px"], cam["y_px"], turn_deg=cam["angle_deg"])
    assert abs(loose["radius_px"] - 220.0) > 20.0                            # its own circle is not found
    assert np.ptp(loose["turn_deg"]) == pytest.approx(2 * swing, abs=0.4)    # the tag's turning does not need it
    with pytest.raises(ValueError):
        track.arm_track(cam["t"][:5], cam["x_px"][:5], cam["y_px"][:5])


def test_against_the_command_on_another_clock():
    made = practice.make_camera_run()
    cam, truth = made["camera"], made["truth"]
    tc = np.arange(0.0, truth["seconds"], 1.0 / 300.0)                       # the controller's log of the swing
    command = truth["commanded_deg"] * np.sin(2 * np.pi * truth["frequency_hz"] * tc)
    arm = track.arm_track(cam["t"], cam["x_px"], cam["y_px"], pivot_px=truth["pivot_px"])
    got = track.against_command(cam["t"], arm["angle_deg"], tc, command)
    assert got["gain"] == pytest.approx(truth["follow"], abs=0.02)           # the arm reaches 90 % of the command
    # the frames begin a second before the swing, and the arm is 30 ms late: the shift holds both
    assert got["shift_s"] == pytest.approx(1.0 + truth["lag_s"], abs=0.01)
    assert got["error_rms_deg"] < 0.5 and len(got["t"]) == len(got["error_deg"]) > 4 * 1000
    by_turn = track.against_command(cam["t"], cam["angle_deg"], tc, command)
    assert by_turn["gain"] == pytest.approx(got["gain"], abs=0.01) and by_turn["offset_deg"] == pytest.approx(12.0, abs=0.2)
    # an arm that follows the size but not the shape: the error says so
    clipped = np.clip(arm["angle_deg"], -2.0, 2.0)
    assert track.against_command(cam["t"], clipped, tc, command)["error_rms_deg"] > 1.4 * got["error_rms_deg"]
    with pytest.raises(ValueError):
        track.against_command(cam["t"], arm["angle_deg"], tc[:30], command[:30])         # a tenth of a second of command


def test_moves_between_rests():
    made = practice.make_moves()
    truth = made["truth"]
    rows = track.moves(made["t"], made["angle_deg"])
    assert [round(r["move_deg"]) for r in rows] == [round(m["move_deg"]) for m in truth["moves"]] == [30, -50, 30]
    for row, known in zip(rows, truth["moves"]):
        assert row["frame_s"] == pytest.approx(truth["frame_s"]) and row["to_deg"] - row["from_deg"] == pytest.approx(known["move_deg"], abs=0.1)
        assert row["overshoot_percent"] == pytest.approx(known["overshoot_percent"], abs=0.5)
        assert row["peak_dps"] == pytest.approx(known["peak_dps"], rel=0.1)
        assert row["rise_s"] == pytest.approx(0.8 * abs(known["move_deg"]) / truth["move_dps"], rel=0.1)     # the sketch's slow rate
        assert row["rise_s"] < row["settle_s"] < abs(known["move_deg"]) / truth["move_dps"] + 0.6
    assert rows[0]["overshoot_percent"] > 1.0                                # this made-up arm runs past the end
    assert track.moves(made["t"], made["angle_deg"], min_move_deg=100.0) == []
    # the command of the same record, against the arm: one shape, so one shift
    got = track.against_command(made["t"], made["angle_deg"], made["t_command"], made["command_deg"], max_shift_s=1.0)
    assert got["gain"] == pytest.approx(1.0, abs=0.01) and abs(got["shift_s"]) < 0.05
