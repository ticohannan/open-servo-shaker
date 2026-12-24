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

100 mm, 20 × 6 mm, PLA, printed solid (drawn: [`cad/specs/boom_100.json`](https://github.com/ticohannan/open-servo-shaker/blob/main/cad/specs/boom_100.json), [turn it](viewer/?part=boom_100)). Bar's mass 15 g. Rings first at **165 Hz** along the swing and 49 Hz along the shaft.

| Case | Stress | Strain | Strength / stress | Tip bends | As an angle |
| --- | --- | --- | --- | --- | --- |
| Goal swing, ±5° at 5 Hz | 0.075 MPa | 0.0025 % | 531 | 0.0082 mm | 0.0047° |
| Top of the range, ±3° at 10 Hz | 0.18 MPa | 0.006 % | 221 | 0.02 mm | 0.011° |
| Fastest the sketch accepts: 300 °/s at 30 Hz (±1.6°) | 0.89 MPa | 0.03 % | 45 | 0.097 mm | 0.055° |
| Arm blocked, servo at stall on 5 V (29 kg·cm) | 7.1 MPa | 0.24 % | 5.6 | 0.79 mm | 0.45° |
| Its own weight and the sensor's, shaft upright | 0.31 MPa | 0.01 % | 131 | 0.11 mm | 0.062° |
| A 10 N push on the tip along the shaft | 8.3 MPa | 0.28 % | 4.8 | 3.1 mm | 1.8° |

### Arm, 50 mm

50 mm, 20 × 6 mm, PLA, printed solid (drawn: [`cad/specs/boom_050.json`](https://github.com/ticohannan/open-servo-shaker/blob/main/cad/specs/boom_050.json), [turn it](viewer/?part=boom_050)). Bar's mass 7 g. Rings first at **479 Hz** along the swing and 144 Hz along the shaft.

| Case | Stress | Strain | Strength / stress | Tip bends | As an angle |
| --- | --- | --- | --- | --- | --- |
| Goal swing, ±5° at 5 Hz | 0.017 MPa | 0.00058 % | 2288 | 0.00048 mm | 0.00055° |
| Top of the range, ±3° at 10 Hz | 0.042 MPa | 0.0014 % | 953 | 0.0012 mm | 0.0013° |
| Fastest the sketch accepts: 300 °/s at 30 Hz (±1.6°) | 0.2 MPa | 0.0067 % | 199 | 0.0055 mm | 0.0063° |
| Arm blocked, servo at stall on 5 V (29 kg·cm) | 7.1 MPa | 0.24 % | 5.6 | 0.2 mm | 0.23° |
| Its own weight and the sensor's, shaft upright | 0.14 MPa | 0.0046 % | 290 | 0.012 mm | 0.014° |
| A 10 N push on the tip along the shaft | 4.2 MPa | 0.14 % | 9.6 | 0.39 mm | 0.44° |

### 100 mm in PETG

100 mm, 20 × 6 mm, PETG, printed solid (alternative, not drawn). Bar's mass 15 g. Rings first at **135 Hz** along the swing and 40 Hz along the shaft.

| Case | Stress | Strain | Strength / stress | Tip bends | As an angle |
| --- | --- | --- | --- | --- | --- |
| Goal swing, ±5° at 5 Hz | 0.076 MPa | 0.0038 % | 529 | 0.012 mm | 0.007° |
| Top of the range, ±3° at 10 Hz | 0.18 MPa | 0.0091 % | 219 | 0.03 mm | 0.017° |
| Fastest the sketch accepts: 300 °/s at 30 Hz (±1.6°) | 0.91 MPa | 0.046 % | 44 | 0.15 mm | 0.085° |
| Arm blocked, servo at stall on 5 V (29 kg·cm) | 7.1 MPa | 0.36 % | 5.6 | 1.2 mm | 0.68° |
| Its own weight and the sensor's, shaft upright | 0.31 MPa | 0.015 % | 130 | 0.16 mm | 0.093° |
| A 10 N push on the tip along the shaft | 8.3 MPa | 0.42 % | 4.8 | 4.6 mm | 2.7° |

### 100 mm, thicker (20 x 10)

100 mm, 20 × 10 mm, PLA, printed solid (alternative, not drawn). Bar's mass 25 g. Rings first at **206 Hz** along the swing and 103 Hz along the shaft.

| Case | Stress | Strain | Strength / stress | Tip bends | As an angle |
| --- | --- | --- | --- | --- | --- |
| Goal swing, ±5° at 5 Hz | 0.049 MPa | 0.0016 % | 809 | 0.0053 mm | 0.003° |
| Top of the range, ±3° at 10 Hz | 0.12 MPa | 0.004 % | 336 | 0.013 mm | 0.0073° |
| Fastest the sketch accepts: 300 °/s at 30 Hz (±1.6°) | 0.58 MPa | 0.019 % | 69 | 0.062 mm | 0.035° |
| Arm blocked, servo at stall on 5 V (29 kg·cm) | 4.3 MPa | 0.14 % | 9.4 | 0.47 mm | 0.27° |
| Its own weight and the sensor's, shaft upright | 0.12 MPa | 0.0042 % | 321 | 0.026 mm | 0.015° |
| A 10 N push on the tip along the shaft | 3 MPa | 0.1 % | 13 | 0.67 mm | 0.38° |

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

200 mm, 20 × 6 mm, PLA, printed solid (alternative, not drawn). Bar's mass 30 g. Rings first at **55 Hz** along the swing and 17 Hz along the shaft.

| Case | Stress | Strain | Strength / stress | Tip bends | As an angle |
| --- | --- | --- | --- | --- | --- |
| Goal swing, ±5° at 5 Hz | 0.35 MPa | 0.012 % | 115 | 0.15 mm | 0.042° |
| Top of the range, ±3° at 10 Hz | 0.85 MPa | 0.028 % | 47 | 0.36 mm | 0.1° |
| Fastest the sketch accepts: 300 °/s at 30 Hz (±1.6°) | 5.6 MPa | 0.19 % | 7.2 | 2.4 mm | 0.68° |
| Arm blocked, servo at stall on 5 V (29 kg·cm) | 7.1 MPa | 0.24 % | 5.6 | 3.2 mm | 0.91° |
| Its own weight and the sensor's, shaft upright | 0.73 MPa | 0.024 % | 55 | 1 mm | 0.29° |
| A 10 N push on the tip along the shaft | 17 MPa | 0.56 % | 2.4 | 25 mm | 7.1° |

### 200 mm, deeper (30 x 8)

200 mm, 30 × 8 mm, PLA, printed solid (alternative, not drawn). Bar's mass 60 g. Rings first at **108 Hz** along the swing and 29 Hz along the shaft.

| Case | Stress | Strain | Strength / stress | Tip bends | As an angle |
| --- | --- | --- | --- | --- | --- |
| Goal swing, ±5° at 5 Hz | 0.14 MPa | 0.0048 % | 279 | 0.04 mm | 0.011° |
| Top of the range, ±3° at 10 Hz | 0.35 MPa | 0.012 % | 115 | 0.095 mm | 0.027° |
| Fastest the sketch accepts: 300 °/s at 30 Hz (±1.6°) | 1.8 MPa | 0.059 % | 23 | 0.49 mm | 0.14° |
| Arm blocked, servo at stall on 5 V (29 kg·cm) | 2.4 MPa | 0.079 % | 17 | 0.7 mm | 0.2° |
| Its own weight and the sensor's, shaft upright | 0.37 MPa | 0.012 % | 109 | 0.36 mm | 0.1° |
| A 10 N push on the tip along the shaft | 6.3 MPa | 0.21 % | 6.4 | 6.9 mm | 2° |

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

- **The 100 mm arm as drawn** rings at 165 Hz, above the 100 Hz wanted. At the goal swing its tip bends 8 µm, 0.005° seen from the shaft: far below the encoder's 0.088° step.
- **Strength is set by the stall case**: 7.1 MPa, 5.6 times under the strength taken, and 1.9 times under it with the allowance for holes. That is thin for a printed part whose strength is a guess: do not let the arm run into a stop, and treat a blocked arm as a reason to print a new one.
- **A 10 N push on the tip** stresses the thin direction about as much (8.3 MPa) and bends the tip 3.1 mm.
- **Longer arms need a deeper section or metal.** The frequency falls with length to the power 1.5 for a given tip mass; the tables show which alternatives stay above 100 Hz.
- **Not covered:** the horn's screws and the plastic around them, fatigue over many swings, creep of a loaded printed part, heat from the servo, and the thin direction's response to the servo's own vibration.
