// Servo shaker: a hobby servo swings an arm as a sine of chosen amplitude and frequency, so that a
// motion sensor on the arm gets a signal whose size follows from geometry. Guide: docs/guide.md.
// Boards: Arduino Mega 2560 (or Uno), Teensy 4.1. Pins and timers: board.h. Libraries: Wire, only
// with the AS5600 angle sensor on the board's own I2C pins.
//
// Wiring (docs/wiring.md has the table and the reasons):
//   Servo signal -> the board's servo pin (Mega D11, Uno D9, Teensy 5)
//   Servo power  -> its own 5 to 6 V supply through a fuse and a switch. Never from the board.
//   Servo ground -> the supply's ground AND a board GND (the signal needs a common ground)
//
// A DS3235 keeps holding its position when the pulses stop. To free the arm, switch the servo's supply off.
// When the board starts (a Mega starts again each time its serial port is opened) the servo goes to
// the centre at full speed: keep clear of the arm.
//
// Use over serial at 115200, one command per line:
//   swing <amplitude_deg> <frequency_hz> <seconds>   swing about the angle held now, for example: swing 5 5 20
//   to <deg>                                         move slowly to an angle from the centre and hold it
//   center                                           move slowly back to the centre
//   stop                                             end a swing over one more cycle, or halt a move
//   slope <us_per_deg>                               pulse width per degree, after measuring it (docs/guide.md)
//   log <n>                                          print every n-th pulse while swinging (default 3)
//   filter <0..3>                                    the AS5600's filter: 3 (as shipped) follows the shaft within 0.3 ms,
//                                                    0 is the chip's own default: 2.2 ms, a third of the noise
//   flash                                            light the sync LED for 0.1 s and print the k it began at
//                                                    (it also lights by itself from a swing's first pulse and from its end)
//   status                                           print the first line again
// While it swings it prints: k,cmd_deg,pulse_us,angle_raw
//   k          servo pulses since the board started; time is k / update_hz on this board's clock
//   cmd_deg    the COMMAND. A servo lags it, falls short of it at speed and has play in its gears.
//   angle_raw  the shaft sensor's reading in counts, read in the same period; -1 without one
//
// Copyright (c) 2026, Tico Hannan. BSD 3-Clause License, see LICENSE.

#include "board.h"
#include "shaker_core.h"

// The angle sensor on the shaft (docs/angle-sensing.md). Choose one.
#define ANGLE_NONE 0
#define ANGLE_ANALOG 1      // a potentiometer's wiper, or an AS5600's analog output, on ANGLE_PIN
#define ANGLE_AS5600 2      // an AS5600 magnetic encoder on the board's I2C pins: 4096 counts a turn.
                            // A 3.3 V encoder board: direct on a Teensy, through a level shifter on a Mega or Uno.
#define ANGLE_AS5600_SOFT 3 // the same encoder on two ordinary pins of a Mega or Uno, which the sketch only ever
                            // pulls low or lets go, so a 3.3 V encoder board connects without a level shifter
                            // (docs/controllers-and-voltages.md)
#ifndef ANGLE_SOURCE
#define ANGLE_SOURCE ANGLE_NONE
#endif

#if ANGLE_SOURCE == ANGLE_AS5600 || ANGLE_SOURCE == ANGLE_AS5600_SOFT
#include "as5600.h"
#define ANGLE_IS_AS5600 1
#endif

