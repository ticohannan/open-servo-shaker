# Dimensions of bought parts

Written by `design.py` from its table. Measure every row marked *assumed* with a caliper before printing,
put the value in `design.py` and run it again.

| Name | mm | | Source, or what to measure |
| --- | --- | --- | --- |
| `body_l` | 40 | *documented* | DS3235 data sheet, size 40 x 20 x 38.5 |
| `body_w` | 20 | *documented* | DS3235 data sheet |
| `tab_hole_dx` | 49.5 | *documented* | seller listing, mounting holes 49.5 x 10 |
| `tab_hole_dy` | 10 | *documented* | seller listing |
| `tab_l` | 54.5 | *assumed* | length over both mounting tabs |
| `tab_t` | 2.5 | *assumed* | thickness of a mounting tab |
| `axis_off` | 10 | *assumed* | shaft axis from the middle of the body's length, toward the lead-free end |
| `below_tab` | 28 | *assumed* | underside of the tabs to the bottom of the case |
| `case_top` | 11 | *assumed* | underside of the tabs to the top of the case |
| `horn_top` | 18 | *assumed* | underside of the tabs to the top face of the horn, horn pressed on |
| `horn_d` | 20 | *assumed* | horn's outside diameter where the arm sits |
| `horn_bolt_circle` | 14 | *assumed* | diameter of the circle the horn's threaded holes lie on |
| `horn_screw_head_d` | 5.7 | *assumed* | head of the screw that holds the horn on the shaft |
| `horn_screw_head_h` | 3 | *assumed* | its height above the horn's top face |
| `magnet_d` | 6 | *assumed* | diameter of the disc magnet that comes with the module |
| `magnet_t` | 2.5 | *assumed* | its thickness |
| `board_lx` | 23.2 | *documented* | AS5600 module, seller's dimensioned photo (added 2026-12-24): size across the two pin rows |
| `board_ly` | 22.7 | *documented* | same photo: size along the pin rows |
| `board_hole_s` | 16.2 | *calculated* | same photo, from its scale: the four corner holes are a 16.2 mm square, within about 0.3; the chip is at its middle |
| `board_hole_d` | 3.6 | *calculated* | same photo: hole diameter, so M3 screws |
| `board_pin_x` | 6.7 | *calculated* | same photo: the two rows of solder pads are this far either side of the chip |
| `board_t` | 1.6 | *assumed* | board thickness |
| `chip_h` | 1.75 | *documented* | AS5600 data sheet, SOIC-8 height A, maximum |
| `tip_hole_s` | 20.32 | *assumed* | square hole spacing of a 1 x 1 inch sensor board, for its adapter plate |

Heights above the stand's top face that follow from these (*calculated*):

| | mm |
| --- | --- |
| Underside of the arm | 18 |
| Top of the magnet | 33 |
| Face of the encoder chip | 34.5 |
| Back of the encoder board | 37.85 |
| Underside of the encoder bracket's arm | 40.85 |
