# Copyright (c) 2026, Tico Hannan. BSD 3-Clause License, see LICENSE.
"""The arm frame by frame, from a mark on it that a camera follows: for looking into the servo and the arm.

``checks`` fits one sine to a whole swing. The functions here keep every frame, so that what a sine
hides can be seen: an arm that bends, play in the horn, a tag that is not stiff with the shaft, an
overshoot at the end of a move, a command that is followed in size but not in shape.

    arm = track.arm_track(t, x_px, y_px, turn_deg=tag_rotation_deg, pivot_px=pivot)
    track.against_command(t, arm["angle_deg"], swing["t_s"], swing["cmd_deg"])
    track.moves(t, arm["angle_deg"])

Every function takes plain arrays: frame times in seconds, picture positions in pixels, angles in
degrees. Positions should have the lens's distortion taken out first where the lens is wide: a bent
picture bends the arc. The limits used to tell a move from a rest are assumed starting values.
"""

from __future__ import annotations

import numpy as np

from .fit import fit_circle


def arm_track(t, x_px, y_px, turn_deg=None, pivot_px=None, radius_m: float | None = None, z_mm=None) -> dict:
    """The arm's angle in every frame, from the picture positions of a mark on it (an AprilTag's centre).

    Two measurements of the same angle that do not depend on each other:

    ``angle_deg``   of the mark about the pivot, from straight down in the picture. The pivot is the
                    centre of the circle through all positions, or ``pivot_px`` where given: a short
                    arc (under about ±15 degrees) does not fix its own circle, see ``checks.tag_swing``.
    ``turn_deg``    the mark's own rotation in the picture (``turn_deg`` as given, counted in the same
                    sense as ``angle_deg``), moved onto the same zero. It needs no pivot.

    ``twist_deg`` is their difference with its mean taken out: a mark, a horn or an arm that does not
    move as one stiff piece with the shaft. ``off_arc_px`` is the mark's distance from the pivot less
    the circle's radius: play in the pivot, a bending arm, or a lens whose distortion is still in the
    positions; with ``radius_m`` also ``off_arc_mm``. ``out_of_plane_mm`` is ``z_mm`` (the mark's
    distance from the camera, where the camera can give it) less its median: an arm that wobbles out of
    its plane. ``rate_dps`` is the angle's rate of change between frames.

    Returns those arrays with ``t``, and ``pivot_px``, ``radius_px`` and ``frame_s`` (the median time
    between frames, which is as fine as any time taken from the track can be).
    """
    t, x, y = np.asarray(t, dtype=float), np.asarray(x_px, dtype=float), np.asarray(y_px, dtype=float)
    if len(t) < 16:
        raise ValueError("fewer than 16 frames with the mark in them")
    if pivot_px is None:
        cx, cy, r = fit_circle(x, y)
    else:
        cx, cy = float(pivot_px[0]), float(pivot_px[1])
        r = float(np.hypot(x - cx, y - cy).mean())
    angle = np.degrees(np.unwrap(np.arctan2(x - cx, y - cy)))
    out = {"t": t, "angle_deg": angle, "off_arc_px": np.hypot(x - cx, y - cy) - r, "rate_dps": np.gradient(angle, t),
           "pivot_px": (cx, cy), "radius_px": r, "frame_s": float(np.median(np.diff(t)))}
    if turn_deg is not None:
        turn = np.asarray(turn_deg, dtype=float)
        out["turn_deg"] = turn + np.median(angle - turn)
        twist = angle - out["turn_deg"]
        out["twist_deg"] = twist - twist.mean()
    if radius_m:
        out["off_arc_mm"] = out["off_arc_px"] * (1000.0 * radius_m / r)
    if z_mm is not None:
        z = np.asarray(z_mm, dtype=float)
        out["out_of_plane_mm"] = z - np.nanmedian(z)
    return out


