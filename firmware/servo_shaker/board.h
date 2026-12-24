// The board's side of the servo shaker: the servo pulse, the pulse-period tick, and the pins.
// Two boards: Arduino Mega 2560 (and Uno, same timer) and Teensy 4.1.
//
//                         Mega 2560        Uno              Teensy 4.1
//   Servo signal          D11 (OC1A)       D9 (OC1A)        5, through a 5 V buffer (74AHCT125) where one is on hand
//   Sync LED              D13 (on board)   D13 (on board)   2 (13, the on-board LED, is the SPI clock)
//   Angle, analog         A0               A0               15 (A1), 3.3 V at most
//   Angle, AS5600 (I2C)   D20 SDA, D21 SCL A4 SDA, A5 SCL   18 SDA, 19 SCL
//   Angle, AS5600 (soft)  D22 SDA, D23 SCL D4 SDA, D5 SCL   not offered: use the line above
//   A 3.3 V AS5600 board goes on the "soft" pins of a Mega or Uno, or on its I2C pins through a level shifter;
//   never directly on a Mega's or Uno's I2C pins (docs/controllers-and-voltages.md).
//
// Copyright (c) 2026, Tico Hannan. BSD 3-Clause License, see LICENSE.

#ifndef SHAKER_BOARD_H
#define SHAKER_BOARD_H

#include <Arduino.h>

#if defined(__AVR_ATmega2560__) || defined(__AVR_ATmega328P__)

// Timer1 makes the pulse in hardware: counting at 2 MHz (16 MHz / 8), one count is 0.5 us (calculated),
// finer than the DS3235's 2 us dead band (documented: its data sheet). The compare value written during
// one period takes effect at the start of the next, so a commanded angle leaves exactly one period after
// its k. The board's 16 MHz resonator sets every time here; its error is not known until measured.
#if F_CPU != 16000000L
#error "This timer setup is for a 16 MHz board."
#endif
#if defined(__AVR_ATmega2560__)
#define BOARD_NAME "mega2560"
const uint8_t SERVO_PIN = 11;                        // OC1A on the Mega 2560
#else
#define BOARD_NAME "uno"
const uint8_t SERVO_PIN = 9;                         // OC1A on the Uno
#endif
const uint8_t SYNC_LED_PIN = LED_BUILTIN;
const uint8_t ANGLE_PIN = A0;
#if defined(__AVR_ATmega2560__)
const uint8_t SOFT_SDA_PIN = 22;                     // ordinary pins: no I2C hardware, no resistors to 5 V on the board
const uint8_t SOFT_SCL_PIN = 23;
#else
const uint8_t SOFT_SDA_PIN = 4;
const uint8_t SOFT_SCL_PIN = 5;
#endif
#define SOFT_SDA_PIN SOFT_SDA_PIN
const int ANGLE_ANALOG_BITS = 10;
const uint16_t PERIOD_TICKS = 6667;                  // 3333.5 us: 299.985 pulses a second (calculated), inside the
const float UPDATE_HZ = 2000000.0f / PERIOD_TICKS;   // DS3235's 50 to 330 Hz (documented)

volatile uint8_t pendingTicks = 0;
ISR(TIMER1_OVF_vect) { pendingTicks++; }

inline void boardWritePulse(float us) {
  uint16_t ticks = (uint16_t)(us * 2.0f + 0.5f) - 1;
  noInterrupts();
  OCR1A = ticks;
  interrupts();
}

inline void boardBegin(float us) {
  TCCR1A = 0;
  TCCR1B = 0;
  ICR1 = PERIOD_TICKS - 1;
  boardWritePulse(us);
  TCNT1 = 0;
  TCCR1A = _BV(COM1A1) | _BV(WGM11);                 // fast PWM with ICR1 as the top, output on OC1A
  TCCR1B = _BV(WGM13) | _BV(WGM12) | _BV(CS11);      // prescale 8
  TIMSK1 = _BV(TOIE1);
  pinMode(SERVO_PIN, OUTPUT);
}

// True once for every pulse period that has passed.
inline bool boardTick() {
  noInterrupts();
  uint8_t waiting = pendingTicks;
  if (waiting) pendingTicks = waiting - 1;
  interrupts();
  return waiting != 0;
}

#elif defined(ARDUINO_TEENSY41) || defined(ARDUINO_TEENSY40)

// The pulse comes from the pin's FlexPWM timer at 15 bits per period: one step is 0.10 us (calculated).
// A second timer counts the periods. The two are not locked to each other, so a commanded angle leaves
// between zero and one period (3.3 ms) after its k.
#define BOARD_NAME "teensy41"
const uint8_t SERVO_PIN = 5;
const uint8_t SYNC_LED_PIN = 2;
const uint8_t ANGLE_PIN = 15;
const int ANGLE_ANALOG_BITS = 12;
const float PERIOD_US = 3333.0f;                     // 300.03 pulses a second (calculated)
const float UPDATE_HZ = 1.0e6f / PERIOD_US;

IntervalTimer periodTimer;
volatile uint32_t pendingTicks = 0;
void periodTick() { pendingTicks = pendingTicks + 1; }

inline void boardWritePulse(float us) { analogWrite(SERVO_PIN, (int)(us / PERIOD_US * 32768.0f + 0.5f)); }

inline void boardBegin(float us) {
  analogWriteResolution(15);
  analogWriteFrequency(SERVO_PIN, UPDATE_HZ);
  analogReadResolution(ANGLE_ANALOG_BITS);
  boardWritePulse(us);
  periodTimer.begin(periodTick, PERIOD_US);
}

inline bool boardTick() {
  noInterrupts();
  uint32_t waiting = pendingTicks;
  if (waiting) pendingTicks = waiting - 1;
  interrupts();
  return waiting != 0;
}

#else
#error "Board not supported: Arduino Mega 2560, Arduino Uno or Teensy 4.1."
#endif

#endif
