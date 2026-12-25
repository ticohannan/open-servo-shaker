// PC test of firmware/servo_shaker/shaker_core.h. Build and run: see tests/test_firmware_core.py.
// Copyright (c) 2026, Tico Hannan. BSD 3-Clause License, see LICENSE.

#include <cstdio>
#include <vector>

#include "../../firmware/servo_shaker/shaker_core.h"

static int failures = 0;
#define CHECK(what) do { if (!(what)) { std::printf("FAILED line %d: %s\n", __LINE__, #what); failures++; } } while (0)
static bool near(double a, double b, double tol) { return std::fabs(a - b) <= tol; }

int main() {
  const float hz = 2000000.0f / 6667;                  // the Mega's pulse rate
  {                                                    // a swing: frequency, amplitude, ramps, log rows, end
    ShakerCore c(hz);
    CHECK(c.handle("swing 5 5 4") == REPLY_SWING);
    CHECK(near(c.frequencyHz(), 5.0, 1e-4) && near(c.seconds(), 4.0, 0.01) && c.k0() == 1 && c.logEvery() == 3);
    std::vector<float> deg;
    int rows = 0, ledOn = 0;
    bool done = false;
    while (!done) {
      deg.push_back(c.step());
      rows += c.logNow();
      ledOn += c.ledOn();
      done = c.takeDone();
      CHECK(deg.size() < 5000);
      if (deg.size() >= 5000) break;
    }
    CHECK(deg.size() == 1201 && c.state() == ShakerCore::HOLD && near(c.deg(), 0, 1e-6));
    CHECK(rows == 400 && ledOn == 31);                 // every third pulse; LED for 0.1 s from the first, and on again at the end
    int after = 0;
    for (int i = 0; i < 100; i++) { c.step(); after += c.ledOn(); }
    CHECK(after == 29);                                // 30 steps in all from the swing's end
    CHECK(near(deg[0], 0, 1e-6));
    float peakFirst = 0, peakMid = 0, biggestStep = 0;
    for (size_t i = 0; i < deg.size(); i++) {
      if (i < 60) peakFirst = fmaxf(peakFirst, fabsf(deg[i]));              // the first cycle is still growing
      if (i >= 300 && i < 900) peakMid = fmaxf(peakMid, fabsf(deg[i]));
      if (i) biggestStep = fmaxf(biggestStep, fabsf(deg[i] - deg[i - 1]));
    }
    CHECK(peakFirst < 4.6f && near(peakMid, 5.0, 0.01));
    CHECK(biggestStep <= 5.0f * 6.2831853f * 5.0f / hz * 1.01f);            // never faster than the sine itself
    // a quarter cycle into the steady part the command is at its peak: 1.25 s = cycle 6.25
    CHECK(near(deg[375], 5.0 * std::sin(6.2831853 * 5.0 * 375 / hz), 0.01));
    CHECK(near(c.pulseUs(), 1500.0, 1e-3));
  }
  {                                                    // the phase does not drift over a long swing
    ShakerCore c(hz);
    CHECK(c.handle("swing 10 0.1 3600") == REPLY_SWING);
    double f = c.frequencyHz();
    CHECK(near(f, 0.1, 1e-6));
    float got = 0;
    const uint32_t n = 900000;                         // 50 minutes
    for (uint32_t i = 0; i <= n; i++) got = c.step();
    // the phase counter's own frequency, in double, is what the sketch reports
    double inc = std::floor(0.1f / hz * 4294967296.0f + 0.5f);
    CHECK(near(got, 10.0 * std::sin(6.283185307179586 * std::fmod(inc * n / 4294967296.0, 1.0)), 0.001));
  }
  {                                                    // refusals
    ShakerCore c(hz);
    CHECK(c.handle("swing 30 2 10") == REFUSED_SPEED);                     // 377 deg/s
    CHECK(c.handle("swing 30 1.5 10") == REPLY_SWING);                     // 283 deg/s
    CHECK(c.handle("swing 5 5 10") == REFUSED_BUSY && c.handle("to 10") == REFUSED_BUSY);
    ShakerCore d(hz);
    CHECK(d.handle("swing 46 0.1 10") == REFUSED_RANGE && d.handle("swing 1 31 10") == REFUSED_RANGE);
    CHECK(d.handle("swing 0 1 10") == REFUSED_RANGE && d.handle("swing 5 5 0") == REFUSED_RANGE);
    CHECK(d.handle("swing 5 5") == REPLY_UNKNOWN && d.handle("swing 5 5 5 5") == REPLY_UNKNOWN);
    CHECK(d.handle("to 50") == REFUSED_RANGE && d.handle("") == REPLY_NONE && d.handle("hello") == REPLY_UNKNOWN);
    CHECK(d.handle("slope 1") == REFUSED_VALUE && d.handle("log 0") == REFUSED_VALUE && d.handle("status") == REPLY_STATUS);
  }
  {                                                    // moves are slow; a swing is about the angle held
    ShakerCore c(hz);
    CHECK(c.handle("to 20") == REPLY_TO);
    int steps = 0;
    float last = 0, biggest = 0;
    while (c.state() == ShakerCore::MOVE && steps < 1000) {
      float d = c.step();
      biggest = fmaxf(biggest, d - last);
      last = d;
      steps++;
    }
    CHECK(near(c.deg(), 20, 1e-5) && steps == 100 && near(biggest, 60.0 / hz, 1e-4));   // 20 deg at 60 deg/s
    CHECK(near(c.pulseUs(), 1500 + 20 * 2000.0 / 180.0, 0.01));
    CHECK(c.handle("swing 30 0.5 10") == REFUSED_RANGE);                    // 20 + 30 is past 45
    CHECK(c.handle("swing 10 1 10") == REPLY_SWING && near(c.centreDeg(), 20, 1e-5));
    float low = 99, high = -99;
    for (int i = 0; i < 1500; i++) { float d = c.step(); low = fminf(low, d); high = fmaxf(high, d); }
    CHECK(near(low, 10, 0.01) && near(high, 30, 0.01));
    CHECK(c.handle("stop") == REPLY_STOP);                                  // over one more cycle
    int left = 0;
    while (!c.takeDone() && left < 2000) { c.step(); left++; }
    CHECK(left >= 300 && left <= 302 && near(c.deg(), 20, 1e-5));
    CHECK(c.handle("center") == REPLY_CENTER);
    for (int i = 0; i < 200; i++) c.step();
    CHECK(near(c.deg(), 0, 1e-5) && c.state() == ShakerCore::HOLD);
  }
  {                                                    // settings: slope, log rate, pulse limits, flash
    ShakerCore c(hz);
    CHECK(c.handle("slope 10.3") == REPLY_SLOPE && c.handle("log 1") == REPLY_LOG && c.logEvery() == 1);
    CHECK(c.handle("to 40") == REPLY_TO);
    for (int i = 0; i < 400; i++) c.step();
    CHECK(near(c.pulseUs(), 1500 + 412.0, 0.01));
    c.settings.maxUs = 1800;
    CHECK(near(c.pulseUs(), 1800, 1e-3));                                   // never outside the pulse range
    CHECK(c.handle("swing 5 1 5") == REFUSED_RANGE);                        // the swing would leave it
    CHECK(c.handle("flash") == REPLY_FLASH);
    int on = 0;
    for (int i = 0; i < 100; i++) { c.step(); on += c.ledOn(); }
    CHECK(on == 30);
  }
  {                                                    // the sensor's filter setting
    ShakerCore c(hz);
    CHECK(c.settings.filter == 3);
    CHECK(c.handle("filter 0") == REPLY_FILTER && c.settings.filter == 0);
    CHECK(c.handle("filter 4") == REFUSED_VALUE && c.handle("filter 1.5") == REFUSED_VALUE && c.handle("filter -1") == REFUSED_VALUE);
    CHECK(c.settings.filter == 0);
    CHECK(c.handle("swing 5 1 5") == REPLY_SWING && c.handle("filter 3") == REFUSED_BUSY && c.settings.filter == 0);
  }
  std::printf(failures ? "%d check(s) failed\n" : "all checks passed\n", failures);
  return failures ? 1 : 0;
}
