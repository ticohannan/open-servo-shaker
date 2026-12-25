# Results

Nothing has run on hardware yet, so there are no results. This page is where they go.

## What will be here after the first run

| Result | Made by | What it settles |
| --- | --- | --- |
| Gain and lag of the arm against frequency, at ±3°, ±5° and ±10° | `python -m servoshaker run`, then `report <folder> --plot response.svg` | The top of the usable range; the margin on the servo's speed |
| Pulse width per degree of the servo in hand | [First run](first-run.md), section 4 | The `slope` to send at each start |
| Encoder against gravity over ±40° | `servoshaker.checks.against_gravity` | Whether the encoder can serve as the reference over a swing; its direction and zero |
| The same swing with `filter 0` and with `filter 3` | Two runs of `swing 5 5 20` | The encoder filter's real delay for a sine |
| Magnet state and gain at the gap as built | The sketch's first line | The gap |
| Missed readings and late periods over a long run | `report`'s table; `late=` | Whether the two-pin connection holds at its small margin |
| First bending frequency of the arm with the sensor on it | A tap, recorded by the sensor | Whether the 206 Hz of the [arm analysis](arm-analysis.md) is near the truth |
| One sensor checked end to end | `checks.check_imu` | That the whole chain gives a ratio near 1 |

What to write down at the bench: the [bench sheet](bench-sheet.md).

## What a result will look like

Made from a made-up swing, **not a measurement**: an arm that reaches 90 % of the command and lags it by 30 ms.

![Gain and lag against frequency for a made-up arm](img/response_example.svg)
