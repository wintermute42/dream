"""#336: the knob box's part of the receiver's firmware – firmware/lib/DreamRadio/src/DreamKnobs.h compiled for this
computer: the unit's counts become whole detents (two counts are one; a single count left alone is one too; a turn back
drops a half), and the lines the receiver says are the ones receiver.py takes. Skipped without a C++ compiler; nothing
touches a device."""
import subprocess

import pytest

import knobs
import receiver
from test_firmware_radio import CXX, HEADER, run
from test_receiver import RX, feed, fake, hline, rx, wear  # noqa: F401

PROGRAM = r"""
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "DreamKnobs.h"
using namespace dream_knobs;
int main(int argc, char** argv) {
  if (argc > 1 && strcmp(argv[1], "lines") == 0) {
    char out[40];
    turnLine(out, sizeof out, 0, 1); fputs(out, stdout);
    turnLine(out, sizeof out, 7, -12); fputs(out, stdout);
    pressLine(out, sizeof out, 3, true); fputs(out, stdout);
    pressLine(out, sizeof out, 3, false); fputs(out, stdout);
    switchLine(out, sizeof out, true); fputs(out, stdout);
    boxLine(out, sizeof out, true, 2, false); fputs(out, stdout);
    boxLine(out, sizeof out, false, 0, false); fputs(out, stdout);
    return 0;
  }
  Detents d;                                                // "raw@ms" … → the detents said at each reading
  for (int a = 1; a < argc; a++) {
    const char* at = strchr(argv[a], '@');
    const long raw = strtol(argv[a], nullptr, 10);
    const unsigned long ms = at ? strtoul(at + 1, nullptr, 10) : 0;
    if (strcmp(argv[a], "reset") == 0) { d.reset(); printf("r "); continue; }
    printf("%d ", d.step(static_cast<int32_t>(raw), static_cast<uint32_t>(ms)));
  }
  printf("\n");
  return 0;
}
"""


@pytest.fixture(scope="module")
def prog(tmp_path_factory):
    if not CXX:
        pytest.skip("no C++ compiler")
    d = tmp_path_factory.mktemp("knobs")
    src, exe = d / "knobs.cpp", d / "knobs"
    src.write_text(PROGRAM)
    subprocess.run([CXX, "-std=c++11", "-Wall", "-Werror", "-I", HEADER, str(src), "-o", str(exe)], check=True,
                   capture_output=True, timeout=120)
    return str(exe)


def detents(prog, *readings) -> list:
    return [int(x) if x != "r" else x for x in run(prog, *readings)[0].split()]


def test_the_first_reading_only_primes(prog):
    assert detents(prog, "1000@0", "1000@10") == [0, 0]


def test_two_counts_are_one_detent_however_they_come(prog):
    assert detents(prog, "0@0", "2@10", "4@20", "6@30") == [0, 1, 1, 1]
    assert detents(prog, "0@0", "1@10", "2@20") == [0, 0, 1]               # split over two readings
    assert detents(prog, "0@0", "10@10") == [0, 5]                          # fast: five at once
    assert detents(prog, "0@0", "-2@10", "-6@20") == [0, -1, -2]


def test_a_single_count_left_alone_is_a_detent_too(prog):
    settle = 120
    # two, then one alone (the unit's odd step), then two again: three detents, never a jump or a gap
    assert detents(prog, "0@0", "2@10", "3@20", f"3@{20 + settle - 10}", f"3@{20 + settle}", f"5@{40 + settle}") \
        == [0, 1, 0, 0, 1, 1]


def test_a_turn_back_drops_the_half_detent(prog):
    assert detents(prog, "0@0", "1@10", "0@20", "-2@30") == [0, 0, 0, -1]


def test_the_counter_wrapping_around_is_no_jump(prog):
    assert detents(prog, "2147483646@0", "-2147483648@10") == [0, 1]


def test_plugged_in_again_it_primes_anew(prog):
    assert detents(prog, "0@0", "2@10", "reset", "500@20", "502@30") == [0, 1, "r", 0, 1]


def test_the_lines_are_the_ones_dream_takes(prog, rx, monkeypatch):
    lines = run(prog, "lines")
    assert lines == ["E 1 1", "E 8 -12", "F 4 1", "F 4 0", "S 1", "X 1 2 0", "X 0"]
    got = []
    monkeypatch.setattr(receiver, "knob_event", lambda *a: got.append(a[:3]))
    knobs.box = knobs.Box()
    feed(rx, hline(), lines[5], *lines[:5])
    assert got == [("turn", 1, 1), ("turn", 8, -12), ("press", 4, 1), ("press", 4, 0), ("switch", 0, 1)]
    feed(rx, lines[6])
    assert knobs.box.there is False
    knobs.box = knobs.Box()
