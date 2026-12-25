// PC test of firmware/servo_shaker/as5600.h: the hand-made I2C against a made-up AS5600 on a made-up
// two-wire bus. Build and run: see tests/test_firmware_core.py.
// Copyright (c) 2026, Tico Hannan. BSD 3-Clause License, see LICENSE.

#include <cstdio>
#include <cstring>

#include "../../firmware/servo_shaker/as5600.h"

static int failures = 0;
#define CHECK(what) do { if (!(what)) { std::printf("FAILED line %d: %s\n", __LINE__, #what); failures++; } } while (0)

// A two-wire bus with pull-ups: a line is high unless the controller or the chip pulls it low.
// The chip follows the I2C rules of its data sheet: start and stop, its address, an address pointer set by
// a write, bytes sent on a read until the controller stops acknowledging, and a pointer that steps on
// except from the raw angle's low byte, which goes back to its high byte.
struct Chip {
  uint8_t address = 0x36;
  bool present = true;
  uint8_t reg[256];
  // lines as each side leaves them: true = let go
  bool mSda = true, mScl = true, cSda = true;
  bool scl = true, sda = true;
  enum Phase { IDLE, RECEIVE, ACK, SEND, MASTER_ACK } phase = IDLE;
  bool addressed = false, reading = false, firstByte = false, pointerSet = false;
  int written[8], writes = 0;               // which registers were written to
  uint8_t shift = 0, pointer = 0, out = 0;
  int bits = 0, sendBit = 0;
  int starts = 0, stops = 0, clocks = 0;
  bool dataMovedWhileClockHigh = false;     // other than a start or a stop made by the controller on purpose

  Chip() { std::memset(reg, 0, sizeof(reg)); }

  uint8_t next() {
    uint8_t value = reg[pointer];
    pointer = pointer == 0x0D ? 0x0C : (uint8_t)(pointer + 1);
    return value;
  }

  void settle() {
    bool newScl = mScl, newSda = mSda && cSda;
    if (!present) cSda = true;
    if (scl && newScl && sda != newSda) {                 // data moved with the clock high
      if (!newSda) { starts++; phase = RECEIVE; bits = 0; shift = 0; firstByte = true; addressed = false; pointerSet = false; cSda = true; }
      else { stops++; phase = IDLE; cSda = true; }
      sda = mSda && cSda;
      return;
    }
    if (!scl && newScl) {                                 // clock rises: both sides read the data line
      clocks++;
      if (phase == RECEIVE) { shift = (uint8_t)((shift << 1) | (newSda ? 1 : 0)); bits++; }
      else if (phase == MASTER_ACK) reading = !newSda;    // acknowledged: another byte is wanted
    } else if (scl && !newScl && present) {               // clock falls: the chip may change the data line
      if (phase == RECEIVE && bits == 8) {
        bits = 0;
        if (firstByte) {
          firstByte = false;
          addressed = (shift >> 1) == address;
          reading = shift & 1;
          if (addressed) { cSda = false; phase = ACK; } else phase = IDLE;
        } else if (!pointerSet) {
          pointer = shift;
          pointerSet = true;
          cSda = false;
          phase = ACK;
        } else {                                          // a byte written into the register the pointer names
          if (writes < 8) written[writes] = pointer;
          writes++;
          reg[pointer] = shift;
          pointer = (uint8_t)(pointer + 1);
          cSda = false;
          phase = ACK;
        }
      } else if (phase == ACK) {
        cSda = true;
        if (reading) { out = next(); cSda = (out & 0x80) != 0; sendBit = 6; phase = SEND; }
        else phase = RECEIVE;
      } else if (phase == SEND) {
        if (sendBit >= 0) { cSda = ((out >> sendBit) & 1) != 0; sendBit--; }
        else { cSda = true; phase = MASTER_ACK; }
      } else if (phase == MASTER_ACK) {
        if (reading) { out = next(); cSda = (out & 0x80) != 0; sendBit = 6; phase = SEND; }
        else { cSda = true; phase = IDLE; }
      }
    }
    scl = newScl;
    sda = mSda && cSda;
  }
};

static Chip *chip = nullptr;
struct TestBus {
  static void lowSda() { chip->mSda = false; chip->settle(); }
  static void lowScl() { chip->mScl = false; chip->settle(); }
  static void freeSda() { chip->mSda = true; chip->settle(); }
  static void freeScl() { chip->mScl = true; chip->settle(); }
  static bool sda() { return chip->sda; }
};
typedef SoftI2C<TestBus> I2C;

