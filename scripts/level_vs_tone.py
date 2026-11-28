#!/usr/bin/env python3
"""Received level of a modem's data against the reference tone, for setting levels (D5: equal
average power). Both are read from station 1's microphone in one `hfbench audio listen` recording
(band power per ~21 ms block, in the recording's band: 300-3,300 Hz, or 300-6,300 Hz for wide modes
with --band 300 6300), so the band, the receive chain and the noise are the same for both.

  tone: the blocks between --tone-from and --tone-to (station 2 playing the -6 dBFS 1,500 Hz
        calibration tone, e.g. ionos_bwcheck.py), median power less the noise
  data: station 2's transmissions from the transmit-side log (tx_crest_log.py, "st": 2) of at least
        --min-s seconds inside [--from, --to], each trimmed by 0.1 s at both ends; median block power
        less the noise, per burst, then the median over bursts (and their 10-90 % spread)
  noise: median block power in the quiet stretches of the same recording (no station transmitting by
        the transmit log, and not in the tone window), within [--noise-from, --noise-to] if given

Prints data - tone in dB (0 = at the reference; aim for 0 +- 1 dB), each one's S:N against the noise,
and the transmit-side level (mean dBFS, PAPR at 0.01 %) of the same bursts.
usage: level_vs_tone.py --listen listen6k-...json [...] --tx txcrest.jsonl --tone-from ISO --tone-to ISO
                        --from ISO --to ISO [--min-s 1.0]"""
import argparse, json, math, statistics as st
from datetime import datetime, timezone


def ts(s: str) -> float:
    d = datetime.fromisoformat(s)
    return (d if d.tzinfo else d.replace(tzinfo=timezone.utc)).timestamp()


def db(x: float) -> float:
    return 10 * math.log10(max(x, 1e-20))


ap = argparse.ArgumentParser()
ap.add_argument("--listen", nargs="+", required=True)
ap.add_argument("--tx", required=True)
ap.add_argument("--tone-from", required=True); ap.add_argument("--tone-to", required=True)
ap.add_argument("--from", dest="t_from", required=True); ap.add_argument("--to", dest="t_to", required=True)
ap.add_argument("--noise-from"); ap.add_argument("--noise-to")
ap.add_argument("--min-s", type=float, default=1.0)
a = ap.parse_args()

mic, band = [], None
for f in a.listen:
    j = json.load(open(f))
    band = j.get("band_hz", band)
    mic += [tuple(x) for x in j["series"]["1"]]
mic.sort()
tx = [json.loads(l) for l in open(a.tx) if l.strip()]
busy = [(b["t0"] - 0.3, b["t1"] + 0.3) for b in tx]
t0, t1 = ts(a.tone_from), ts(a.tone_to)
lo, hi = ts(a.t_from), ts(a.t_to)


def in_any(t, ivs):
    return any(x <= t <= y for x, y in ivs)


nlo = ts(a.noise_from) if a.noise_from else min(t0, lo) - 600
nhi = ts(a.noise_to) if a.noise_to else max(t1, hi) + 600
quiet = [p for t, p in mic if nlo <= t <= nhi and not in_any(t, busy) and not (t0 - 2 <= t <= t1 + 2)]
noise = st.median(quiet)
tone_p = st.median([p for t, p in mic if t0 + 1 <= t <= t1 - 1]) - noise

bursts = [b for b in tx if b["st"] == 2 and b["s"] >= a.min_s and lo <= b["t0"] and b["t1"] <= hi]
per = []
for b in bursts:
    pts = [p for t, p in mic if b["t0"] + 0.1 <= t <= b["t1"] - 0.1]
    if len(pts) >= 5:
        per.append((db(st.median(pts) - noise), b))
if not per:
    raise SystemExit(f"no station-2 bursts of {a.min_s} s or more with audio in the window")
vals = sorted(v for v, _ in per)
q = lambda f: vals[min(len(vals) - 1, int(f * len(vals)))]
dmed = st.median(vals)
txm = st.median(b["mean_dbfs"] for _, b in per)
papr = st.median(b["p9999_dbfs"] - b["mean_dbfs"] for _, b in per)
print(f"band {band} Hz; noise {db(noise):.1f} dBFS ({len(quiet)} quiet blocks)")
print(f"tone   {db(tone_p):6.1f} dBFS   S:N {db(tone_p) - db(noise):5.1f} dB")
print(f"data   {dmed:6.1f} dBFS   S:N {dmed - db(noise):5.1f} dB   ({len(per)} bursts of {a.min_s:g} s or more, "
      f"10-90 % {q(0.1):.1f} to {q(0.9):.1f} dBFS)")
print(f"data - tone = {dmed - db(tone_p):+.1f} dB   (transmit side: mean {txm:.1f} dBFS, PAPR {papr:.1f} dB at 0.01 %)")
