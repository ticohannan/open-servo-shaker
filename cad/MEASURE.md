# Dimensions of bought parts

Written by `design.py` from its table. Measure every row marked *assumed* or *calculated* with a caliper before printing,
put the value in `design.py` and run it again.

| Name | mm | | Source, or what to measure |
| --- | --- | --- | --- |
| `body_l` | 40 | *documented* | DS3235 data sheet, size 40 x 20 x 38.5 |
| `body_w` | 20 | *documented* | DS3235 data sheet |
| `tab_hole_dx` | 49.5 | *documented* | seller listing, mounting holes 49.5 x 10 |
| `tab_hole_dy` | 10 | *documented* | seller listing |
| `tab_l` | 54.52 | *measured* | length over both mounting tabs; Tico, caliper, 2026-12-28 |
| `tab_t` | 3.17 | *measured* | thickness of a mounting tab; Tico, caliper, 2026-12-28 |
| `axis_off` | 10.13 | *measured* | shaft axis from the middle of the tabs' length (tab end to the horn's far edge 47.31, less half the horn's 19.84, less half of 54.52); Tico, caliper, 2026-12-28 |
| `below_tab` | 25.13 | *measured* | underside of the tabs to the bottom of the case (28.30 to the tab's top face, less the tab's 3.17); Tico, caliper, 2026-12-28 |
| `case_top` | 11 | *assumed* | underside of the tabs to the top of the case |
| `horn_top` | 19.9 | *measured* | underside of the tabs to the top face of the horn, horn pressed on (45.03 from the case's bottom, less 25.13); Tico, caliper, 2026-12-28 |
| `horn_d` | 19.84 | *measured* | horn's outside diameter where the arm sits; Tico, caliper, 2026-12-28 |
| `horn_bolt_circle` | 14.11 | *measured* | circle the horn's M3 threaded holes lie on (16.67 over two opposite holes, less one hole's 2.56); Tico, caliper, 2026-12-28 |
| `horn_screw_head_d` | 4.96 | *measured* | head of the screw that holds the horn on the shaft; Tico, caliper, 2026-12-28 |
| `horn_screw_head_h` | 1.59 | *measured* | its height above the horn's top face (46.62 less 45.03 from the case's bottom); Tico, caliper, 2026-12-28 |
| `magnet_d` | 3.97 | *measured* | diameter of the disc magnet that came with the module; Tico, caliper, 2026-12-28 |
| `magnet_t` | 1.6 | *measured* | its thickness; Tico, caliper, 2026-12-28 |
| `board_lx` | 23.2 | *documented* | AS5600 module, seller's dimensioned photo (added 2026-12-24): size across the two pin rows |
| `board_ly` | 22.7 | *documented* | same photo: size along the pin rows |
| `board_hole_s` | 15.63 | *measured* | AS5600 module: spacing of two neighbouring corner holes (19.82 over both, less one hole's 4.19); the chip is taken to be at the middle; Tico, caliper, 2026-12-28 |
| `board_hole_d` | 4.19 | *measured* | AS5600 module: a corner hole's diameter; Tico, caliper, 2026-12-28 |
| `board_pin_x` | 6.7 | *calculated* | same photo: the two rows of solder pads are this far either side of the chip |
| `board_t` | 1.6 | *assumed* | board thickness |
| `chip_h` | 1.75 | *documented* | AS5600 data sheet, SOIC-8 height A, maximum |
| `tip_hole_s` | 20.32 | *assumed* | square hole spacing of a 1 x 1 inch sensor board, for its adapter plate |

Heights above the stand's top face that follow from these (*calculated*):

| | mm |
| --- | --- |
| Underside of the arm | 19.9 |
| Top of the magnet | 34.9 |
| Face of the encoder chip | 35.7 |
| Back of the encoder board | 39.05 |
| Underside of the encoder bracket's arm | 42.05 |
