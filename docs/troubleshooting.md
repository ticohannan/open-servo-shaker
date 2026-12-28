# When something is wrong

What each fault should look like and where to look. None of this has been seen on the bench yet: it is what the design, the data sheets and the code say to expect, to be corrected as real faults turn up.

## 1. Before anything moves

| Seen | Likely cause | Do |
| --- | --- | --- |
| No first line on the serial monitor | Wrong port or baud rate | 115200 baud; the first line begins `# open-servo-shaker` |
| The first line names the wrong board or `angle=none` | The sketch was built for another board, or `ANGLE_SOURCE` was not changed | Set it near the top of the sketch and load again |
| The servo jumps when the port is opened | A Mega resets when its port opens and the pulse starts at the centre | Expected. Keep clear, or switch the servo's supply on after the port is open |
| The controller resets or the port drops when the servo moves | The servo is fed from the controller, or the supply sags | The servo's own supply, the capacitor at the servo, thicker and shorter power leads |
| The servo twitches or ignores commands | No shared ground; signal on the wrong pin | Supply ground to a controller GND; Mega D11, Uno D9, Teensy 5 |
| The servo gets hot or buzzes at rest | It is pushing against a stop or a bound arm | Switch its supply off; free the arm; check `to` moves stay inside the travel |
| The fuse blows at a reversal | Fuse sized for a blue servo, red one fitted | Read the case: [wiring](wiring.md), section 1 |

## 2. Commands

| Reply | Meaning |
| --- | --- |
| `# refused: too fast…` | 2πf·A is above 300 °/s. A smaller swing or a lower frequency |
| `# refused: amplitude, frequency or seconds out of range…` | More than 45° from the centre (counting where the arm is now), or above 30 Hz |
| `# refused: moving; send stop first` | A swing or a move is under way |
| `# commands: …` | The line was not understood: one command per line, numbers separated by spaces |

## 3. The encoder

| Seen | Likely cause | Do |
| --- | --- | --- |
| First line says `magnet=silent` | The chip does not answer at all | As the next row |
| First line says `magnet=none`, `weak` or `strong` | No magnet, too far, or too near | Send `status` while changing the washers under the bracket's foot until it says `ok` and `agc` is near mid-range |
| First line says `filter=0` although the sketch asks for 3, or `filter=-1` | The write to the chip failed, or the chip lost power and the sketch did not restart | Send `filter 3` and read the reply; lags taken at `filter=0` include about 2 ms more delay |
| Last column always −1 | The chip does not answer: no supply, SDA and SCL swapped, wrong pins for the `ANGLE_SOURCE` chosen | The multimeter checks of [controllers-and-voltages.md](controllers-and-voltages.md), section 10 |
| −1 now and then | Marginal levels or noise on the I2C lines | Shorter wires, away from the servo's leads; measure the 3.3 V and 5 V pins; a level shifter for full margin. The analysis leaves those readings out and `report` counts them in its `missed` column; more than a fifth missed and it gives no gain for that swing |
| The same number whatever the angle | Magnet missing, far too distant, or magnetised through its thickness | A magnet magnetised across its diameter, 0.5 to 3 mm from the chip |
| Jumps of many counts at rest | Magnet too far or too weak, or off the axis | Fewer washers under the bracket's foot; centre the chip by the sight hole |
| The angle swings the wrong way against the command | DIR, or simply which side the chip looks from | `sign=-1` in the analysis, or DIR to 3.3 V instead of ground |
| The angle changes direction at random | DIR left unconnected | Link DIR to GND |
| A swing looks bent or lopsided in counts but right in a video | The magnet is off-centre, or circles the shaft because the arm is not seated on the horn | Press the arm's recess down over the horn and tighten; centre the chip by the sight hole; compare over a wide range of `to` positions |
| The reading stepped from near 4095 to near 0 | The magnet's zero lies inside the swing | Harmless: the analysis unwraps it. Turn the magnet a quarter turn to move it away if it bothers |
| The encoder reads a constant after someone touched its OUT pad | OUT was held at ground and the present angle was stored as zero, for good | The I2C readings used here (raw angle) are not changed by it. Leave OUT unconnected |
| `late` above zero in the first line | The loop fell behind: printing every period, or slow sensor reads | `log 3` or higher |

## 4. The motion

| Seen | Likely cause | Do |
| --- | --- | --- |
| The measured swing is smaller than commanded, more so at higher frequency | The servo falling short: expected | This is what the gain table measures |
| The measured swing is about 1.5° smaller than commanded at every frequency | Play in horn, spline and screws | Tighten the horn's centre screw; a clamping horn; use swings of ±3° and more |
| A flat spot at each end of the swing | Play and dead band | The same |
| The sensor's signal has a strong line far above the swing frequency | The arm ringing, or the servo's motor and gears | Shorter or stiffer arm; `servoshaker.boom` for the expected frequency; cable fixed near the shaft |
| Almost no signal along the swing at one frequency, shaft level | The arm's pendulum frequency: swing and gravity cancel there (1.58 Hz at 0.10 m) | Swing well above or below it, or stand the shaft up |
| A sensor's reading is off by a fixed ratio at every frequency | r is wrong, or the sensor's range setting | Measure from the shaft's axis to the chip |
| A sensor's reading has the wrong sign or sits on the wrong axis | Mounting orientation | Which board axis points along the arm and along the swing |
| Readings drift over minutes | The servo or its supply warming; a loose stand | Clamp the stand; let it run a minute first |

## 5. The camera

| Seen | Likely cause | Do |
| --- | --- | --- |
| The swing from a camera reads too large or too small by several percent | A wide lens, uncorrected; the camera not looking along the shaft | Take the lens out first; square the camera to the arm's plane |
| A small swing gives an absurd amplitude from the tag's path | Too short an arc to locate its pivot | Use the tag's own rotation, or a pivot from a larger move |
| The LED's flash is missed | Exposure too short or the LED out of frame | Check one frame; the flash lasts 0.1 s |
| The lag from the camera changes between runs by a frame | That is its resolution: about one frame period | More frames a second, or many cycles |
