#!/usr/bin/env python3
"""Occupied bandwidth of a modem's audio from a WAV recording.

  obw.py IN.wav [IN2.wav ...] [--band 100 7000] [--csv OUT.csv]

The recording may be a clean transmit tap (the samples sent to the sound card) or a receive recording through
the channel simulator with noise. Splits the file into 50 ms blocks, finds the bursts (blocks more than 10 dB
above the quietest 10 %), and averages the power spectrum (Welch, Hann, 4096 points, 11.7 Hz bins) over the burst
blocks and over the idle blocks. The idle spectrum (the noise) is subtracted from the burst spectrum, so a
noisy recording still gives the signal's own spectrum, provided its S:N is well above 0 dB (use the strongest
setting, e.g. WGN 40).

Reports, for the signal inside --band:
  99 % OBW     the band holding 99 % of the power, 0.5 % cut from each side (ITU-R SM.328 "occupied bandwidth")
  -26 dB BW    from the lowest to the highest frequency within 26 dB of the spectrum's peak (the "x dB" bandwidth)
  -6 dB BW     the same at 6 dB (the flat top of an OFDM-style spectrum)
  centre       power-weighted centre frequency
This is the AUDIO bandwidth. On FM the RF bandwidth also depends on the radio's deviation (Carson's rule: about
2 x (peak deviation + highest audio frequency)), which the bench does not set.
"""
import argparse, sys, wave

import numpy as np


def read_wav(path):
    with wave.open(str(path)) as w:
        ch, fs, sw = w.getnchannels(), w.getframerate(), w.getsampwidth()
        raw = w.readframes(w.getnframes())
    dt = {2: "<i2", 4: "<i4"}[sw]
    y = np.frombuffer(raw, dt).astype(float) / (2 ** (8 * sw - 1))
    return y.reshape(-1, ch)[:, 0], fs


def welch(x, fs, nfft=4096):
    win = np.hanning(nfft); hop = nfft // 2
    segs = [x[i:i + nfft] * win for i in range(0, len(x) - nfft + 1, hop)]
    if not segs:
        return None, None
    p = np.mean([abs(np.fft.rfft(s)) ** 2 for s in segs], axis=0) / (fs * np.sum(win ** 2))
    return np.fft.rfftfreq(nfft, 1 / fs), p


def xdb(f, p, db):
    m = np.where(p >= p.max() * 10 ** (-db / 10))[0]
    return f[m[0]], f[m[-1]]


def analyse(path, band):
    x, fs = read_wav(path)
    blk = int(0.05 * fs)
    nb = len(x) // blk
    e = np.array([np.mean(x[i * blk:(i + 1) * blk] ** 2) for i in range(nb)]) + 1e-20
    floor = np.percentile(e, 10)
    busy = e > floor * 10
    # a burst block also needs busy neighbours (drops clicks); idle = quiet and 2 blocks from any burst
    burst = busy & np.convolve(busy, [1, 1, 1], "same").astype(bool) & (np.convolve(busy, [1, 1, 1], "same") >= 2)
    near = np.convolve(busy, np.ones(5), "same") > 0
    idle = ~near

    def cat(mask):
        idx = np.where(mask)[0]
        return np.concatenate([x[i * blk:(i + 1) * blk] for i in idx]) if len(idx) else np.array([])

    f, ps = welch(cat(burst), fs)
    if f is None:
        return print(f"{path}: no bursts found")
    _, pn = welch(cat(idle), fs)
    if pn is None:
        pn = np.zeros_like(ps)
    sig = np.clip(ps - pn, 0, None)
    m = (f >= band[0]) & (f <= band[1])
    f, sig, ps_b, pn_b = f[m], sig[m], ps[m], pn[m]
    c = np.cumsum(sig) / np.sum(sig)
    lo, hi = f[np.searchsorted(c, 0.005)], f[np.searchsorted(c, 0.995)]
    l26, h26 = xdb(f, sig, 26); l6, h6 = xdb(f, sig, 6)
    snr = 10 * np.log10(np.sum(ps_b - pn_b).clip(1e-30) / np.sum(pn_b).clip(1e-30)) if pn_b.any() else float("inf")
    cen = np.sum(f * sig) / np.sum(sig)
    secs = burst.sum() * 0.05
    print(f"{path}: {secs:.0f} s of bursts, S:N in band {snr:.1f} dB")
    print(f"  99 % OBW  {hi - lo:6.0f} Hz  ({lo:.0f}-{hi:.0f})")
    print(f"  -26 dB BW {h26 - l26:6.0f} Hz  ({l26:.0f}-{h26:.0f})")
    print(f"  -6 dB BW  {h6 - l6:6.0f} Hz  ({l6:.0f}-{h6:.0f})")
    print(f"  centre    {cen:6.0f} Hz")
    return f, sig, pn_b


ap = argparse.ArgumentParser()
ap.add_argument("files", nargs="+")
ap.add_argument("--band", nargs=2, type=float, default=(100.0, 7000.0))
ap.add_argument("--csv", help="write frequency, signal PSD (dB) and noise PSD (dB) of the last file")
a = ap.parse_args()
r = None
for fn in a.files:
    r = analyse(fn, a.band) or r
if a.csv and r:
    f, s, n = r
    with open(a.csv, "w") as fh:
        fh.write("hz,signal_db,noise_db\n")
        for i in range(len(f)):
            fh.write(f"{f[i]:.1f},{10*np.log10(s[i]+1e-30):.2f},{10*np.log10(n[i]+1e-30):.2f}\n")
