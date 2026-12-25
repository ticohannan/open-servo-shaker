// The part of the servo shaker that does not depend on the board: commands, limits and the angle to
// command at each servo pulse. It uses nothing from Arduino, so tests/firmware/test_core.cpp runs it on a PC.
//
// Time is counted in servo pulses: step() is called once per pulse period and k is the count since the
// controller started. The sine comes from a 32-bit phase counter, so its frequency is exact and does
// not drift however long a swing runs.
//
// Copyright (c) 2026, Tico Hannan. BSD 3-Clause License, see LICENSE.

#ifndef SHAKER_CORE_H
#define SHAKER_CORE_H

#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

struct ShakerSettings {
  float centerUs = 1500.0f;            // neutral position (documented: DS3235 data sheet)
  float usPerDeg = 2000.0f / 180.0f;   // 11.1 us per degree: 180 degrees over 500 to 2500 us (documented, same sheet);
                                       // measure it on the servo in hand and set it with "slope"
  float minUs = 500.0f;                // pulses are kept inside this range (documented: same sheet)
  float maxUs = 2500.0f;
  float maxDeg = 45.0f;                // commands beyond this from the centre are refused (assumed limit for an arm)
  float maxPeakDps = 300.0f;           // swings faster than this at their fastest are refused: 65 % of the no-load
                                       // 460 deg/s at 5 V (calculated from 0.13 s per 60 degrees, same sheet)
  float moveDps = 60.0f;               // speed of "to" and "center" moves (assumed: slow enough not to jerk the arm)
  uint8_t filter = 3;                  // the angle sensor's slow filter, where it has one: 3 is the shortest (as5600.h)
  float ledSeconds = 0.1f;             // the sync LED is on this long from a swing's first pulse, and again from its end
};

enum ShakerReply {
  REPLY_NONE, REPLY_SWING, REPLY_TO, REPLY_CENTER, REPLY_STOP, REPLY_SLOPE, REPLY_LOG, REPLY_STATUS, REPLY_FLASH, REPLY_FILTER,
  REFUSED_RANGE,      // amplitude, frequency or seconds outside what the settings allow
  REFUSED_SPEED,      // the swing's fastest rate is above maxPeakDps
  REFUSED_BUSY,       // a swing or a move is under way: "stop" first
  REFUSED_VALUE,      // a setting outside its range
  REPLY_UNKNOWN
};

class ShakerCore {
 public:
  enum State { HOLD, MOVE, SWING };

  explicit ShakerCore(float updateHz) : updateHz_(updateHz) {}

  ShakerSettings settings;

  // One line of text from the serial port. The sketch prints what the reply means.
  ShakerReply handle(const char *text) {
    char word[12];
    float a[3];
    int n = split(text, word, sizeof(word), a, 3);
    if (!word[0]) return REPLY_NONE;
    if (!strcmp(word, "swing") && n == 3) return startSwing(a[0], a[1], a[2]);
    if (!strcmp(word, "to") && n == 1) {
      if (state_ == SWING) return REFUSED_BUSY;
      if (fabsf(a[0]) > settings.maxDeg) return REFUSED_RANGE;
      target_ = a[0];
      state_ = MOVE;
      return REPLY_TO;
    }
    if (!strcmp(word, "center") || !strcmp(word, "centre")) {
      if (state_ == SWING) { shorten(); return REPLY_STOP; }
      target_ = 0.0f;
      state_ = MOVE;
      return REPLY_CENTER;
    }
    if (!strcmp(word, "stop")) {
      if (state_ == SWING) shorten();
      else if (state_ == MOVE) { target_ = deg_; state_ = HOLD; }
      return REPLY_STOP;
    }
    if (!strcmp(word, "slope") && n == 1) {
      if (state_ != HOLD) return REFUSED_BUSY;
      if (a[0] < 2.0f || a[0] > 30.0f) return REFUSED_VALUE;
      settings.usPerDeg = a[0];
      return REPLY_SLOPE;
    }
    if (!strcmp(word, "log") && n == 1) {
      if (a[0] < 1.0f || a[0] > 100.0f) return REFUSED_VALUE;
      logEvery_ = (uint16_t)a[0];
      return REPLY_LOG;
    }
    if (!strcmp(word, "filter") && n == 1) {
      if (state_ != HOLD) return REFUSED_BUSY;
      if (a[0] < 0.0f || a[0] > 3.0f || a[0] != floorf(a[0])) return REFUSED_VALUE;
      settings.filter = (uint8_t)a[0];
      return REPLY_FILTER;
    }
    if (!strcmp(word, "flash")) { ledSteps_ = ledStepCount() + 1; return REPLY_FLASH; }
    if (!strcmp(word, "status")) return REPLY_STATUS;
    return REPLY_UNKNOWN;
  }

