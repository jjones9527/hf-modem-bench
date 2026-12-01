#!/usr/bin/env python3
"""Read or set a macOS sound device's volume (CoreAudio, the same setting as Audio MIDI Setup), by device name.

  mac_audio_level.py "USB Audio Device"                          show output and input volume, dB and scalar
  mac_audio_level.py "USB Audio Device" --out-db -9 --in-db 0      set (per channel and master, where present)

Uses only ctypes and the system CoreAudio framework. No microphone permission is needed (no audio is read).
"""
import argparse, ctypes as C, ctypes.util, struct, sys

CA = C.cdll.LoadLibrary(ctypes.util.find_library("CoreAudio"))
CF = C.cdll.LoadLibrary(ctypes.util.find_library("CoreFoundation"))


def fourcc(s):
    return struct.unpack(">I", s.encode())[0]


class Addr(C.Structure):
    _fields_ = [("sel", C.c_uint32), ("scope", C.c_uint32), ("elem", C.c_uint32)]


SYS, GLOB, OUT, IN = 1, fourcc("glob"), fourcc("outp"), fourcc("inpt")
DEVICES, NAME = fourcc("dev#"), fourcc("lnam")
VOL_SCALAR, VOL_DB = fourcc("volm"), fourcc("vold")
CF.CFStringGetCString.argtypes = [C.c_void_p, C.c_char_p, C.c_long, C.c_uint32]


def get(obj, sel, scope, elem, size, ctype):
    a = Addr(sel, scope, elem)
    n = C.c_uint32(size)
    buf = (ctype * (size // C.sizeof(ctype)))()
    if CA.AudioObjectGetPropertyData(obj, C.byref(a), 0, None, C.byref(n), buf):
        return None
    return buf[:n.value // C.sizeof(ctype)]


def has(obj, sel, scope, elem):
    a = Addr(sel, scope, elem)
    return bool(CA.AudioObjectHasProperty(obj, C.byref(a)))


def name(dev):
    ref = C.c_void_p()
    a = Addr(NAME, GLOB, 0)
    n = C.c_uint32(C.sizeof(ref))
    if CA.AudioObjectGetPropertyData(dev, C.byref(a), 0, None, C.byref(n), C.byref(ref)):
        return ""
    s = C.create_string_buffer(256)
    CF.CFStringGetCString(ref, s, 256, 0x08000100)
    return s.value.decode()


def setf(obj, sel, scope, elem, v):
    a = Addr(sel, scope, elem)
    x = C.c_float(v)
    return CA.AudioObjectSetPropertyData(obj, C.byref(a), 0, None, C.sizeof(x), C.byref(x))


ap = argparse.ArgumentParser()
ap.add_argument("device")
ap.add_argument("--out-db", type=float)
ap.add_argument("--in-db", type=float)
a = ap.parse_args()
devs = get(SYS, DEVICES, GLOB, 0, 4 * 64, C.c_uint32) or []
m = [d for d in devs if name(d) == a.device]
if not m:
    sys.exit(f"no device named {a.device!r}: " + ", ".join(name(d) for d in devs))
dev = m[0]
for scope, lab, want in ((OUT, "output", a.out_db), (IN, "input", a.in_db)):
    for el in (0, 1, 2):
        if not has(dev, VOL_DB, scope, el):
            continue
        if want is not None:
            setf(dev, VOL_DB, scope, el, want)
        db = get(dev, VOL_DB, scope, el, 4, C.c_float)
        sc = get(dev, VOL_SCALAR, scope, el, 4, C.c_float)
        print(f"{lab} element {el}: {db[0]:.2f} dB (scalar {sc[0]:.3f})")
