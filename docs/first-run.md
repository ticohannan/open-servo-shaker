# First run on the bench

The order of work for the first session with hardware, each step building on the one before. Nothing here has been done yet. Wiring: [wiring.md](wiring.md). Parts: [cad/README.md](https://github.com/ticohannan/open-servo-shaker/blob/main/cad/README.md). Commands: [guide.md](guide.md), section 3.

## 1. Before power

1. Read the servo's case. A blue DS3235SG coreless matches the data sheet in `datasheets/ds3235/`; a red DS3235MG draws more (3.1 A stall at 5 V by its listing).
2. Read the encoder board against [angle-sensing.md](angle-sensing.md), section 5: a 0 Ω part at R1 means 3.3 V only. Check that a magnet came with it. Choose the connection from [controllers-and-voltages.md](controllers-and-voltages.md) and do its multimeter checks (section 10) before the board is wired in.
3. Measure the rows of [cad/MEASURE.md](https://github.com/ticohannan/open-servo-shaker/blob/main/cad/MEASURE.md) with a caliper and put them in `cad/design.py`.
4. Wire it as in the diagram. Check with a meter, power off: continuity from the supply's − to the servo's − and to a Mega GND; none from the supply's + to anything on the Mega.
5. Set the supply to between 5 and 6 V with the servo disconnected, switch off.

## 2. Controller alone

1. Load `firmware/servo_shaker/servo_shaker.ino` with the servo's supply off. Open the serial monitor at 115200: a line starting `# open-servo-shaker` appears.
2. `flash`: the LED lights for 0.1 s. `swing 5 1 5`: rows of numbers, then `# done`. `swing 30 2 5`: refused, too fast.
3. With a meter or a scope on D11 (Mega): pulses near 1500 µs, about 300 a second.

## 3. Servo, no arm

1. Horn off or free to turn. Stand clear, switch the supply on: the servo goes to the centre at full speed.
2. `to 30`, `to -30`, `center`: slow moves, 60 °/s. `swing 5 0.5 10`: a smooth swing.
3. Switch the supply off and feel that the shaft is free; switch on and feel it hold. The switch, not `stop`, is what frees it.
4. Watch the supply while it swings: the voltage should not dip by more than a few tenths of a volt.

## 4. Pulse width per degree

1. Fit the horn so the arm points along the servo's body at `center`. One tooth is 14.4° (*calculated*: 360° / 25), so it will be a few degrees off: that is a constant, and the checks do not need it.
2. `to 30`, then `to -30`: measure the angle between the two positions (phone level with the shaft horizontal, or a photo from above over a printed protractor).
3. New slope = the sketch's slope × 60° / the angle measured. Send `slope <value>`; repeat step 2 until it reads 60°. Write the value down, with the date and the servo it belongs to.

## 5. Encoder

1. Set `ANGLE_SOURCE` in the sketch and load it: `ANGLE_AS5600_SOFT` for a 3.3 V board on a Mega's D22 and D23, `ANGLE_AS5600` on a Teensy or behind a level shifter. The first line now says `angle=as5600`.
2. Read the first line: `filter=3`, `magnet=ok`, and `agc` near the middle of its range. If not, add or remove washers under the bracket's foot and send `status` again.
3. `swing 5 0.5 10`: the last column changes smoothly. A constant −1 means the board does not answer: wiring, supply, address.
4. Gap: with the arm at rest, the last column should not jump by more than a count or two. If it does, or reads the same number whatever the angle, the magnet is too far, too near or off the axis: add or remove washers under the bracket's foot.
5. Against gravity, shaft horizontal, an accelerometer on the arm: step with `to -40`, `to -30`, … `to 40`, hold each for 5 s, and set the encoder's angle beside asin of the accelerometer's reading along the swing (`servoshaker.checks.against_gravity` does the comparison). The two should differ by a constant and no more than a few tenths of a degree across the range.

## 6. The table

1. Arm and sensor mounted, shaft vertical. `python -m servoshaker plan` shows the swings; `python -m servoshaker run --port <port> --out runs/<date> --slope <value>` runs them, about 9 minutes, and prints the table.
2. Read the table as in [guide.md](guide.md), section 4: where the gain starts to fall and where the third order rises is the top of the range for that amplitude.
3. Tap the arm once with the sensor logging: the ringing's frequency is the arm's first bending frequency, to set beside the estimate in [wiring.md](wiring.md), section 4.

## 7. Video, as a second view

1. Camera along the shaft, a tag on the arm, the sync LED in the picture, highest frame rate.
2. Hold `to 20` once on video, to learn which way the camera sees positive.
3. Film two or three swings of the table and compare `checks.camera_response` with the table's rows for the same swings.

## What to keep

The folder of `.log` files and `summary.csv`, the slope, the measured dimensions, the supply voltage, the servo's label, and the arm used. A run's numbers belong with the hardware they were taken on.
