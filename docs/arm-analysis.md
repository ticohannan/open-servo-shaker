# The arm: stiffness, deflection, stress

How high each arm rings, how far its tip bends and how hard it is stressed, for the arms that are drawn and for the alternatives set beside them. This page and its plots are written by `tools/arm_analysis.py` from the arm table in `cad/design.py` and the materials in `servoshaker/boom.py`: when an arm changes or a variant is added, the page is made again and the repository's checks fail until it has been.

**Everything here is *calculated* from beam formulas with *assumed* handbook material values. Nothing has been printed or measured.** The formulas take a solid rectangular bar clamped at the shaft with the load as a point mass at its end. A real printed arm with holes, a pad and a bolted horn is softer and weaker than that; a tap test with the sensor mounted gives the real first frequency.

## 1. What is taken as given

| Material | Stiffness E | Density | Strength | Label |
| --- | --- | --- | --- | --- |
| aluminium 6061-T6 | 68.9 GPa | 2700 kg/m³ | 276 MPa | *assumed*, handbook |
| PLA, printed solid (the default) | 3 GPa | 1240 kg/m³ | 40 MPa | *assumed*, handbook |
| PETG, printed solid | 2 GPa | 1270 kg/m³ | 40 MPa | *assumed*, handbook |

Printed plastic depends on the print: direction of the lines, infill, temperature. An arm printed flat has its lines along its length, the strong way for every case below. Between layers it can be half as strong.

| Also taken as given | Value | Label |
| --- | --- | --- |
| Mass at the tip: sensor, adapter plate, screws, moving part of the cable | 30 g | *assumed*; weigh it |
| Servo's stall torque | 2.84 N·m at 5 V (29 kg·cm), 3.43 N·m at 7.4 V (35 kg·cm) | *documented*: DS3235 data sheet |
| A push on the tip | 10 N | *assumed* |
| Stress raised at a hole | × 3 | *assumed*: the usual first allowance. Not in the stresses below; compare margins with it |
| Section | The bar only; the tip's pad, the magnet's boss and the horn's holes are left out | |

## 2. Load cases

| Case | Bends the arm | Where it comes from |
| --- | --- | --- |
| Goal swing, ±5° at 5 Hz | Along the swing | The arm's own acceleration at each turning point |
| Top of the range, ±3° at 10 Hz | Along the swing | The same |
| Fastest the sketch accepts, 300 °/s at 30 Hz | Along the swing | The same, at the firmware's limits; close to some arms' own frequency, where the bending grows |
| Arm blocked, servo at stall | Along the swing | The arm held or run into something while the servo pushes with all it has. **The case that sets strength** |
| Own weight, shaft upright | Along the shaft, the thin way | Gravity on sensor and arm |
| A 10 N push on the tip | Along the shaft, the thin way | Handling |

For the three swings the static bending is multiplied by 1 / (1 − (f / f₁)²), f₁ being the arm's first bending frequency: near f₁ the arm rings and the static estimate no longer holds.

## 3. How high the arm rings

![First bending frequency against length for PLA, PETG and aluminium, along the swing and along the shaft](img/arm_frequency.svg)

The arm is stiff along the swing and soft along the shaft: the thin direction rings three times lower. A swing does not drive that direction directly, but the servo's own vibration and any tilt of the stand do.

## 4. How far the tip bends

![Tip deflection against length for each load case](img/arm_deflection.svg)

Seen from the shaft, tip deflection along the swing is an error in the angle that a shaft encoder reports for the sensor. The table in section 6 gives it in degrees.

## 5. How hard the arm is stressed

![Stress at the shaft against length for each load case](img/arm_stress.svg)

Swinging barely loads the arm. The stall case does not depend on length: the servo's torque is the bending moment at the shaft whatever the arm. The push on the tip grows with length and is what a long thin arm has to fear.

## 6. Every arm, every case

### Arm, 100 mm

