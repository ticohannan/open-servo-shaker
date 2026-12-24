// Servo shaker: a hobby servo swings an arm as a sine of chosen amplitude and frequency, so that a
// motion sensor on the arm gets a signal whose size follows from geometry. Guide: docs/guide.md.
// Boards: Arduino Mega 2560 (or Uno), Teensy 4.1. Pins and timers: board.h. Libraries: Wire, only
// with the AS5600 angle sensor.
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
#define ANGLE_AS5600 2      // an AS5600 magnetic encoder over I2C: 4096 counts a turn
#ifndef ANGLE_SOURCE
#define ANGLE_SOURCE ANGLE_NONE
#endif

#if ANGLE_SOURCE == ANGLE_AS5600
#include <Wire.h>
const uint8_t AS5600_ADDRESS = 0x36;      // documented: ams AS5600 data sheet (datasheets/as5600/), as is the raw angle's
const uint8_t AS5600_RAW_ANGLE = 0x0C;    // register: bits 11 to 8 at 0x0C, bits 7 to 0 at 0x0D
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
#endif
}

long angleRead() {
#if ANGLE_SOURCE == ANGLE_ANALOG
  return analogRead(ANGLE_PIN);
#elif ANGLE_SOURCE == ANGLE_AS5600
  Wire.beginTransmission(AS5600_ADDRESS);
  Wire.write(AS5600_RAW_ANGLE);
  if (Wire.endTransmission(false) != 0) return -1;
  if (Wire.requestFrom(AS5600_ADDRESS, (uint8_t)2) != 2) return -1;
  uint8_t high = Wire.read(), low = Wire.read();
  return ((long)(high & 0x0F) << 8) | low;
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
#elif ANGLE_SOURCE == ANGLE_AS5600
  Serial.print(F(" angle=as5600 angle_bits=12"));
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
    case REPLY_STATUS: printInfo(); break;
    case REFUSED_RANGE: Serial.println(F("# refused: amplitude, frequency or seconds out of range (45 deg from the centre at most, ten pulses per cycle at least)")); break;
    case REFUSED_SPEED: Serial.println(F("# refused: too fast for the servo at its fastest point (2 pi f A above 300 deg/s)")); break;
    case REFUSED_BUSY: Serial.println(F("# refused: moving; send stop first")); break;
    case REFUSED_VALUE: Serial.println(F("# refused: value out of range")); break;
    default: Serial.println(F("# commands: swing <deg> <hz> <seconds> | to <deg> | center | stop | slope <us_per_deg> | log <n> | flash | status")); break;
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
