# Where the code came from

| Here | From | Commit | Changes |
| --- | --- | --- | --- |
| `servoshaker/kinematics.py`, `fit.py`, `checks.py` | `host/rigkit/swingarm.py` in [ticohannan/shipboard-compute-vibration](https://github.com/ticohannan/shipboard-compute-vibration) | 0460efe | Split into three modules. The checks take plain arrays in place of that project's run files and return rows in place of pandas tables. `gyro_swing`, `angle_swing`, `response`, `camera_response`, `flash_edges` and `swing_summary` are new, and so is `servoshaker/boom.py` |
| `servoshaker/practice.py` | `make_swing` in `host/rigkit/practice.py`, same repository | 0460efe | Returns arrays and the controller's log text; writes no files and no video |
| `tests/test_kinematics.py`, `tests/test_checks.py` | `host/tests/test_swingarm.py`, same repository | 0460efe | Adapted to the functions above; tests for the log and the servo's response added |
| `firmware/servo_shaker/` | `firmware/teensy/servo_swing/servo_swing.ino`, same repository | 0460efe | Rewritten: Mega 2560 and Uno added, pulses from a hardware timer 300 times a second, moves at limited speed, angle sensor, sync LED, a board-independent part with a PC test |
| `docs/guide.md`, `docs/wiring.md` | `docs/bringup/servo-swing-arm.md` and sections 4 and 5 of `docs/bringup/iis3dwb-teensy41.md`, same repository | 0460efe | Rewritten for this tool |
| `datasheets/ds3235/` | `datasheets/ds3235/`, same repository | 0460efe | Unchanged |

All of it is by Tico Hannan under the BSD 3-Clause license, except the data sheet, which is DSSERVO's.
