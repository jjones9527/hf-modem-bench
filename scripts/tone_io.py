#!/usr/bin/env python3
"""Play or record the bench's reference tone on ONE station, and measure a recording the same way as
`hfbench audio check` (hfbench.audio.analyze: tone power re full-scale sine, S:N in 3 kHz), for a station whose
sound card is on another computer (no hfbench audio check there).

  tone_io.py wav OUT.wav [--seconds 8] [--dbfs -6] [--lead 0] [--hz 1500]   write the tone (stereo 16-bit 48 kHz)
  tone_io.py play --device NAME [--seconds 8] [--dbfs -6] [--lead 0] [--hz 1500]   play it (sounddevice)
  tone_io.py record --device NAME --seconds 20 --out OUT.wav             record mono 16-bit 48 kHz (sounddevice)
  tone_io.py playwav IN.wav --device NAME --dbfs PEAK [--seconds N]   play a WAV with its peak scaled to PEAK dBFS
  tone_io.py measure IN.wav [IN2.wav ...]                                 tone level, S:N, peak of the tone stretch

measure finds the stretch where the tone is on (0.25 s blocks within 10 dB of the loudest at 1,500 Hz, less 0.5 s
at each end) and runs analyze() on it (1,500 Hz tones only); it needs hfbench.audio (numpy only) on the path or next to this file.
"""
import argparse, math, sys, wave
from pathlib import Path

import numpy as np

FS = 48000


def tone(seconds: float, dbfs: float, lead: float = 0.0, hz: float = 1500.0) -> np.ndarray:
    n = int(seconds * FS)
    t = np.arange(n) / FS
    x = 10 ** (dbfs / 20) * np.sin(2 * math.pi * hz * t)
    ramp = int(0.02 * FS)
    x[:ramp] *= np.linspace(0, 1, ramp); x[-ramp:] *= np.linspace(1, 0, ramp)
    return np.concatenate([np.zeros(int(lead * FS)), x])


def write_wav(path, x: np.ndarray, channels: int):
    y = (np.clip(x, -1, 1) * 32767).astype("<i2")
    if channels == 2:
        y = np.repeat(y[:, None], 2, axis=1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(channels); w.setsampwidth(2); w.setframerate(FS); w.writeframes(y.tobytes())


def read_wav(path) -> np.ndarray:
    with wave.open(str(path)) as w:
        ch, fs = w.getnchannels(), w.getframerate()
        y = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768
    assert fs == FS, f"{path}: {fs} Hz"
    return y.reshape(-1, ch)[:, 0]


def measure(path):
    sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
    from hfbench.audio import analyze
    x = read_wav(path)
    blk = FS // 4
    k = np.arange(blk) / FS
    ref = np.exp(-2j * math.pi * 1500 * k)
    p = np.array([abs(np.dot(x[i:i + blk], ref)) ** 2 for i in range(0, len(x) - blk + 1, blk)])
    if not len(p) or p.max() <= 0:
        return print(f"{path}: empty")
    on = np.where(p > p.max() / 10)[0]
    a, b = (on[0] + 2) * blk, (on[-1] - 1) * blk
    if b - a < FS:
        return print(f"{path}: no tone stretch of 1 s or more")
    s = analyze(x[a:b], FS)
    print(f"{path}: tone {s.tone_dbfs:6.1f} dBFS  S:N(3k) {s.snr_db:5.1f} dB  H2 {s.h2_dbc:6.1f} dBc  "
          f"peak {s.peak_dbfs:6.1f} dBFS{'  CLIPPED' if s.clipped else ''}  ({(b - a) / FS:.1f} s of tone)")


ap = argparse.ArgumentParser()
sp = ap.add_subparsers(dest="cmd", required=True)
for name in ("wav", "play"):
    s = sp.add_parser(name)
    if name == "wav":
        s.add_argument("out")
    else:
        s.add_argument("--device", required=True)
    s.add_argument("--seconds", type=float, default=8); s.add_argument("--dbfs", type=float, default=-6.0)
    s.add_argument("--lead", type=float, default=0.0)
    s.add_argument("--hz", type=float, default=1500.0, help="tone frequency (e.g. 1247 or 2079 for an FM Bessel null "
                   "at +/-3 or +/-5 kHz deviation: first carrier null at modulation index 2.405)")
s = sp.add_parser("record"); s.add_argument("--device", required=True); s.add_argument("--seconds", type=float, required=True); s.add_argument("--out", required=True)
s = sp.add_parser("measure"); s.add_argument("files", nargs="+")
s = sp.add_parser("playwav"); s.add_argument("wav"); s.add_argument("--device", required=True)
s.add_argument("--dbfs", type=float, required=True, help="peak level of the played signal, dBFS")
s.add_argument("--seconds", type=float, default=0, help="play only the first N seconds (0: all)")
a = ap.parse_args()

if a.cmd == "wav":
    write_wav(a.out, tone(a.seconds, a.dbfs, a.lead, a.hz), 2)
elif a.cmd in ("play", "record", "playwav"):
    # the same device choice and WASAPI settings as `hfbench audio check`
    import sounddevice as sd
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
    from hfbench.audio import pick_device, _extra
    kind = "in" if a.cmd == "record" else "out"
    devs, apis = sd.query_devices(), sd.query_hostapis()
    try:
        dev = pick_device(devs, apis, a.device, kind)
    except LookupError:   # part of a name (no spaces to quote through ssh/cmd), WASAPI first
        ch = "max_output_channels" if kind == "out" else "max_input_channels"
        c = [i for i, d in enumerate(devs) if a.device.lower() in d["name"].lower() and d[ch] > 0]
        if not c:
            sys.exit(f"no {kind}put device matching {a.device!r}")
        c.sort(key=lambda i: 0 if "WASAPI" in apis[devs[i]["hostapi"]]["name"] else 1)
        dev = c[0]
    print(f"device: {devs[dev]['name']} ({apis[devs[dev]['hostapi']]['name']})")
    if a.cmd == "playwav":
        with wave.open(a.wav) as w:
            assert w.getframerate() == FS and w.getsampwidth() == 2, "48 kHz 16-bit WAV only"
            y = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float).reshape(-1, w.getnchannels())[:, 0]
        if a.seconds:
            y = y[:int(a.seconds * FS)]
        y = y / np.max(np.abs(y)) * 10 ** (a.dbfs / 20)
        print(f"playing {a.wav}: {len(y) / FS:.1f} s, peak {a.dbfs:.1f} dBFS, rms {20*np.log10(np.sqrt(np.mean(y**2))):.1f} dBFS")
        sd.play(np.repeat(y[:, None], 2, axis=1).astype("float32"), FS, device=dev, blocking=True,
                extra_settings=_extra(sd, dev))
    elif a.cmd == "play":
        x = tone(a.seconds, a.dbfs, a.lead, a.hz)
        sd.play(np.repeat(x[:, None], 2, axis=1).astype("float32"), FS, device=dev, blocking=True,
                extra_settings=_extra(sd, dev))
    else:
        y = sd.rec(int(a.seconds * FS), samplerate=FS, channels=1, dtype="float32", device=dev,
                   extra_settings=_extra(sd, dev)); sd.wait()
        write_wav(a.out, y[:, 0], 1)
else:
    for f in a.files:
        measure(f)