100 mm, 20 × 10 mm, PLA, printed solid (drawn: [`cad/specs/boom_100.json`](https://github.com/ticohannan/open-servo-shaker/blob/main/cad/specs/boom_100.json), [turn it](viewer/?part=boom_100)). Bar's mass 25 g. Rings first at **206 Hz** along the swing and 103 Hz along the shaft.

| Case | Stress | Strain | Strength / stress | Tip bends | As an angle |
| --- | --- | --- | --- | --- | --- |
| Goal swing, ±5° at 5 Hz | 0.049 MPa | 0.0016 % | 809 | 0.0053 mm | 0.003° |
| Top of the range, ±3° at 10 Hz | 0.12 MPa | 0.004 % | 336 | 0.013 mm | 0.0073° |
| Fastest the sketch accepts: 300 °/s at 30 Hz (±1.6°) | 0.58 MPa | 0.019 % | 69 | 0.062 mm | 0.035° |
| Arm blocked, servo at stall on 5 V (29 kg·cm) | 4.3 MPa | 0.14 % | 9.4 | 0.47 mm | 0.27° |
| Its own weight and the sensor's, shaft upright | 0.12 MPa | 0.0042 % | 321 | 0.026 mm | 0.015° |
| A 10 N push on the tip along the shaft | 3 MPa | 0.1 % | 13 | 0.67 mm | 0.38° |

### Arm, 50 mm

50 mm, 20 × 10 mm, PLA, printed solid (drawn: [`cad/specs/boom_050.json`](https://github.com/ticohannan/open-servo-shaker/blob/main/cad/specs/boom_050.json), [turn it](viewer/?part=boom_050)). Bar's mass 12 g. Rings first at **608 Hz** along the swing and 304 Hz along the shaft.

| Case | Stress | Strain | Strength / stress | Tip bends | As an angle |
| --- | --- | --- | --- | --- | --- |
| Goal swing, ±5° at 5 Hz | 0.011 MPa | 0.00037 % | 3628 | 0.0003 mm | 0.00034° |
| Top of the range, ±3° at 10 Hz | 0.026 MPa | 0.00088 % | 1511 | 0.00072 mm | 0.00082° |
| Fastest the sketch accepts: 300 °/s at 30 Hz (±1.6°) | 0.13 MPa | 0.0042 % | 316 | 0.0034 mm | 0.0039° |
| Arm blocked, servo at stall on 5 V (29 kg·cm) | 4.3 MPa | 0.14 % | 9.4 | 0.12 mm | 0.14° |
| Its own weight and the sensor's, shaft upright | 0.053 MPa | 0.0018 % | 751 | 0.0028 mm | 0.0032° |
| A 10 N push on the tip along the shaft | 1.5 MPa | 0.05 % | 27 | 0.083 mm | 0.095° |

### 100 mm in PETG

100 mm, 20 × 10 mm, PETG, printed solid (alternative, not drawn). Bar's mass 25 g. Rings first at **168 Hz** along the swing and 84 Hz along the shaft.

| Case | Stress | Strain | Strength / stress | Tip bends | As an angle |
| --- | --- | --- | --- | --- | --- |
| Goal swing, ±5° at 5 Hz | 0.05 MPa | 0.0025 % | 804 | 0.008 mm | 0.0046° |
| Top of the range, ±3° at 10 Hz | 0.12 MPa | 0.006 % | 334 | 0.019 mm | 0.011° |
| Fastest the sketch accepts: 300 °/s at 30 Hz (±1.6°) | 0.59 MPa | 0.029 % | 68 | 0.094 mm | 0.054° |
| Arm blocked, servo at stall on 5 V (29 kg·cm) | 4.3 MPa | 0.21 % | 9.4 | 0.71 mm | 0.41° |
| Its own weight and the sensor's, shaft upright | 0.13 MPa | 0.0063 % | 318 | 0.039 mm | 0.022° |
| A 10 N push on the tip along the shaft | 3 MPa | 0.15 % | 13 | 1 mm | 0.57° |

### 100 mm, thinner (20 x 6): the first section drawn

100 mm, 20 × 6 mm, PLA, printed solid (alternative, not drawn). Bar's mass 15 g. Rings first at **165 Hz** along the swing and 49 Hz along the shaft.

| Case | Stress | Strain | Strength / stress | Tip bends | As an angle |
| --- | --- | --- | --- | --- | --- |
| Goal swing, ±5° at 5 Hz | 0.075 MPa | 0.0025 % | 531 | 0.0082 mm | 0.0047° |
| Top of the range, ±3° at 10 Hz | 0.18 MPa | 0.006 % | 221 | 0.02 mm | 0.011° |
| Fastest the sketch accepts: 300 °/s at 30 Hz (±1.6°) | 0.89 MPa | 0.03 % | 45 | 0.097 mm | 0.055° |
| Arm blocked, servo at stall on 5 V (29 kg·cm) | 7.1 MPa | 0.24 % | 5.6 | 0.79 mm | 0.45° |
| Its own weight and the sensor's, shaft upright | 0.31 MPa | 0.01 % | 131 | 0.11 mm | 0.062° |
| A 10 N push on the tip along the shaft | 8.3 MPa | 0.28 % | 4.8 | 3.1 mm | 1.8° |

### 100 mm aluminium bar (12.7 x 3.2)

100 mm, 12.7 × 3.2 mm, aluminium 6061-T6 (alternative, not drawn). Bar's mass 11 g. Rings first at **296 Hz** along the swing and 75 Hz along the shaft.

| Case | Stress | Strain | Strength / stress | Tip bends | As an angle |
| --- | --- | --- | --- | --- | --- |
| Goal swing, ±5° at 5 Hz | 0.34 MPa | 0.00049 % | 819 | 0.0025 mm | 0.0014° |
| Top of the range, ±3° at 10 Hz | 0.81 MPa | 0.0012 % | 341 | 0.0061 mm | 0.0035° |
| Fastest the sketch accepts: 300 °/s at 30 Hz (±1.6°) | 3.9 MPa | 0.0057 % | 71 | 0.029 mm | 0.017° |
| Arm blocked, servo at stall on 5 V (29 kg·cm) | 33 MPa | 0.048 % | 8.3 | 0.25 mm | 0.14° |
| Its own weight and the sensor's, shaft upright | 1.6 MPa | 0.0023 % | 172 | 0.047 mm | 0.027° |
| A 10 N push on the tip along the shaft | 46 MPa | 0.067 % | 6 | 1.4 mm | 0.8° |

### 200 mm

200 mm, 20 × 10 mm, PLA, printed solid (alternative, not drawn). Bar's mass 50 g. Rings first at **68 Hz** along the swing and 34 Hz along the shaft.

| Case | Stress | Strain | Strength / stress | Tip bends | As an angle |
| --- | --- | --- | --- | --- | --- |
| Goal swing, ±5° at 5 Hz | 0.24 MPa | 0.0081 % | 165 | 0.1 mm | 0.029° |
| Top of the range, ±3° at 10 Hz | 0.59 MPa | 0.02 % | 68 | 0.25 mm | 0.07° |
| Fastest the sketch accepts: 300 °/s at 30 Hz (±1.6°) | 3.4 MPa | 0.11 % | 12 | 1.4 mm | 0.41° |
| Arm blocked, servo at stall on 5 V (29 kg·cm) | 4.3 MPa | 0.14 % | 9.4 | 1.9 mm | 0.54° |
| Its own weight and the sensor's, shaft upright | 0.32 MPa | 0.011 % | 124 | 0.25 mm | 0.073° |
| A 10 N push on the tip along the shaft | 6 MPa | 0.2 % | 6.7 | 5.3 mm | 1.5° |

### 200 mm, deeper (30 x 10)

200 mm, 30 × 10 mm, PLA, printed solid (alternative, not drawn). Bar's mass 74 g. Rings first at **116 Hz** along the swing and 39 Hz along the shaft.

| Case | Stress | Strain | Strength / stress | Tip bends | As an angle |
| --- | --- | --- | --- | --- | --- |
| Goal swing, ±5° at 5 Hz | 0.13 MPa | 0.0042 % | 317 | 0.034 mm | 0.0099° |
| Top of the range, ±3° at 10 Hz | 0.3 MPa | 0.01 % | 131 | 0.083 mm | 0.024° |
| Fastest the sketch accepts: 300 °/s at 30 Hz (±1.6°) | 1.5 MPa | 0.052 % | 26 | 0.42 mm | 0.12° |
| Arm blocked, servo at stall on 5 V (29 kg·cm) | 1.9 MPa | 0.063 % | 21 | 0.56 mm | 0.16° |
| Its own weight and the sensor's, shaft upright | 0.26 MPa | 0.0088 % | 152 | 0.2 mm | 0.058° |
| A 10 N push on the tip along the shaft | 4 MPa | 0.13 % | 10 | 3.6 mm | 1° |

### 300 mm aluminium bar (25.4 x 3.2)

300 mm, 25.4 × 3.2 mm, aluminium 6061-T6 (alternative, not drawn). Bar's mass 66 g. Rings first at **136 Hz** along the swing and 17 Hz along the shaft.

| Case | Stress | Strain | Strength / stress | Tip bends | As an angle |
| --- | --- | --- | --- | --- | --- |
| Goal swing, ±5° at 5 Hz | 1.2 MPa | 0.0017 % | 236 | 0.037 mm | 0.0071° |
| Top of the range, ±3° at 10 Hz | 2.8 MPa | 0.0041 % | 98 | 0.09 mm | 0.017° |
| Fastest the sketch accepts: 300 °/s at 30 Hz (±1.6°) | 14 MPa | 0.02 % | 20 | 0.45 mm | 0.085° |
| Arm blocked, servo at stall on 5 V (29 kg·cm) | 8.3 MPa | 0.012 % | 33 | 0.28 mm | 0.054° |
| Its own weight and the sensor's, shaft upright | 4.3 MPa | 0.0062 % | 65 | 1 mm | 0.19° |
| A 10 N push on the tip along the shaft | 69 MPa | 0.1 % | 4 | 19 mm | 3.6° |

## 7. Reading it

- **The 100 mm arm as drawn** rings at 206 Hz, above the 100 Hz wanted. At the goal swing its tip bends 5 µm, 0.003° seen from the shaft: far below the encoder's 0.088° step.
- **Strength is set by the stall case**: 4.3 MPa, 9.4 times under the strength taken, and 3.1 times under it with the allowance for holes. The strength of a printed part is a guess until one has been broken: do not let the arm run into a stop, and look the arm over after it has been blocked.
- **A 10 N push on the tip** stresses the thin direction about as much (3.0 MPa) and bends the tip 0.7 mm.
- **Longer arms need a deeper section or metal.** The frequency falls with length to the power 1.5 for a given tip mass; the tables show which alternatives stay above 100 Hz.
- **Not covered:** the horn's screws and the plastic around them, fatigue over many swings, creep of a loaded printed part, heat from the servo, and the thin direction's response to the servo's own vibration.

## 8. Finite-element check at the horn's holes

### arm_100_blocked

How much do the horn's screw holes raise the stress in the 100 mm arm when it is blocked with the servo at stall, and when its tip is pushed along the shaft? The beam formulas of docs/arm-analysis.md leave the holes out and allow a factor of 3 for them.

*Simulated*: CalculiX, second-order tetrahedra, on the solid of `cad/specs/boom_100.json`, linear and isotropic with E = 3 GPa and Poisson's ratio 0.36 (*assumed*). The arm is held rigidly at the walls of the four horn holes below their counterbores, which is harsher than screws and a clamped face. Study: [`cad/sim/arm_100_blocked/study.json`](https://github.com/ticohannan/open-servo-shaker/blob/main/cad/sim/arm_100_blocked/study.json).

| Case | Mesh size | Elements | Peak stress at the holes | Peak stress on the outer faces | Tip moves |
| --- | --- | --- | --- | --- | --- |
| stall: 24.52 N on the tip's end face | 4 mm | 8191 | 9.4 MPa | 4.7 MPa | 0.61 mm |
| stall: 24.52 N on the tip's end face | 2.67 mm | 13840 | 9.4 MPa | 5.0 MPa | 0.61 mm |
| stall: 24.52 N on the tip's end face | 1.78 mm | 29837 | 10.1 MPa | 5.3 MPa | 0.61 mm |
| push: 10 N on the tip's end face | 4 mm | 8191 | 10.0 MPa | 4.6 MPa | 1.07 mm |
| push: 10 N on the tip's end face | 2.67 mm | 13840 | 11.7 MPa | 5.0 MPa | 1.08 mm |
| push: 10 N on the tip's end face | 1.78 mm | 29837 | 11.7 MPa | 5.6 MPa | 1.09 mm |

At the finest mesh the peak at the holes is stall: 10.1 MPa, 4.0 times under the 40 MPa taken; push: 11.7 MPa, 3.4 times under the 40 MPa taken. The peak is still rising with a finer mesh (by up to 8 % at the last step): it sits on the edge of a rigidly held wall, where this model has a sharp corner and no settled value. Read it as the order of the stress there, not as a number. Set these beside the beam stresses of section 6 for the same arm: the ratio is what the holes add, in place of the factor of 3 allowed there. The loads act on the tip's end face, 16 mm beyond the sensor's place, so the force for the stall case is the stall torque over that longer arm.

Not in this model: the layers of a printed part, the screws and the horn's face, the magnet's boss as a notch, and anything that changes with time.
