#!/usr/bin/env python3
"""Cut the transmit bursts out of a transmit-side recording (e.g. a WASAPI loopback capture) and join them,
dropping the silence between, so the result can be replayed as continuous modem signal.

  burst_cut.py IN.wav OUT.wav [--min-burst 0.3] [--seconds 120] [--floor -60]

Blocks of 10 ms above --floor dBFS are signal; bursts shorter than --min-burst s are dropped (clicks, short
acknowledgements can be kept by lowering it). Joins use 5 ms raised-cosine fades. Prints bursts used, peak and rms.
"""
import argparse, wave
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("inp"); ap.add_argument("out")
ap.add_argument("--min-burst", type=float, default=0.3)
ap.add_argument("--seconds", type=float, default=120)
ap.add_argument("--floor", type=float, default=-60)
a = ap.parse_args()
with wave.open(a.inp) as w:
    fs = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, w.getnchannels())[:, 0].astype(float) / 32768
blk = fs // 100
nb = len(x) // blk
e = 10 * np.log10(np.array([np.mean(x[i * blk:(i + 1) * blk] ** 2) for i in range(nb)]) + 1e-20)
on = e > a.floor
runs, i = [], 0
while i < nb:
    if on[i]:
        j = i
        while j < nb and on[j]:
            j += 1
        if (j - i) * blk / fs >= a.min_burst:
            runs.append((i * blk, j * blk))
        i = j
    else:
        i += 1
f = int(0.005 * fs); ramp = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, f))
parts, tot = [], 0
for s, t in runs:
    y = x[s:t].copy(); y[:f] *= ramp; y[-f:] *= ramp[::-1]
    parts.append(y); tot += len(y)
    if tot >= a.seconds * fs:
        break
y = np.concatenate(parts)[:int(a.seconds * fs)]
with wave.open(a.out, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(fs)
    w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
pk = 20 * np.log10(np.max(np.abs(y))); rms = 20 * np.log10(np.sqrt(np.mean(y ** 2)))
print(f"{len(runs)} bursts found, {len(parts)} used, {len(y) / fs:.1f} s; peak {pk:.1f} dBFS, rms {rms:.1f} dBFS, "
      f"peak-to-rms {pk - rms:.1f} dB")
