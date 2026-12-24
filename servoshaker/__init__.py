# Copyright (c) 2026, Tico Hannan. BSD 3-Clause License, see LICENSE.
"""A hobby servo swings a motion sensor through a known sine; these functions say what the sensor
should read and set what it did read beside that. Everything takes plain arrays."""

from . import bench, boom, checks, fit, kinematics, log, practice  # noqa: F401
from .kinematics import G, expected, pendulum_hz, servo_limits, swing_summary  # noqa: F401

__version__ = "0.1.0"
