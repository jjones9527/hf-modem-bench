#!/usr/bin/env python3
"""Record what Windows plays to an output device (WASAPI loopback, PyAudioWPatch): a digital copy of a modem's
transmit audio, with no sound-card or channel in the way.

  loopback_rec.py list
  loopback_rec.py record --match "C-Media" --seconds 480 --out tx.wav     (mono 16-bit, channel 1 of the device)

Silence while nothing plays is recorded as zeros (the stream is padded), so time in the file is wall-clock time.
Run it in the desktop session (scripts/windows/hfbench_py_desktop.ps1).
"""
import argparse, sys, time, wave

import pyaudiowpatch as pa

ap = argparse.ArgumentParser()
sp = ap.add_subparsers(dest="cmd", required=True)
sp.add_parser("list")
r = sp.add_parser("record")
r.add_argument("--match", required=True, help="part of the output device name")
r.add_argument("--seconds", type=float, required=True)
r.add_argument("--out", required=True)
a = ap.parse_args()

p = pa.PyAudio()
devs = list(p.get_loopback_device_info_generator())
if a.cmd == "list":
    for d in devs:
        print(d["index"], d["name"], int(d["defaultSampleRate"]), d["maxInputChannels"])
    sys.exit()
m = [d for d in devs if a.match.lower() in d["name"].lower()]
if len(m) != 1:
    sys.exit(f"{len(m)} loopback devices match {a.match!r}: " + "; ".join(d["name"] for d in devs))
d = m[0]
fs, ch = int(d["defaultSampleRate"]), d["maxInputChannels"]
print(f"recording {d['name']} at {fs} Hz, {ch} ch, {a.seconds:.0f} s -> {a.out}", flush=True)
blk = 1024
n_total = int(a.seconds * fs)
got = 0
with wave.open(a.out, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(fs)
    s = p.open(format=pa.paInt16, channels=ch, rate=fs, input=True, input_device_index=d["index"],
               frames_per_buffer=blk)
    t0 = time.monotonic()
    while got < n_total:
        avail = s.get_read_available()
        if avail:
            buf = s.read(min(avail, blk), exception_on_overflow=False)
            k = len(buf) // (2 * ch)
            mono = b"".join(buf[i * 2 * ch:i * 2 * ch + 2] for i in range(k))
            w.writeframes(mono); got += k
        else:
            # loopback delivers nothing while the device is silent: pad with zeros to keep wall-clock time
            due = int((time.monotonic() - t0) * fs) - got
            if due > fs // 5:
                w.writeframes(b"\0\0" * due); got += due
            time.sleep(0.005)
    s.stop_stream(); s.close()
p.terminate()
print(f"done: {got / fs:.1f} s")
