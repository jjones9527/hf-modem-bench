"""IONOS SIM USB serial control (manual rev 2.03, section 6 and Fig. 10).

Each command is acknowledged with "OK" or "?" before the next one is sent. Firmware 2.05 and later also print
debug lines before the "OK" and an "ACK ... OK|ERROR" line after it (see Ionos._read_reply).
Serial commands mimic turning the knobs. There is no serial "save" command;
EEPROM is written only by pushing the right knob [manual Fig. 9], so
anything set over serial lasts until power-off. At power-on the unit returns
to WGN at S:N +40 with the saved gains.
Observed on firmware 2.03 (10 Nov 2026): the unit ignores lines ending in a
bare CR, although the manual says CR. A line ending in LF or CR+LF works, so
we send CR+LF. Replies end in CR+LF. The baud rate is irrelevant (USB CDC).
"""

from __future__ import annotations

import json
import threading
import time
from dataclasses import dataclass
from pathlib import Path


class IonosError(RuntimeError):
    pass


# Commands hfbench never sends unless explicitly allowed:
#  - BUSY switches the unit into its experimental busy-detector mode (manual
#    sections 6 and 8) and is "normally not used with the Simulator".
#  - CH1/CH2 IN/OUT change the audio gains you set by hand and saved to EEPROM;
#    a wrong value can clip a sound card input or blast a monitor earphone.
NEVER = ("BUSY",)
GAIN = ("CH1 IN", "CH2 IN", "CH1 OUT", "CH2 OUT")


def check_allowed(command: str, *, allow_gains: bool = False) -> None:
    name = command.split(":")[0].strip().upper()
    if name in NEVER:
        raise IonosError(f"refusing to send {command!r}: switches the IONOS into busy-detect mode")
    if name in GAIN and not allow_gains:
        raise IonosError(f"refusing to send {command!r}: gain changes need allow_gains / --allow-gains")


@dataclass
class Ack:
    command: str
    reply: str

    @property
    def ok(self) -> bool:
        return self.reply.upper() == "OK"


def split_commands(commands: str) -> list[str]:
    """'A:1; B:2' -> ['A:1', 'B:2'] (the run-sheet ionos_commands format)."""
    return [c.strip() for c in commands.split(";") if c.strip()]


class Ionos:
    """Thin client around a pyserial-like object (write/readline/reset_input_buffer)."""

    def __init__(self, ser, *, retries: int = 1, allow_gains: bool = False):
        self.ser = ser
        self.retries = retries
        self.allow_gains = allow_gains
        self.lock = threading.RLock()  # the runner's thread and the level monitor share one port

    @classmethod
    def open(cls, port: str, *, timeout: float = 2.0) -> "Ionos":
        import serial  # pyserial; only needed on the bench machine

        return cls(serial.Serial(port, 115200, timeout=timeout))

    def close(self) -> None:
        self.ser.close()

    def _read_reply(self) -> str:
        """One command's reply. Firmware 2.03 answers a single "OK" or "?". Firmware 2.05 and later may print
        debug lines first (mode changes, S:N calibration blocks) and follow the "OK" with an
        "ACK <command> GEN=<n> OK|ERROR" line that reports what the DSP is really running; an ACK ERROR counts
        as a rejection. Returns "OK", "?", "ERROR", the last line seen, or "" if nothing arrived."""
        lines: list[str] = []
        reply = ""
        for _ in range(80):  # debug text can precede the reply
            line = self.ser.readline().decode("ascii", errors="replace").strip()
            if not line:
                break
            lines.append(line)
            if line.upper() in ("OK", "?"):
                reply = line.upper()
                break
        if not reply:
            return lines[-1] if lines else ""
        # drain a trailing ACK line without waiting out the full read timeout on 2.03
        old_timeout = getattr(self.ser, "timeout", None)
        if old_timeout is not None:
            self.ser.timeout = 0.4
        try:
            for _ in range(6):
                line = self.ser.readline().decode("ascii", errors="replace").strip()
                if not line:
                    break
                if line.upper().startswith("ACK "):
                    # after an OK, an ACK ERROR means the DSP did not apply it; after a "?" the ACK just reports the
                    # last applied command (2.06 answers an unknown command that way), so the "?" stands
                    if reply == "OK" and line.upper().endswith("ERROR"):
                        reply = "ERROR"
                    break
        finally:
            if old_timeout is not None:
                self.ser.timeout = old_timeout
        return reply

    def send(self, command: str) -> Ack:
        with self.lock:
            return self._send(command)

    def _send(self, command: str) -> Ack:
        check_allowed(command, allow_gains=self.allow_gains)
        for attempt in range(self.retries + 1):
            self.ser.reset_input_buffer()
            self.ser.write(command.encode("ascii") + b"\r\n")
            reply = self._read_reply()
            if reply:
                return Ack(command, reply)
            time.sleep(0.2 * (attempt + 1))
        raise IonosError(f"no reply from IONOS to {command!r}")

    def apply(self, commands: str | list[str]) -> list[Ack]:
        """Send a command sequence; stop and raise at the first rejected one.
        Every command is checked before anything is sent."""
        cmds = split_commands(commands) if isinstance(commands, str) else commands
        for c in cmds:
            check_allowed(c, allow_gains=self.allow_gains)
        acks = []
        for c in cmds:
            a = self.send(c)
            acks.append(a)
            if not a.ok:
                raise IonosError(f"IONOS rejected {c!r} (reply {a.reply!r}); "
                                 f"accepted so far: {[x.command for x in acks[:-1]]}")
        return acks

    def probe(self) -> bool:
        """True if the unit answers. Sends an invalid command, which changes nothing."""
        return self.send("HFBENCH_PROBE").reply == "?"


