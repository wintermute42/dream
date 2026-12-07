// The knob box (#336): an M5Stack Unit 8Encoder (U153: 8 endless knobs with a push button each, one toggle switch,
// 9 RGB LEDs; an STM32F030 at I2C address 0x41) on the Grove port of the USB receiver (AtomS3 Lite). The receiver reads
// it and tells Dream over its serial line (DreamRadio.h); Dream decides what a knob moves (receiver.py, knobs.py).
//
// The unit's registers (firmware V1, as M5Stack's and RobTillaart's M5ROTATE8 libraries read them):
//   0x00 + 4k  knob k's counter, int32 little-endian (k = 0 … 7)
//   0x50 + k   knob k's button: 0 pressed, 1 released
//   0x60       the switch: 0 or 1
//   0x70 + 3k  LED k's colour, R G B (k = 0 … 8; 8 is the one beside the switch)
//   0xFE       the unit's firmware version
//
// The counter moves by two per detent and now and then by one (M5ROTATE8's notes). Detents turns the counts into
// whole detents: two counts are one detent; a single count that stays alone (the knob rests in its detent, SETTLE_MS) is
// one too; a turn back drops a half detent. So every detent is one step, never two and never none.
//
// Everything here is pure C++ without the Arduino core: the same header compiles on the receiver and on a computer
// (tests/test_firmware_knobs.py).
#pragma once
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>

namespace dream_knobs {

static const uint8_t ADDRESS = 0x41;
static const uint8_t REG_COUNTER = 0x00, REG_BUTTON = 0x50, REG_SWITCH = 0x60, REG_RGB = 0x70, REG_VERSION = 0xFE;
static const int KNOBS = 8;
static const int LEDS = 9;                       // one per knob, the ninth beside the switch
static const int COUNTS_PER_DETENT = 2;
static const uint32_t SETTLE_MS = 120;           // a single count alone this long: the knob rests, it was a detent
static const uint32_t POLL_MS = 10;              // read the unit this often
static const uint32_t PROBE_MS = 1000;           // without a unit: look for one this often (it can be plugged in live)

// one knob's counts → detents
class Detents {
 public:
  // the counter read just now: the whole detents turned since the last call (negative: anticlockwise)
  int step(int32_t raw, uint32_t now) {
    if (!primed_) {                              // the first reading (also after the unit was plugged in again)
      primed_ = true;
      last_ = raw;
      acc_ = 0;
      return 0;
    }
    const int32_t delta = static_cast<int32_t>(static_cast<uint32_t>(raw) - static_cast<uint32_t>(last_));
    last_ = raw;
    if (delta != 0) {
      if ((delta > 0 && acc_ < 0) || (delta < 0 && acc_ > 0)) acc_ = 0;   // turned back: the half detent is dropped
      acc_ += delta;
      changedAt_ = now;
    }
    int out = acc_ / COUNTS_PER_DETENT;          // whole detents (towards zero)
    acc_ -= out * COUNTS_PER_DETENT;
    if (acc_ != 0 && now - changedAt_ >= SETTLE_MS) {   // a single count left alone: the knob rests in a detent
      out += acc_ > 0 ? 1 : -1;
      acc_ = 0;
    }
    return out;
  }
  void reset() { primed_ = false; acc_ = 0; }

 private:
  bool primed_ = false;
  int32_t last_ = 0;
  int32_t acc_ = 0;
  uint32_t changedAt_ = 0;
};

// ---------- what the receiver says about the box (one line each, see DreamRadio.h) ----------
// E <knob 1…8> <detents>     turned (signed, never 0)
inline int turnLine(char* out, size_t cap, int knob, int detents) {
  return snprintf(out, cap, "E %d %d\n", knob + 1, detents);
}
// F <knob 1…8> 1|0          its button pressed / released
inline int pressLine(char* out, size_t cap, int knob, bool down) {
  return snprintf(out, cap, "F %d %d\n", knob + 1, down ? 1 : 0);
}
// S 1|0                     the switch
inline int switchLine(char* out, size_t cap, bool on) { return snprintf(out, cap, "S %d\n", on ? 1 : 0); }
// X 1 <unit version> <switch> | X 0     the box is there (with every H line and at once on a change) or not
inline int boxLine(char* out, size_t cap, bool there, int version, bool on) {
  return there ? snprintf(out, cap, "X 1 %d %d\n", version, on ? 1 : 0) : snprintf(out, cap, "X 0\n");
}

}  // namespace dream_knobs
