# Copyright (c) 2026, Tico Hannan. BSD 3-Clause License, see LICENSE.
"""A made-up swing whose content is known, for trying the checks without hardware."""

from __future__ import annotations

import numpy as np

from .kinematics import expected


def make_swing(radius_m: float = 0.10, amplitude_deg: float = 5.0, frequency_hz: float = 5.0, seconds: float = 20.0,
               plane: str = "horizontal", follow: float = 0.9, lag_s: float = 0.03, camera_late_s: float = 0.06,
               acc_scale: float = 1.0, sensor_hz: float = 480.0, camera_fps: float = 60.0, update_hz: float = 299.985,
               log_every: int = 3, us_per_deg: float = 2000.0 / 180.0, seed: int = 0) -> dict:
    """A swing as the sensors, a camera and the controller would record it.

    The arm reaches ``follow`` times the commanded amplitude and lags the command by ``lag_s`` (as a
    servo does); the accelerometer reads ``acc_scale`` times the truth; the camera's times are
    ``camera_late_s`` late. Sensor axes: x outward along the arm, y in the direction of swing, z along
    the shaft. Every array is marked made-up by the key ``simulated``.

    Returns ``imu`` (``t``, ``acc_g``, ``gyro_dps``), ``accelerometer`` (``t``, ``acc_g``), ``camera``
    (``t``, ``x_px``, ``y_px``), ``log`` (the controller's text, with a 12-bit shaft sensor) and ``truth``.
    """
    rng = np.random.default_rng(seed)
    swing_deg, phase = follow * amplitude_deg, -2 * np.pi * frequency_hz * lag_s
    truth = {"radius_m": radius_m, "commanded_deg": amplitude_deg, "swing_deg": swing_deg, "frequency_hz": frequency_hz,
             "plane": plane, "follow": follow, "lag_s": lag_s, "camera_late_s": camera_late_s, "acc_scale": acc_scale,
             "pivot_px": (320.0, 40.0), "radius_px": 220.0, "seconds": seconds}

    t = np.arange(int(seconds * sensor_hz)) / sensor_hz
    m = expected(t, radius_m, swing_deg, frequency_hz, plane, phase)
    xyz = np.stack([m["radial_g"], m["tangential_g"], m["axial_g"]], axis=1)
    gyro = np.stack([np.zeros_like(t), np.zeros_like(t), m["rate_dps"]], axis=1)
    imu = {"t": t, "acc_g": xyz + 0.002 * rng.standard_normal(xyz.shape), "gyro_dps": gyro + 0.05 * rng.standard_normal(gyro.shape)}
    accelerometer = {"t": t, "acc_g": acc_scale * xyz + 0.001 * rng.standard_normal(xyz.shape)}

    tc = np.arange(int(seconds * camera_fps)) / camera_fps
    theta = np.radians(expected(tc, radius_m, swing_deg, frequency_hz, plane, phase)["angle_deg"])
    camera = {"t": tc + camera_late_s, "x_px": truth["pivot_px"][0] + truth["radius_px"] * np.sin(theta) + 0.1 * rng.standard_normal(len(tc)),
              "y_px": truth["pivot_px"][1] + truth["radius_px"] * np.cos(theta) + 0.1 * rng.standard_normal(len(tc))}

    k0 = 1500
    k = np.arange(0, int(seconds * update_hz), log_every)
    tk = k / update_hz
    ramp = np.clip(np.minimum(tk * frequency_hz, (seconds - tk) * frequency_hz), 0.0, 1.0)
    cmd = ramp * amplitude_deg * np.sin(2 * np.pi * frequency_hz * tk)
    arm = ramp * swing_deg * np.sin(2 * np.pi * frequency_hz * tk + phase)
    raw = np.round((2048 + arm * 4096 / 360.0) % 4096).astype(int)
    lines = [f"# open-servo-shaker 0.1 board=practice update_hz={update_hz:.4f} us_per_deg={us_per_deg:.3f} angle=as5600",
             f"# swing {amplitude_deg:.2f} deg at {frequency_hz:.4f} Hz for {seconds:.1f} s, k0={k0} every={log_every}",
             "k,cmd_deg,pulse_us,angle_raw"]
    lines += [f"{k0 + a},{b:.3f},{1500 + us_per_deg * b:.1f},{c}" for a, b, c in zip(k, cmd, raw)]
    lines.append(f"# done k={k0 + int(seconds * update_hz)}")
    return {"simulated": True, "imu": imu, "accelerometer": accelerometer, "camera": camera, "log": "\n".join(lines) + "\n",
            "truth": truth}