def parse_status(line: str) -> dict:
    """'STATUS MODE=MPG S:N_DB=0 ... INPUT_MVPP=47 ...' -> {'MODE': 'MPG', ..., 'INPUT_MVPP': 47.0}."""
    out: dict = {}
    for tok in line.split()[1:]:
        k, _, v = tok.partition("=")
        try:
            out[k] = float(v)
        except ValueError:
            out[k] = v
    return out


def read_status(io: "Ionos") -> dict | None:
    """One STATUS query (firmware 2.05+): live mode, S:N, GEN and INPUT_MVPP / INPUT_MVPP_MAXHOLD (the front-panel
    Lvl in mV p-p). Returns None if the unit does not answer. Holds the port lock, so it never interleaves with
    a command the runner is sending."""
    with io.lock:
        io.ser.reset_input_buffer()
        io.ser.write(b"STATUS\r\n")
        for _ in range(10):
            line = io.ser.readline().decode("ascii", errors="replace").strip()
            if not line:
                return None
            if line.startswith("STATUS "):
                return parse_status(line)
    return None


class LevelMonitor:
    """Polls STATUS in a background thread and logs the IONOS input level (what you read as Lvl) to a JSONL file,
    with the current run id. Per-run peak = highest INPUT_MVPP sample; if INPUT_MVPP_MAXHOLD rose during the run
    the hold value counts too (it catches a peak between two polls). The runner shares its port.
    Limits (D5): warn at warn_mv, and the runner says so; the red threshold is 1200 mV p-p."""

    def __init__(self, io: "Ionos", path: str | Path, *, period_s: float = 1.0, warn_mv: float = 1100.0,
                 limit_mv: float = 1200.0, clock=time.time):
        self.io, self.path, self.period_s = io, Path(path), period_s
        self.warn_mv, self.limit_mv, self.clock = warn_mv, limit_mv, clock
        self.run_id: str | None = None
        self.peak = 0.0
        self.hold0: float | None = None
        self.last: dict | None = None
        self.errors = 0
        self._stop = threading.Event()
        self._t: threading.Thread | None = None

    def begin(self, run_id: str) -> None:
        self.hold0 = (self.last or {}).get("INPUT_MVPP_MAXHOLD")
        self.peak, self.run_id = 0.0, run_id

    def end(self) -> dict:
        """Close the run's accounting: {'peak_mvpp', 'over_warn', 'over_limit'}; also appended to the log."""
        hold = (self.last or {}).get("INPUT_MVPP_MAXHOLD")
        peak = self.peak
        if isinstance(hold, float) and self.hold0 is not None and hold > self.hold0:
            peak = max(peak, hold)
        info = {"peak_mvpp": round(peak, 1), "over_warn": peak >= self.warn_mv, "over_limit": peak >= self.limit_mv}
        self._write({"t": self.clock(), "run_id": self.run_id, "event": "run_end", **info})
        self.run_id = None
        return info

    def _write(self, rec: dict) -> None:
        with self.path.open("a") as f:
            f.write(json.dumps(rec) + "\n")

    def poll_once(self) -> dict | None:
        st = read_status(self.io)
        if st is None:
            self.errors += 1
            return None
        self.last = st
        v = st.get("INPUT_MVPP")
        if self.run_id and isinstance(v, float):
            self.peak = max(self.peak, v)
        self._write({"t": self.clock(), "run_id": self.run_id, "mode": st.get("MODE"), "snr": st.get("S:N_DB"),
                     "gen": st.get("GEN"), "mvpp": v, "maxhold": st.get("INPUT_MVPP_MAXHOLD")})
        return st

    def _loop(self) -> None:
        while not self._stop.wait(self.period_s):
            try:
                self.poll_once()
            except Exception:
                self.errors += 1

    def start(self) -> "LevelMonitor":
        self._t = threading.Thread(target=self._loop, daemon=True, name="ionos-levels")
        self._t.start()
        return self

    def stop(self) -> None:
        self._stop.set()
        if self._t:
            self._t.join(timeout=3)