#if ANGLE_SOURCE == ANGLE_AS5600
#include <Wire.h>
static bool sensorRead(uint8_t reg, uint8_t *out, uint8_t n) {
  Wire.beginTransmission(AS5600_ADDRESS);
  Wire.write(reg);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom(AS5600_ADDRESS, n) != n) return false;
  for (uint8_t i = 0; i < n; i++) out[i] = Wire.read();
  return true;
}
static bool sensorWrite(uint8_t reg, uint8_t value) {
  Wire.beginTransmission(AS5600_ADDRESS);
  Wire.write(reg);
  Wire.write(value);
  return Wire.endTransmission() == 0;
}
#elif ANGLE_SOURCE == ANGLE_AS5600_SOFT
#if !defined(SOFT_SDA_PIN)
#error "ANGLE_AS5600_SOFT is for the 5 V boards (Mega, Uno). On a 3.3 V board use ANGLE_AS5600."
#endif
// A line is high only because the encoder board's own resistors pull it up to 3.3 V: the pin is either an
// input (let go) or an output at low. It is never an output at high, which would put 5 V on the chip.
// After letting a line go the sketch waits for it to rise: it has to pass 3.0 V of its 3.3 V before a 5 V
// ATmega reads it as high, which takes 2.4 time constants of the pull-up and the wiring (calculated).
const uint8_t SOFT_RISE_US = 4;
struct SoftPins {
  static void lowSda() { pinMode(SOFT_SDA_PIN, OUTPUT); }
  static void lowScl() { pinMode(SOFT_SCL_PIN, OUTPUT); }
  static void freeSda() { pinMode(SOFT_SDA_PIN, INPUT); delayMicroseconds(SOFT_RISE_US); }
  static void freeScl() { pinMode(SOFT_SCL_PIN, INPUT); delayMicroseconds(SOFT_RISE_US); }
  static bool sda() { return digitalRead(SOFT_SDA_PIN) == HIGH; }
};
static bool sensorRead(uint8_t reg, uint8_t *out, uint8_t n) { return SoftI2C<SoftPins>::readRegisters(AS5600_ADDRESS, reg, out, n); }
static bool sensorWrite(uint8_t reg, uint8_t value) { return SoftI2C<SoftPins>::writeRegister(AS5600_ADDRESS, reg, value); }
#endif

#if defined(ANGLE_IS_AS5600)
// The chip's slow filter: set it when want is 0 to 3, and return what the chip then holds, or -1 when it
// did not answer. This is the only place the sketch writes to the chip, and the only register it writes:
// a setting the chip forgets without power. The commands that store anything for good are never sent.
static int sensorFilter(int want) {
  uint8_t conf = 0;
  if (!sensorRead(AS5600_CONF_HIGH, &conf, 1)) return -1;
  if (want >= 0 && as5600Filter(conf) != want) {
    if (!sensorWrite(AS5600_CONF_HIGH, as5600WithFilter(conf, (uint8_t)want))) return -1;
    delay(2);                             // a new setting acts 1 ms after it is written (same data sheet)
    if (!sensorRead(AS5600_CONF_HIGH, &conf, 1)) return -1;
  }
  return as5600Filter(conf);
}
#endif

#define SHAKER_VERSION "0.1"

ShakerCore core(UPDATE_HZ);
char line[48];
uint8_t lineLen = 0;
uint32_t lateTicks = 0;

void angleBegin() {
#if ANGLE_SOURCE == ANGLE_AS5600
  Wire.begin();
  Wire.setClock(400000);
#if defined(WIRE_HAS_TIMEOUT)
  Wire.setWireTimeout(3000, true);        // a missing sensor must not stop the swing
#endif
#elif ANGLE_SOURCE == ANGLE_AS5600_SOFT
  digitalWrite(SOFT_SDA_PIN, LOW);        // as inputs: no pull-up to 5 V. As outputs: low.
  digitalWrite(SOFT_SCL_PIN, LOW);
  pinMode(SOFT_SDA_PIN, INPUT);
  pinMode(SOFT_SCL_PIN, INPUT);
#endif
#if defined(ANGLE_IS_AS5600)
  delay(10);                              // the chip is ready 10 ms after power (same data sheet)
  sensorFilter(core.settings.filter);
#endif
}

long angleRead() {
#if ANGLE_SOURCE == ANGLE_ANALOG
  return analogRead(ANGLE_PIN);
#elif defined(ANGLE_IS_AS5600)
  uint8_t two[2];
  return sensorRead(AS5600_RAW_ANGLE, two, 2) ? as5600Angle(two) : -1;
#else
  return -1;
#endif
}

void printInfo() {
  Serial.print(F("# open-servo-shaker " SHAKER_VERSION " board=" BOARD_NAME " update_hz="));
  Serial.print(core.updateHz(), 4);
  Serial.print(F(" us_per_deg="));
  Serial.print(core.settings.usPerDeg, 3);
#if ANGLE_SOURCE == ANGLE_ANALOG
  Serial.print(F(" angle=analog angle_bits="));
  Serial.print(ANGLE_ANALOG_BITS);
#elif defined(ANGLE_IS_AS5600)
  // The magnet as the chip sees it, read now: none, weak (too far), strong (too near) or ok; and the gain it
  // has settled on, which is mid-range at the best gap. "silent": the chip did not answer.
  Serial.print(F(" angle=as5600 angle_bits=12 magnet="));
  uint8_t status = 0, gain = 0;
  if (sensorRead(AS5600_STATUS, &status, 1) && sensorRead(AS5600_AGC, &gain, 1)) {
    Serial.print(as5600Magnet(status));
    Serial.print(F(" agc="));
    Serial.print(gain);
    Serial.print(F(" filter="));          // as the chip holds it now, not as asked
    Serial.print(sensorFilter(-1));
  } else {
    Serial.print(F("silent"));
  }
#else
  Serial.print(F(" angle=none"));
#endif
  Serial.print(F(" k="));
  Serial.print(core.k());
  Serial.print(F(" late="));
  Serial.println(lateTicks);
}

