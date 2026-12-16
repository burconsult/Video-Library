#!/usr/bin/env python3
"""Render the 7.6 s Signal / Night Shift cue to a new stereo WAV."""

import argparse
import sys
import wave
from array import array
from math import exp, sin, sqrt, tau

RATE = 48_000
FRAMES = round(7.6 * RATE)


def render():
    left, right = [0.0] * FRAMES, [0.0] * FRAMES

    def note(start, key, length, gain, pan=0.0, attack=0.013, decay=0.34, detune=0):
        # Piano-like FM tine. The bright partials die away ahead of the body.
        step = tau * 440 * 2 ** ((key - 69 + detune / 100) / 12) / RATE
        first = round(start * RATE)
        duration = round(length * RATE)
        fade = min(duration // 2, round(0.38 * RATE))
        gain_l, gain_r = gain * sqrt(1 - pan), gain * sqrt(1 + pan)
        for i in range(min(duration, FRAMES - first)):
            t = i / RATE
            phase = step * i
            env = (1 - exp(-t / attack)) * exp(-t / decay)
            env *= min(1, (duration - i) / fade) ** 2
            tine = 0.48 * exp(-t / 0.105) * sin(2.007 * phase)
            sample = env * (sin(phase + tine) + 0.19 * sin(2 * phase))
            left[first + i] += gain_l * sample
            right[first + i] += gain_r * sample

    # Two bars at 120 bpm, then the Amaj9 arrives on the picture cut.
    for start, root, chord, length in (
        (0, 38, (57, 61, 64, 66), 2.15),
        (2, 40, (56, 59, 62, 66), 2.15),
        (4, 45, (52, 56, 61, 71), 3.34),
    ):
        note(start, root, length, 0.50, attack=0.036, decay=1.35)
        note(start + 1.25, root + 12, 0.67, 0.20, decay=0.28)
        # Spread each chord across two slightly detuned voices.
        for j, key in enumerate(chord):
            for side in (-1, 1):
                note(start + j * 0.018, key, length, 0.082, side * 0.64,
                     attack=0.19, decay=1.66, detune=side * (3 + j))

    # Answer the rising figure a tone higher, then slow into the final A.
    for start, key, gain in (
        (0.00, 66, 0.44), (0.27, 69, 0.34), (0.75, 76, 0.39),
        (1.27, 73, 0.31), (1.75, 69, 0.24),
        (2.00, 68, 0.45), (2.27, 71, 0.34), (2.75, 78, 0.40),
        (3.27, 76, 0.32), (3.50, 71, 0.26), (3.77, 68, 0.26),
        (4.00, 73, 0.50), (4.50, 76, 0.34), (4.77, 80, 0.24),
        (5.25, 81, 0.36), (5.27, 69, 0.28),
    ):
        final = start >= 5.25
        note(start, key, 2.1 if final else 1.12, gain,
             pan=0.16 * sin(start * 4), decay=0.62 if final else 0.32)

    # Short stereo reflections followed by a dotted eighth cross-delay.
    for lag, feedback in ((0.043, 0.14), (0.071, 0.10), (0.375, 0.17)):
        delay = round(lag * RATE)
        for i in range(delay, FRAMES):
            left[i] += feedback * right[i - delay]
            right[i] += feedback * left[i - delay]

    peak = max(max(map(abs, left)), max(map(abs, right)))
    pcm = array("h")
    for i in range(FRAMES):
        # Leave 5 dB headroom and a quiet tail before the end frame.
        fade = min(1, max(0, (7.48 - i / RATE) / 0.8))
        scale = 18_400 * fade ** 2 / peak
        for channel in (left, right):
            pcm.append(round(scale * channel[i]))
    if sys.byteorder == "big":
        pcm.byteswap()
    return pcm


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", help="path to a new WAV file")
    args = parser.parse_args()
    try:
        with open(args.output, "xb") as output, wave.open(output, "wb") as wav:
            wav.setparams((2, 2, RATE, FRAMES, "NONE", "not compressed"))
            wav.writeframes(render())
    except OSError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
