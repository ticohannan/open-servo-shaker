// The AS5600 angle sensor: its registers, what its status means, and I2C done by hand on two ordinary
// pins. Nothing here uses Arduino, so tests/firmware/test_as5600.cpp runs it on a PC against a made-up chip.
// Registers and bits: ams AS5600 data sheet (datasheets/as5600/, register map and STATUS register).
//
// Copyright (c) 2026, Tico Hannan. BSD 3-Clause License, see LICENSE.

#ifndef SHAKER_AS5600_H
#define SHAKER_AS5600_H

#include <stdint.h>

const uint8_t AS5600_ADDRESS = 0x36;
const uint8_t AS5600_STATUS = 0x0B;       // bit 5 MD magnet detected, bit 4 ML too weak, bit 3 MH too strong
const uint8_t AS5600_RAW_ANGLE = 0x0C;    // bits 11 to 8 here, bits 7 to 0 at 0x0D: unscaled, unfiltered by the range settings
const uint8_t AS5600_CONF_HIGH = 0x07;    // settings, upper byte: bits 1 and 0 are SF, the slow filter. Not kept without power.
const uint8_t AS5600_AGC = 0x1A;          // gain the chip has settled on: mid-range is the gap to aim for

// What the STATUS byte says about the magnet, as the word printed in the sketch's first line.
inline const char *as5600Magnet(uint8_t status) {
  if (!(status & 0x20)) return "none";
  if (status & 0x10) return "weak";
  if (status & 0x08) return "strong";
  return "ok";
}

// The slow filter, as the number the sketch prints and takes: 0 settles in 2.2 ms (as delivered, least
// noise: 0.015 degrees RMS), 1 in 1.1 ms, 2 in 0.55 ms, 3 in 0.286 ms (0.043 degrees RMS). Same data sheet.
inline uint8_t as5600Filter(uint8_t confHigh) { return confHigh & 0x03; }
inline uint8_t as5600WithFilter(uint8_t confHigh, uint8_t filter) { return (uint8_t)((confHigh & 0xFC) | (filter & 0x03)); }

inline long as5600Angle(const uint8_t *two) { return ((long)(two[0] & 0x0F) << 8) | two[1]; }

// I2C by hand. Bus gives four things: lowSda(), lowScl() pull a line to ground; freeSda(), freeScl() let it
// go and wait for it to rise; sda() reads the data line. There is no way to drive a line high: a line is
// high only because the resistors on the sensor's board pull it up to that board's supply.
template <class Bus>
struct SoftI2C {
  static void start() { Bus::freeSda(); Bus::freeScl(); Bus::lowSda(); Bus::lowScl(); }
  static void stop() { Bus::lowSda(); Bus::freeScl(); Bus::freeSda(); }

  static bool write(uint8_t b) {            // true when the chip acknowledged the byte
    for (uint8_t i = 0; i < 8; i++, b = (uint8_t)(b << 1)) {
      if (b & 0x80) Bus::freeSda(); else Bus::lowSda();
      Bus::freeScl();
      Bus::lowScl();
    }
    Bus::freeSda();
    Bus::freeScl();
    bool ack = !Bus::sda();
    Bus::lowScl();
    return ack;
  }

  static uint8_t read(bool more) {          // more: another byte follows this one
    uint8_t b = 0;
    Bus::freeSda();
    for (uint8_t i = 0; i < 8; i++) {
      Bus::freeScl();
      b = (uint8_t)((b << 1) | (Bus::sda() ? 1 : 0));
      Bus::lowScl();
    }
    if (more) Bus::lowSda(); else Bus::freeSda();
    Bus::freeScl();
    Bus::lowScl();
    Bus::freeSda();
    return b;
  }

  // n bytes starting at a register. False when the chip did not answer; a missing chip costs one short try.
  static bool readRegisters(uint8_t address, uint8_t reg, uint8_t *out, uint8_t n) {
    start();
    bool ok = write((uint8_t)(address << 1)) && write(reg);
    if (ok) {
      start();
      ok = write((uint8_t)((address << 1) | 1));
    }
    for (uint8_t i = 0; ok && i < n; i++) out[i] = read(i + 1 < n);
    stop();
    return ok;
  }

  // One byte into a register. The sketch uses this for the settings byte alone (AS5600_CONF_HIGH).
  static bool writeRegister(uint8_t address, uint8_t reg, uint8_t value) {
    start();
    bool ok = write((uint8_t)(address << 1)) && write(reg) && write(value);
    stop();
    return ok;
  }
};

#endif