void reply(ShakerReply r) {
  switch (r) {
    case REPLY_NONE: break;
    case REPLY_SWING:
      Serial.print(F("# swing "));
      Serial.print(core.amplitudeDeg(), 2);
      Serial.print(F(" deg at "));
      Serial.print(core.frequencyHz(), 4);
      Serial.print(F(" Hz for "));
      Serial.print(core.seconds(), 1);
      Serial.print(F(" s, k0="));
      Serial.print(core.k0());
      Serial.print(F(" every="));
      Serial.print(core.logEvery());
      Serial.print(F(" centre_deg="));
      Serial.println(core.centreDeg(), 2);
      Serial.println(F("k,cmd_deg,pulse_us,angle_raw"));
      break;
    case REPLY_TO: Serial.println(F("# moving to the angle")); break;
    case REPLY_CENTER: Serial.println(F("# moving to the centre")); break;
    case REPLY_STOP: Serial.println(F("# stopping")); break;
    case REPLY_SLOPE:
      Serial.print(F("# us_per_deg="));
      Serial.println(core.settings.usPerDeg, 3);
      break;
    case REPLY_LOG:
      Serial.print(F("# every="));
      Serial.println(core.logEvery());
      break;
    case REPLY_FLASH:
      Serial.print(F("# flash k="));
      Serial.println(core.k() + 1);
      break;
    case REPLY_FILTER:
#if defined(ANGLE_IS_AS5600)
      Serial.print(F("# filter="));
      Serial.println(sensorFilter(core.settings.filter));    // -1: the chip did not answer
#else
      Serial.println(F("# filter: this build reads no AS5600"));
#endif
      break;
    case REPLY_STATUS: printInfo(); break;
    case REFUSED_RANGE: Serial.println(F("# refused: amplitude, frequency or seconds out of range (45 deg from the centre at most, ten pulses per cycle at least)")); break;
    case REFUSED_SPEED: Serial.println(F("# refused: too fast for the servo at its fastest point (2 pi f A above 300 deg/s)")); break;
    case REFUSED_BUSY: Serial.println(F("# refused: moving; send stop first")); break;
    case REFUSED_VALUE: Serial.println(F("# refused: value out of range")); break;
    default: Serial.println(F("# commands: swing <deg> <hz> <seconds> | to <deg> | center | stop | slope <us_per_deg> | log <n> | filter <0..3> | flash | status")); break;
  }
}

void setup() {
  pinMode(SYNC_LED_PIN, OUTPUT);
  digitalWrite(SYNC_LED_PIN, LOW);
  boardBegin(core.pulseUs());
  angleBegin();
  Serial.begin(115200);
  printInfo();
}

void loop() {
  while (Serial.available()) {
    char c = (char)Serial.read();
    if (c == '\n' || c == '\r') {
      line[lineLen] = 0;
      reply(core.handle(line));
      lineLen = 0;
    } else if ((size_t)lineLen + 1 < sizeof(line)) {
      line[lineLen++] = c;
    }
  }
  if (!boardTick()) return;
  if (pendingTicks) lateTicks++;                 // the loop fell behind by a period; it catches up
  float deg = core.step();
  float us = core.pulseUs();
  boardWritePulse(us);
  digitalWrite(SYNC_LED_PIN, core.ledOn() ? HIGH : LOW);
  if (core.logNow()) {
    long angle = angleRead();
    Serial.print(core.k());
    Serial.print(',');
    Serial.print(deg, 3);
    Serial.print(',');
    Serial.print(us, 1);
    Serial.print(',');
    Serial.println(angle);
  }
  if (core.takeDone()) {
    Serial.print(F("# done k="));               // the LED lights again from this k
    Serial.println(core.k());
  }
}