def make_camera_run(amplitude_deg: float = 5.0, frequency_hz: float = 5.0, seconds: float = 20.0, follow: float = 0.9,
                    lag_s: float = 0.03, camera_fps: float = 120.0, camera_clock: float = 1.0002, camera_start_s: float = 3.7,
                    side: int = 1, update_hz: float = 299.985, seed: int = 0) -> dict:
    """A video of a swing as a phone would record it, reduced to what ``checks.camera_response`` takes:
    frame times on the camera's own clock (which starts ``camera_start_s`` before the swing and runs
    ``camera_clock`` times as fast as the controller's), the mark's position, and the sync LED's
    brightness with its two flashes. The arm grows into the swing over the first cycle and out of it
    over the last, reaches ``follow`` times the command and lags it by ``lag_s``. ``side``: -1 for a
    camera that looks at the arm from behind. Returns ``camera`` (``t``, ``x_px``, ``y_px``, ``led``, and
    ``angle_deg``, the tag's own rotation in the picture) and ``truth``."""
    rng = np.random.default_rng(seed)
    total = round(seconds * update_hz) / update_hz                   # the swing ends on a whole pulse
    tc = np.arange(-1.0, total + 1.0, 1.0 / camera_fps)              # controller time of each frame
    ramp = np.clip(np.minimum(tc * frequency_hz, (total - tc) * frequency_hz), 0.0, 1.0)
    theta = np.radians(side * ramp * follow * amplitude_deg * np.sin(2 * np.pi * frequency_hz * (tc - lag_s)))
    pivot, radius = (320.0, 40.0), 220.0
    lit = ((tc >= 0) & (tc < 0.1)) | ((tc >= total) & (tc < total + 0.1))
    # a frame gathers light over the period before its time: the frame in which the LED comes on is partly lit
    before = tc - 1.0 / camera_fps
    share = np.clip((tc - np.where(tc >= total, total, 0.0)) * camera_fps, 0.0, 1.0)
    partly = ((before < 0) & (tc >= 0)) | ((before < total) & (tc >= total))
    led = 20.0 + 200.0 * np.where(partly, share, lit.astype(float)) + rng.standard_normal(len(tc))
    camera = {"t": camera_start_s + (tc + 1.0) * camera_clock, "x_px": pivot[0] + radius * np.sin(theta) + 0.1 * rng.standard_normal(len(tc)),
              "y_px": pivot[1] + radius * np.cos(theta) + 0.1 * rng.standard_normal(len(tc)), "led": led,
              "angle_deg": 12.0 + np.degrees(theta) + 0.05 * rng.standard_normal(len(tc))}
    return {"simulated": True, "camera": camera,
            "truth": {"commanded_deg": amplitude_deg, "frequency_hz": frequency_hz, "seconds": total, "follow": follow, "lag_s": lag_s,
                      "camera_clock": camera_clock, "side": side, "pivot_px": pivot}}


def make_moves(targets_deg=(0.0, 30.0, -20.0, 10.0), hold_s: float = 2.0, move_dps: float = 60.0, camera_fps: float = 120.0,
               natural_hz: float = 6.0, damping: float = 0.4, noise_deg: float = 0.02, seed: int = 0) -> dict:
    """A record of the arm going from angle to angle as the sketch's ``to <deg>`` does it, for
    ``track.moves``: the command ramps at ``move_dps`` and then holds for ``hold_s``; the arm answers like
    a mass on a spring with ``natural_hz`` and ``damping``, so it runs past the end of each ramp and
    settles. Returns ``t`` and ``angle_deg`` as a camera at ``camera_fps`` would give them, the command
    (``t_command``, ``command_deg``), and the truth: per move its size, the overshoot and the peak rate
    of the made-up arm, read from the calculation itself at 5000 steps a second."""
    rng = np.random.default_rng(seed)
    dt = 1.0 / 5000.0
    command = [np.full(int(round(0.5 / dt)), float(targets_deg[0]))]
    for a, b in zip(targets_deg[:-1], targets_deg[1:]):
        ramp = np.linspace(a, b, max(int(round(abs(b - a) / move_dps / dt)), 2))
        command += [ramp, np.full(int(round(hold_s / dt)), float(b))]
    command = np.concatenate(command)
    t_fine = np.arange(len(command)) * dt
    wn = 2 * np.pi * natural_hz
    angle, x, v = np.empty(len(command)), float(targets_deg[0]), 0.0
    for k, c in enumerate(command):                    # the arm: x'' = wn^2 (c - x) - 2 z wn x'
        v += (wn * wn * (c - x) - 2 * damping * wn * v) * dt
        x += v * dt
        angle[k] = x
    truth_moves, at = [], int(round(0.5 / dt))
    for a, b in zip(targets_deg[:-1], targets_deg[1:]):
        n_ramp = max(int(round(abs(b - a) / move_dps / dt)), 2)
        seg = angle[at:at + n_ramp + int(round(hold_s / dt))]
        truth_moves.append({"move_deg": float(b - a), "overshoot_percent": float(100.0 * max(((seg - a) / (b - a)).max() - 1.0, 0.0)),
                            "peak_dps": float(np.abs(np.gradient(seg, dt)).max())})
        at += n_ramp + int(round(hold_s / dt))
    t = np.arange(0.0, t_fine[-1], 1.0 / camera_fps)
    return {"simulated": True, "t": t, "angle_deg": np.interp(t, t_fine, angle) + rng.normal(0, noise_deg, len(t)),
            "t_command": t_fine[::50], "command_deg": command[::50],
            "truth": {"moves": truth_moves, "move_dps": move_dps, "frame_s": 1.0 / camera_fps}}