  // Once per servo pulse period. Returns the angle to command, in degrees from the centre.
  float step() {
    k_++;
    if (ledSteps_) ledSteps_--;
    logNow_ = false;
    if (state_ == MOVE) {
      float most = settings.moveDps / updateHz_, gap = target_ - deg_;
      if (fabsf(gap) <= most) { deg_ = target_; state_ = HOLD; }
      else deg_ += gap > 0 ? most : -most;
    } else if (state_ == SWING) {
      uint32_t n = k_ - k0_;
      if (n >= total_) {
        deg_ = centre_;
        target_ = centre_;
        state_ = HOLD;
        done_ = true;
        ledSteps_ = ledStepCount();     // a second flash from the step after the swing's last pulse
      } else {
        // The amplitude grows over the first cycle and shrinks over the last, so the arm is not jerked.
        float ramp = (float)n / stepsPerCycle_, tail = (float)(total_ - n) / stepsPerCycle_;
        if (tail < ramp) ramp = tail;
        if (ramp > 1.0f) ramp = 1.0f;
        deg_ = centre_ + ramp * amplitude_ * sinf((float)phase_ * (6.2831853f / 4294967296.0f));
        phase_ += phaseInc_;
        logNow_ = (n % logEvery_) == 0;
      }
    }
    return deg_;
  }

  float pulseUs() const {
    float us = settings.centerUs + settings.usPerDeg * deg_;
    return us < settings.minUs ? settings.minUs : us > settings.maxUs ? settings.maxUs : us;
  }

  State state() const { return state_; }
  uint32_t k() const { return k_; }
  uint32_t k0() const { return k0_; }
  float deg() const { return deg_; }
  float updateHz() const { return updateHz_; }
  float amplitudeDeg() const { return amplitude_; }
  float centreDeg() const { return centre_; }
  float seconds() const { return (float)total_ / updateHz_; }
  float frequencyHz() const { return (float)phaseInc_ * updateHz_ / 4294967296.0f; }   // the frequency really made
  uint16_t logEvery() const { return logEvery_; }
  bool logNow() const { return logNow_; }           // this step's row belongs in the log
  bool ledOn() const { return ledSteps_ != 0; }
  bool takeDone() { bool d = done_; done_ = false; return d; }   // true once, after a swing's last step

 private:
  ShakerReply startSwing(float amplitude, float hz, float seconds) {
    if (state_ != HOLD) return REFUSED_BUSY;
    if (amplitude <= 0 || hz <= 0 || seconds <= 0) return REFUSED_RANGE;
    if (fabsf(deg_) + amplitude > settings.maxDeg) return REFUSED_RANGE;
    if (hz > updateHz_ / 10.0f) return REFUSED_RANGE;                    // fewer than ten pulses per cycle
    if (seconds * updateHz_ > 4.0e9f) return REFUSED_RANGE;
    float reach = settings.usPerDeg * (fabsf(deg_) + amplitude);
    if (settings.centerUs - reach < settings.minUs || settings.centerUs + reach > settings.maxUs) return REFUSED_RANGE;
    if (6.2831853f * hz * amplitude > settings.maxPeakDps) return REFUSED_SPEED;
    amplitude_ = amplitude;
    centre_ = deg_;
    phaseInc_ = (uint32_t)(hz / updateHz_ * 4294967296.0f + 0.5f);
    stepsPerCycle_ = updateHz_ / hz;
    total_ = (uint32_t)(seconds * updateHz_ + 0.5f);
    phase_ = 0;
    k0_ = k_ + 1;                       // the next step is the swing's first pulse
    ledSteps_ = ledStepCount() + 1;
    state_ = SWING;
    return REPLY_SWING;
  }

  void shorten() {                      // end a swing over one more cycle
    uint32_t n = k_ - k0_, cycle = (uint32_t)ceilf(stepsPerCycle_);
    if (n < total_ && total_ - n > cycle) total_ = n + cycle;
  }

  uint16_t ledStepCount() const { return (uint16_t)(settings.ledSeconds * updateHz_ + 0.5f); }

  static int split(const char *text, char *word, size_t wordSize, float *values, int most) {
    while (*text == ' ' || *text == '\t') text++;
    size_t i = 0;
    while (*text && *text != ' ' && *text != '\t' && *text != '\r' && *text != '\n') {
      if (i + 1 < wordSize) word[i++] = *text;
      text++;
    }
    word[i] = 0;
    int n = 0;
    while (n <= most) {
      char *end;
      float v = (float)strtod(text, &end);
      if (end == text) break;
      if (n < most) values[n] = v;
      n++;
      text = end;
    }
    return n;                           // most + 1 when there were too many numbers
  }

  float updateHz_;
  State state_ = HOLD;
  uint32_t k_ = 0, k0_ = 0, total_ = 0, phase_ = 0, phaseInc_ = 0;
  float deg_ = 0, target_ = 0, centre_ = 0, amplitude_ = 0, stepsPerCycle_ = 1;
  uint16_t logEvery_ = 3, ledSteps_ = 0;
  bool logNow_ = false, done_ = false;
};

#endif