int main() {
  {                                                      // the raw angle, for values that exercise every bit
    Chip c;
    chip = &c;
    const int values[] = {0, 1, 2048, 2051, 4095, 0x0A5A, 0x0555, 0x0F00, 0x00FF};
    for (int value : values) {
      c.reg[0x0C] = (uint8_t)(0xF0 | (value >> 8));      // the unused top bits set: the sketch must drop them
      c.reg[0x0D] = (uint8_t)(value & 0xFF);
      uint8_t two[2] = {0, 0};
      CHECK(I2C::readRegisters(AS5600_ADDRESS, AS5600_RAW_ANGLE, two, 2));
      CHECK(as5600Angle(two) == value);
      CHECK(c.phase == Chip::IDLE && c.mSda && c.mScl && c.sda && c.scl);    // the bus is left free
    }
    CHECK(c.starts == 2 * 9 && c.stops == 9);            // a start, a repeated start and a stop per reading
    CHECK(c.clocks == 9 * (9 * 5 + 2));                  // five bytes of nine clocks; the clock also rises before the repeated start and before the stop
  }
  {                                                      // single registers: status and gain
    Chip c;
    chip = &c;
    c.reg[AS5600_STATUS] = 0x20;
    c.reg[AS5600_AGC] = 117;
    uint8_t status = 0, gain = 0;
    CHECK(I2C::readRegisters(AS5600_ADDRESS, AS5600_STATUS, &status, 1) && status == 0x20);
    CHECK(I2C::readRegisters(AS5600_ADDRESS, AS5600_AGC, &gain, 1) && gain == 117);
  }
  {                                                      // the filter setting: one byte into one register, the rest of it kept
    Chip c;
    chip = &c;
    c.reg[AS5600_CONF_HIGH] = 0x24;                      // other settings in the same byte, filter 0
    uint8_t conf = 0;
    CHECK(I2C::readRegisters(AS5600_ADDRESS, AS5600_CONF_HIGH, &conf, 1) && as5600Filter(conf) == 0);
    CHECK(I2C::writeRegister(AS5600_ADDRESS, AS5600_CONF_HIGH, as5600WithFilter(conf, 3)));
    CHECK(c.reg[AS5600_CONF_HIGH] == 0x27 && c.writes == 1 && c.written[0] == AS5600_CONF_HIGH);
    CHECK(c.reg[0xFF] == 0);                             // the register whose commands store for good: never touched
    CHECK(I2C::readRegisters(AS5600_ADDRESS, AS5600_CONF_HIGH, &conf, 1) && as5600Filter(conf) == 3);
    CHECK(c.phase == Chip::IDLE && c.mSda && c.mScl && c.sda && c.scl);
    CHECK(as5600WithFilter(0xFF, 0) == 0xFC && as5600WithFilter(0x00, 2) == 0x02 && as5600WithFilter(0x00, 7) == 0x03);
    c.present = false;
    CHECK(!I2C::writeRegister(AS5600_ADDRESS, AS5600_CONF_HIGH, 0x03) && c.mSda && c.mScl);
  }
  {                                                      // no chip, a chip at another address: a short try, no answer, bus left free
    Chip c;
    chip = &c;
    c.present = false;
    uint8_t two[2] = {7, 7};
    CHECK(!I2C::readRegisters(AS5600_ADDRESS, AS5600_RAW_ANGLE, two, 2));
    CHECK(c.clocks == 9 + 1 && c.stops == 1 && c.mSda && c.mScl);    // the address byte and the stop, nothing more
    Chip other;
    chip = &other;
    other.address = 0x40;
    CHECK(!I2C::readRegisters(AS5600_ADDRESS, AS5600_RAW_ANGLE, two, 2));
    CHECK(other.mSda && other.mScl && other.sda);
  }
  {                                                      // what the status byte means
    CHECK(!std::strcmp(as5600Magnet(0x00), "none") && !std::strcmp(as5600Magnet(0x20), "ok"));
    CHECK(!std::strcmp(as5600Magnet(0x30), "weak") && !std::strcmp(as5600Magnet(0x28), "strong"));
    CHECK(!std::strcmp(as5600Magnet(0x10), "none"));     // too weak to be detected at all
  }
  if (failures) { std::printf("%d checks failed\n", failures); return 1; }
  std::printf("all checks passed\n");
  return 0;
}