def against_command(t, angle_deg, t_command, command_deg, max_shift_s: float = 5.0) -> dict:
    """What the arm did against what was commanded, when the two are on different clocks.

    ``t``, ``angle_deg``: the arm's angle per frame (``arm_track``, or a tag's own rotation).
    ``t_command``, ``command_deg``: the command from the controller's log (``log.parse``: ``t_s`` and
    ``cmd_deg`` of a swing). Both time axes are set to start together, then the command is slid by up to
    ``max_shift_s`` either way to where it fits the arm best. That shift (``shift_s``) holds the unknown
    difference between the two clocks as well as the servo's lag and cannot be read as either: for the
    lag use ``checks.camera_response`` with the sync LED in the picture. A steady sine fits alike at
    shifts a whole period apart; of those the smallest is returned.

    After the shift: ``gain`` (the arm's movement as a share of the commanded one), ``offset_deg`` (the
    picture's zero is not the servo's), ``error_rms_deg`` and ``error_max_deg`` (what remains: the arm
    not following the command's shape), and the arrays ``t``, ``command_deg``, ``arm_deg`` and
    ``error_deg`` on a grid four times as fine as the frames. The means of both are taken out first.
    """
    t, a = np.asarray(t, dtype=float), np.asarray(angle_deg, dtype=float)
    tc, c = np.asarray(t_command, dtype=float), np.asarray(command_deg, dtype=float)
    if len(t) < 16 or len(tc) < 2:
        raise ValueError("fewer than 16 frames, or no command")
    grid = np.arange(t[0], t[-1], float(np.median(np.diff(t))) / 4)
    arm = np.interp(grid, t, a)

    def fit(shift):
        cmd = np.interp(grid - shift, tc + (t[0] - tc[0]), c, left=np.nan, right=np.nan)
        ok = np.isfinite(cmd)
        if ok.sum() < 0.5 * len(grid):
            return None
        cm, am = cmd[ok] - cmd[ok].mean(), arm[ok] - arm[ok].mean()
        gain = float(cm @ am / max(cm @ cm, 1e-12))
        if gain <= 0:               # the arm moving against its command is a shift of half a period, not a fit
            return None
        return float(np.sqrt(np.mean((am - gain * cm) ** 2))), gain, ok, cm, am

    best = None
    for span, count in ((max_shift_s, 401), (4 * max_shift_s / 400, 81)):
        centre = 0.0 if best is None else best[0]
        tried = [(float(shift), fit(shift)) for shift in np.linspace(centre - span, centre + span, count)]
        tried = [(shift, got) for shift, got in tried if got is not None]
        if not tried:
            break
        low = min(got[0] for _, got in tried)
        shift, got = min(((s, g) for s, g in tried if g[0] <= 1.02 * low + 1e-9), key=lambda item: abs(item[0]))
        best = (shift, *got)
    if best is None:
        raise ValueError("the command and the track do not overlap in time, or the arm moves against its command")
    shift, _rms, gain, ok, cm, am = best
    error = am - gain * cm
    return {"shift_s": shift, "gain": gain, "offset_deg": float(a.mean() - c.mean()), "error_rms_deg": float(np.sqrt(np.mean(error**2))),
            "error_max_deg": float(np.abs(error).max()), "frames": int(len(t)), "t": grid[ok], "command_deg": cm, "arm_deg": am,
            "error_deg": error}


def moves(t, angle_deg, min_move_deg: float = 5.0, still_dps: float = 10.0, still_s: float = 0.2) -> list:
    """Every move the arm made from one rest to the next (the sketch's ``to <deg>`` and ``center``): where
    from, where to, and how it arrived.

    A rest is a stretch in which the arm's rate stays under ``still_dps`` for ``still_s``; a move is a
    change of ``min_move_deg`` or more between two rests (all three assumed). Per move: ``t`` (when it
    left), ``from_deg``, ``to_deg``, ``move_deg``, ``rise_s`` (from 10 % to 90 % of the way), ``peak_dps``,
    ``overshoot_percent`` (how far past the end, as a share of the move) and ``settle_s`` (from leaving
    until it stays within 5 % of the move of the end).

    The sketch moves the arm at a set slow rate, so ``rise_s`` and ``peak_dps`` mostly show that rate,
    and the overshoot and the settling show how the servo and the arm stop. Times are no finer than the
    frame period (``frame_s`` in every row).
    """
    t, a = np.asarray(t, dtype=float), np.asarray(angle_deg, dtype=float)
    if len(t) < 16:
        raise ValueError("fewer than 16 frames")
    rate = np.gradient(a, t)
    frame_s = float(np.median(np.diff(t)))
    need = max(int(round(still_s / frame_s)), 2)
    rests, start = [], None            # (first, last) index of every stretch at rest
    for k, still in enumerate(np.append(np.abs(rate) < still_dps, False)):
        if still and start is None:
            start = k
        elif not still and start is not None:
            if k - start >= need:
                rests.append((start, k - 1))
            start = None
    rows = []
    for (a0, a1), (b0, b1) in zip(rests[:-1], rests[1:]):
        level0, level1 = float(np.median(a[a0:a1 + 1])), float(np.median(a[b0:b1 + 1]))
        move = level1 - level0
        if abs(move) < min_move_deg:
            continue
        seg_t, seg = t[a1:b1 + 1], (a[a1:b1 + 1] - level0) / move          # 0 at the start level, 1 at the end level
        fine_t = np.linspace(seg_t[0], seg_t[-1], 20 * len(seg_t))
        fine = np.interp(fine_t, seg_t, seg)
        outside = np.nonzero(np.abs(fine - 1.0) > 0.05)[0]
        rows.append({"t": float(seg_t[0]), "from_deg": level0, "to_deg": level1, "move_deg": move,
                     "rise_s": float(fine_t[np.argmax(fine >= 0.9)] - fine_t[np.argmax(fine >= 0.1)]),
                     "peak_dps": float(np.abs(rate[a1:b0 + 1]).max()), "overshoot_percent": float(100.0 * max(seg.max() - 1.0, 0.0)),
                     "settle_s": float(fine_t[min(outside[-1] + 1, len(fine_t) - 1)] - seg_t[0]) if len(outside) else 0.0,
                     "frame_s": frame_s})
    return rows
