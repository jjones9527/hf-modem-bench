"""Semi-automatic run executor for the Windows bench.

For each pending run in the run sheet it:
  1. sets the IONOS over USB serial and records every acknowledgement,
  2. waits for the operator to start the Winlink session,
  3. detects the session in station 1's Winlink log and stamps start and end
     from the log's own UTC timestamps,
  4. applies the abort rule and records the outcome.

The operator only clicks Start in Winlink Express. Keys while waiting:
  i = invalid (bench fault)   d = did not complete   q = quit (between runs only)

Everything that touches hardware or the clock is injected, so the logic is
testable on any machine.
"""

from __future__ import annotations

import glob
import os
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Callable, ClassVar

from . import logparse as lp
from . import manifest as mf
from . import matrix as mx

RUNSHEET = "runsheet.csv"
EVENTS = "events.jsonl"

CONNECT_SLACK = timedelta(seconds=5)  # log vs. arm-time skew allowed
CALL_CHECK = timedelta(seconds=30)   # how often a pending call's state is read (failed call ~36 s)


def latest_winlink_logs(install_dir: str | Path, n: int = 2) -> list[Path]:
    """Newest daily session logs under '<install>/<CALL>/Logs/'. Two files
    cover a session that crosses midnight UTC."""
    pattern = os.path.join(str(install_dir), "*", "Logs", "RMS Express [0-9]*.log")
    files = sorted(glob.glob(pattern), key=lambda p: Path(p).name)
    return [Path(p) for p in files[-n:]]


def winlink_session_source(install_dir: str | Path) -> Callable[[], list[lp.Session]]:
    def read() -> list[lp.Session]:
        lines: list[str] = []
        for p in latest_winlink_logs(install_dir):
            lines += lp.read_text(p)
        return lp.parse_winlink_log(lines)
    return read


@dataclass
class RunResult:
    run_id: str
    outcome: str
    session: lp.Session | None = None
    note: str = ""


@dataclass
class BenchRunner:
    campaign_dir: Path
    sessions: Callable[[], list[lp.Session]]        # station 1 Winlink log
    ionos: object | None = None                       # hfbench.ionos.Ionos or None (manual)
    automation: object | None = None                  # WinlinkAutomation or None (operator queues + starts)
    clock: Callable[[], datetime] = lambda: datetime.now(timezone.utc)
    sleep: Callable[[float], None] = lambda s: __import__("time").sleep(s)
    key: Callable[[], str | None] = lambda: None
    say: Callable[[str], None] = print
    poll_s: float = 2.0
    levels: object | None = None                      # hfbench.ionos.LevelMonitor or None
    recover: bool = False                             # after a dnc: automation.recover(), then go on
    PREPARE_ATTEMPTS: ClassVar[int] = 3              # UI errors while queueing a run are retried
    PREPARE_RETRY_S: ClassVar[float] = 30.0
    _used: set = field(default_factory=set)

    @property
    def events_path(self) -> Path:
        return self.campaign_dir / EVENTS

    def rows(self) -> list[dict]:
        return mx.read_runsheet(self.campaign_dir / RUNSHEET)

    def next_row(self) -> dict | None:
        events = mf.read_events(self.events_path)
        rows = self.rows()
        for r in rows:  # resume a run left running by a crash first
            if mf.run_state(events, r["run_id"]) == "running":
                return r
        for r in rows:  # then the first run with no result, or whose last result was invalid
            st = mf.run_state(events, r["run_id"])
            if st == "pending" or (st == "done" and mf.last_outcome(events, r["run_id"]) == "invalid"):
                return r
        return None

    # -- one run ---------------------------------------------------------------

    def run_one(self, row: dict) -> RunResult | None:
        rid = row["run_id"]
        ids = {r["run_id"] for r in self.rows()}
        abort = timedelta(minutes=float(row["abort_minutes"]))
        box_min = float(row.get("time_box_minutes") or 0)
        box = timedelta(minutes=box_min) if box_min > 0 else None
        expected = int(row.get("payload_messages") or 1)
        events = mf.read_events(self.events_path)
        resumed = mf.run_state(events, rid) == "running"

        self.say(f"\n=== {rid}: {row['modem']} | {row['profile']} | S:N {row['snr_db']} dB | "
                 f"{row['impairment']} | rep {row['replicate']}")
        ack_text = ""
        if self.ionos is not None and not resumed:
            acks = self.ionos.apply(row["ionos_commands"])
            ack_text = "; ".join(f"{a.command}={a.reply}" for a in acks)
            self.say(f"IONOS set: {len(acks)} commands acknowledged")
        elif self.ionos is None:
            self.say(f"Set IONOS by hand: {row['ionos_commands']}")

        mids: list[str] = []
        if self.automation is not None and not resumed:
            # prepare() is resumable (this run's messages already queued are kept), so a UI
            # Automation error (e.g. COMError 0x80131505, a UIA timeout on a busy Winlink window,
            # seen 30 Nov-1 Dec 2026) is retried; an AutomationError (a real bench problem) is not.
            for attempt in range(1, self.PREPARE_ATTEMPTS + 1):
                try:
                    mids = self.automation.prepare(row)["mids"]
                    break
                except AutomationError as e:
                    self.say(f"*** Automation could not prepare {rid}: {e}\n*** Stopping; fix and rerun.")
                    return None
                except Exception as e:
                    if attempt == self.PREPARE_ATTEMPTS:
                        self.say(f"*** Automation could not prepare {rid}: {e}\n*** Stopping; fix and rerun.")
                        return None
                    self.say(f"  (prepare attempt {attempt} failed: {e}; retrying in {self.PREPARE_RETRY_S} s)")
                    self.sleep(self.PREPARE_RETRY_S)
            if len(mids) != expected:
                self.say(f"Note: run sheet expects {expected} messages, queued {len(mids)}; using {len(mids)}.")
            expected = len(mids)

        armed = self.clock()
        started_at: datetime | None = None
        if resumed:
            start_ev = [e for e in events if e["run_id"] == rid and e["event"] == "start"][-1]
            started_at = datetime.fromisoformat(start_ev["t_utc"])
            armed = started_at
            self.say("Resuming a run that was in progress.")
        elif self.automation is not None:
            try:
                self.automation.start()
            except Exception as e:
                self.say(f"*** Could not start the session: {e}\n*** Start it by hand, or press i/d.")
            self.say(f"Session started automatically (expecting {expected} messages). Keys: i=invalid, d=did not complete.")
        else:
            self.say(f"Ready. Start the Winlink session now (expecting {expected} message(s)). "
                     f"Keys: i=invalid, d=did not complete.")

        session: lp.Session | None = None
        last_alert: datetime | None = None
        warned = False
        boxed_at: datetime | None = None
        # Failed connects (test-protocol §4: abort after abort_retries failed connects).
        max_calls = int(row.get("abort_retries") or 3)
        calls, last_call, idle_seen = 1, armed, 0
        can_watch_calls = (self.automation is not None and not resumed
                           and callable(getattr(self.automation, "call_idle", None)))
        while True:
            k = (self.key() or "").lower()
            now = self.clock()

            if session is None:
                for s in self.sessions():
                    sid = (s.transport, s.connected_utc)
                    if sid not in self._used and s.connected_utc >= armed - CONNECT_SLACK:
                        session = s
                        self._used.add(sid)
                        break
                if session is not None and started_at is None:
                    started_at = session.connected_utc
                    mf.start_run(self.events_path, rid, valid_ids=ids, retry=True, t=started_at,
                                 extra={"ionos_ack": ack_text, "mids": " ".join(mids),
                                        "log_connected_utc": session.connected_utc.isoformat()})
                    self.say(f"Session detected: {session.transport} with {session.peer} "
                             f"at {started_at:%H:%M:%S}Z")
            else:
                # refresh the same session (it grows as the log is written)
                for s in self.sessions():
                    if (s.transport, s.connected_utc) == (session.transport, session.connected_utc):
                        session = s

            lv = self.levels
            if lv is not None and lv.peak >= lv.warn_mv and not warned:
                warned = True
                self.say(f"\a*** IONOS input level {lv.peak:.0f} mV p-p (limit 1,200) ***")

            if k in ("i", "d"):
                outcome = "invalid" if k == "i" else "dnc"
                if started_at is None:
                    mf.start_run(self.events_path, rid, valid_ids=ids, retry=True, t=armed,
                                 extra={"ionos_ack": ack_text})
                mf.end_run(self.events_path, rid, outcome, notes="operator", t=now)
                self.say(f"{rid} -> {outcome} (operator)")
                return RunResult(rid, outcome, session, "operator")

            # Time box: end the session and keep what was delivered (not a failure).
            if (box is not None and boxed_at is None and session is not None and started_at is not None
                    and not session.closed and now - started_at > box):
                boxed_at = now
                self.say(f"Time box of {box_min:g} min reached: ending the session.")
                if self.automation is not None:
                    try:
                        self.automation.abort()
                    except Exception as e:
                        self.say(f"(automatic abort failed: {e})")

            if session is None and can_watch_calls and now - last_call >= CALL_CHECK:
                try:
                    idle = self.automation.call_idle()
                except Exception as e:
                    idle = False
                    self.say(f"(call state not readable: {e})")
                # two idle readings in a row, so a window caught between states isn't a failure
                idle_seen = idle_seen + 1 if idle else 0
                if idle_seen >= 2:
                    idle_seen = 0
                    if calls >= max_calls:
                        mf.start_run(self.events_path, rid, valid_ids=ids, retry=True, t=armed,
                                     extra={"ionos_ack": ack_text})
                        why = f"no connection after {calls} calls"
                        mf.end_run(self.events_path, rid, "dnc", notes=why, t=now)
                        self.say(f"{rid} -> dnc ({why})")
                        return RunResult(rid, "dnc", None, why)
                    calls += 1
                    self.say(f"Call failed; calling again ({calls}/{max_calls}).")
                    try:
                        self.automation.start()
                    except Exception as e:
                        self.say(f"(could not press Start: {e})")
                last_call = now

            ref = started_at or armed
            if now - ref > abort and (last_alert is None or now - last_alert >= timedelta(minutes=1)):
                last_alert = now
                self.say(f"\a*** ABORT RULE: {abort} exceeded. Disconnect in Winlink, "
                         f"or press d. ***")
                if self.automation is not None:
                    try:
                        self.automation.abort()
                    except Exception as e:
                        self.say(f"(automatic abort failed: {e})")
                if session is None:  # never connected: no session to wait for
                    mf.start_run(self.events_path, rid, valid_ids=ids, retry=True, t=armed,
                                 extra={"ionos_ack": ack_text})
                    mf.end_run(self.events_path, rid, "dnc", notes="no connection within abort time", t=now)
                    self.say(f"{rid} -> dnc (no connection)")
                    return RunResult(rid, "dnc", None, "no connection")

            if session is not None and session.closed:
                end = session.disconnected_utc or session.end_of_session_utc or now
                mine = [t for t in session.transfers if not mids or t.mid in mids]
                done = [t for t in mine if t.completed]
                incomplete = [t for t in mine if not t.completed]
                over_time = end - started_at > abort
                ok = len(done) >= expected and not incomplete and not over_time
                boxed = (not ok and box is not None and boxed_at is not None and end >= boxed_at - CONNECT_SLACK
                         and not over_time)
                outcome = "completed" if ok else "timeboxed" if boxed else "dnc"
                why = ("" if ok else
                       f"{len(done)}/{expected} messages in the {box_min:g}-min time box" if boxed else
                       "over abort time" if over_time else
                       f"{len(done)}/{expected} messages")
                mf.end_run(self.events_path, rid, outcome, notes=why, t=end)
                rates = ", ".join(f"{t.direction} {t.goodput_bps:.0f} bit/s" for t in done if t.goodput_bps)
                self.say(f"{rid} -> {outcome}{' (' + why + ')' if why else ''}. {rates}")
                return RunResult(rid, outcome, session, why)

            self.sleep(self.poll_s)

    # -- campaign loop ---------------------------------------------------------

    def run(self, *, max_runs: int | None = None, wait_between: Callable[[], bool] | None = None) -> list[RunResult]:
        """Work through pending runs. wait_between() is called before each run
        after the first; returning False stops (e.g. operator pressed q)."""
        results = []
        while max_runs is None or len(results) < max_runs:
            row = self.next_row()
            if row is None:
                self.say("All runs have a result.")
                break
            if results and wait_between is not None and not wait_between():
                break
            if self.levels is not None:
                self.levels.begin(row["run_id"])
            r = self.run_one(row)
            if self.levels is not None:
                info = self.levels.end()
                self.say(f"IONOS input level, peak {info['peak_mvpp']:.0f} mV p-p"
                         + (" *** OVER THE 1,200 mV LIMIT ***" if info["over_limit"] else
                            " (over 1,100 mV: check headroom)" if info["over_warn"] else ""))
            if r is None:
                break
            results.append(r)
            if r.outcome in ("dnc", "timeboxed") and self.recover and self.automation is not None:
                if not self._recover(r.run_id):
                    break
        return results

    def _recover(self, run_id: str) -> bool:
        """Two attempts; if both fail, stop the campaign for the operator."""
        for attempt in (1, 2):
            try:
                info = self.automation.recover(run_id)
                mf.recover_event(self.events_path, run_id, True, notes=info.get("note", ""), t=self.clock())
                return True
            except Exception as e:
                mf.recover_event(self.events_path, run_id, False, notes=f"attempt {attempt}: {e}", t=self.clock())
                self.say(f"*** Recovery attempt {attempt} after {run_id} failed: {e}")
        self.say("*** Stopping: reset the bench by hand (clear Outboxes, restart Winlink, open Ardop P2P) and rerun.")
        return False


# --- Winlink Express automation (Windows desktop session) ------------------------

class AutomationError(RuntimeError):
    pass


def install_callsign(install_dir: str | Path) -> str:
    """The callsign folder of a Winlink Express install (the one holding Messages)."""
    import re
    callsign = re.compile(r"^[A-Z0-9]{1,3}[0-9][A-Z0-9]{0,4}(-\d{1,2})?$", re.I)
    # 'Global Folders' also has a Messages subfolder; a station folder has Data + Messages
    calls = [p.name for p in Path(install_dir).iterdir()
             if p.is_dir() and callsign.match(p.name) and (p / "Messages").is_dir() and (p / "Data").is_dir()]
    if len(calls) == 1:
        return calls[0]
    # several callsigns in one install (e.g. VE3XZQ and VA3ZTF-1, 18 Nov 2026): the active
    # one is 'Callsign=' in RMS Express.ini, as Winlink Express saved it
    ini = Path(install_dir) / "RMS Express.ini"
    if len(calls) > 1 and ini.exists():
        for line in ini.read_text(encoding="utf-8-sig", errors="replace").splitlines():
            if line.startswith("Callsign="):
                active = line.split("=", 1)[1].strip()
                match = [c for c in calls if c.upper() == active.upper()]
                if match:
                    return match[0]
                break
    raise AutomationError(f"expected one callsign folder in {install_dir} (or an active one in "
                          f"RMS Express.ini), found {calls}")


def set_session_type(install_dir: str | Path, session_type: str) -> str | None:
    """Set Winlink Express's selected session type ('Mode=' in <install>/RMS Express.ini,
    one line per file; Winlink must be closed). Returns the previous value, or None if
    the file or line is missing. Verified 17 Nov 2026 (1.8.6.0): the main window's
    drop-down could not be driven reliably on one install, the ini can."""
    ini = Path(install_dir) / "RMS Express.ini"
    if not ini.exists():
        return None
    raw = ini.read_bytes()
    text = raw.decode("utf-8-sig", errors="replace")
    nl = "\r\n" if "\r\n" in text else "\n"
    lines = text.split(nl)
    idx = [i for i, l in enumerate(lines) if l.startswith("Mode=")]
    if len(idx) > 1:
        # one Mode= per callsign section when the install has several callsigns (18 Nov
        # 2026): use the active callsign's section ('Callsign=' at the top)
        active = next((l.split("=", 1)[1].strip() for l in lines if l.startswith("Callsign=")), None)
        sec, idx = None, []
        for i, l in enumerate(lines):
            if l.startswith("["):
                sec = l.strip()[1:-1]
            elif l.startswith("Mode=") and active and sec and sec.upper() == active.upper():
                idx.append(i)
    if len(idx) != 1:
        return None
    was = lines[idx[0]][5:]
    if was != session_type:
        lines[idx[0]] = "Mode=" + session_type
        ini.write_bytes(((b"\xef\xbb\xbf" if raw.startswith(b"\xef\xbb\xbf") else b"") + nl.join(lines).encode("utf-8")))
    return was


def set_remote_callsign(install_dir: str | Path, session_type: str, remote: str) -> str | None:
    """Set the callsign a P2P session window offers to call ('<type> Remote Callsign=' in
    the active callsign's section of <install>/RMS Express.ini; Winlink must be closed).
    Winlink keeps one per P2P session type and callsign ('Ardop P2P', 'Vara P2P' for every
    VARA-type session); a callsign that never ran that type has none and its session window
    opens with an empty box (19 Nov 2026: station 2 as VA3ZTF had only a VARA one, so its
    first ARDOP session couldn't call). Adds the line if missing. Returns the previous
    value ('' if none), or None for a non-P2P type or a missing file/section."""
    if "P2P" not in session_type:
        return None
    # VARA HF-type sessions share 'Vara P2P'; VARA FM has its own key (27 Nov 2026, 1.8.6.0:
    # 'Vara FM P2P Remote Callsign', else its session window opens with an empty call box)
    key = ("Vara P2P" if session_type.startswith("Vara") and not session_type.startswith("Vara FM")
           else session_type) + " Remote Callsign="
    ini = Path(install_dir) / "RMS Express.ini"
    if not ini.exists():
        return None
    raw = ini.read_bytes()
    text = raw.decode("utf-8-sig", errors="replace")
    nl = "\r\n" if "\r\n" in text else "\n"
    lines = text.split(nl)
    active = next((l.split("=", 1)[1].strip() for l in lines if l.startswith("Callsign=")), None)
    if not active:
        return None
    start = next((i for i, l in enumerate(lines) if l.strip().upper() == f"[{active.upper()}]"), None)
    if start is None:
        return None
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("[")), len(lines))
    at = next((i for i in range(start + 1, end) if lines[i].startswith(key)), None)
    was = lines[at][len(key):] if at is not None else ""
    if was == remote:
        return was
    if at is not None:
        lines[at] = key + remote
    else:
        ins = end
        while ins > start + 1 and lines[ins - 1] == "":
            ins -= 1          # keep a blank line before the next section
        lines.insert(ins, key + remote)
    ini.write_bytes(((b"\xef\xbb\xbf" if raw.startswith(b"\xef\xbb\xbf") else b"") + nl.join(lines).encode("utf-8")))
    return was


@dataclass(frozen=True)
class ModemProfile:
    """How Winlink Express runs a modem: the P2P session type selected in its main
    window, and each station's TNC program (for the recovery's process checks).
    ARDOP was verified on the bench (12 Nov 2026). The others are best guesses from
    the installs and must be confirmed at each modem's bring-up (test-plan Stage 2/3);
    override them with --session-type / --tnc1 / --tnc2."""
    session_type: str
    tnc1: str        # station 1 TNC executable ({install} = station 1's Winlink folder);
    tnc2: str        # "" = the modem runs on its own and recovery never stops it
    verified: bool = False
    # optional: a PowerShell script in the bench user's profile folder that recovery runs
    # once per station (-Station N) while both Winlinks are closed, to restart a modem that
    # runs on its own (ULTRA: a TNC can stay stuck after a failed handshake, 19 Nov 2026)
    restart: str = ""


MODEM_PROFILES = {
    "ARDOP": ModemProfile("Ardop P2P", r"{install}\ARDOP_Win.exe", r"{install}\ARDOP_Win.exe", verified=True),
    # VARA HF 4.9.1: started by hfbench_start_vara.ps1 (Winlink's auto launch off), so
    # recovery leaves it running: no TNC path. Ports 8300/8310 (bring-up 18 Nov 2026).
    "VARA HF": ModemProfile("Vara HF P2P", "", "", verified=True),
    # Data2G 0.5.1: data2g-host runs on its own (hfbench_start_data2g.ps1, one
    # --config file per station), not launched by Winlink, so recovery leaves it
    # running: no TNC path. Ports 8300/8310 (bring-up 17 Nov 2026).
    "Data2G": ModemProfile("Vara HF P2P", "", "", verified=True),
    # Mercury 1.9.23: the GUI (mercury-ui.exe) is started by hand, not by Winlink
    # (auto launch off), so recovery must leave it running: no TNC path. Verified
    # 15 Nov 2026: session window readable, ports 8300/8310.
    "Mercury": ModemProfile("Vara HF P2P", "", "", verified=True),
    # ProjectUltra 0.6.2 (ULTRA): ultra_tnc speaks VARA's TCP interface; it runs on its own
    # (hfbench_start_ultra.ps1, one config per station), so no TNC path. Ports 8300/8310
    # (bring-up 19 Nov 2026).
    "ULTRA": ModemProfile("Vara HF P2P", "", "", verified=True, restart="hfbench_start_ultra.ps1"),
    # Aether HF 0.2.0-beta.159: aetherd headless with its VARA-compatible host interface
    # (hfbench_start_aether.ps1, one install and config per station), not launched by
    # Winlink; recovery restarts both daemons. Ports 8300/8310 (bring-up 19 Nov 2026).
    "Aether HF": ModemProfile("Vara HF P2P", "", "", verified=False, restart="hfbench_start_aether.ps1"),
    # VARA FM 4.4.1: C:\VARA FM and C:\VARA FM 2, started by hfbench_start_varafm.ps1 (Winlink's
    # auto launch off), so recovery leaves it running: no TNC path. Ports 8300/8310 (27 Nov 2026).
    "VARA FM": ModemProfile("Vara FM P2P", "", "", verified=False),
}

# Profiles for modems not named in this repository (unreleased builds tested privately):
# a JSON object {"name": {"session_type": ..., "tnc1": "", "tnc2": "", "restart": ""}} in this
# file in the working directory. Git-ignored.
LOCAL_PROFILES = "modem-profiles.local.json"


def modem_profile(name: str) -> ModemProfile:
    import json

    profiles = dict(MODEM_PROFILES)
    local = Path(LOCAL_PROFILES)
    if local.exists():
        for k, v in json.loads(local.read_text(encoding="utf-8")).items():
            profiles[k] = ModemProfile(**v)
    for k, v in profiles.items():
        if k.lower() == (name or "").strip().lower():
            return v
    raise AutomationError(f"no modem profile for {name!r}; known: {', '.join(profiles)}")


class WinlinkAutomation:
    """Queues each run's messages by import and starts/aborts the P2P session.

    Templates are built once per campaign (`hfbench messages build`) and only
    the Message-IDs, dates and run ID change per run."""

    def __init__(self, campaign_dir: str | Path, installs: tuple[str, str] = (r"C:\RMS Express", r"C:\RMS Express 2"),
                 caller: int = 2, say: Callable[[str], None] = print, ui_factory=None,
                 procs=None, sleep: Callable[[float], None] = lambda s: __import__("time").sleep(s),
                 profile: "ModemProfile | None" = None):
        from . import messages as mg

        self.mg = mg
        self.dir = Path(campaign_dir)
        self.installs = installs
        self.calls = {1: install_callsign(installs[0]), 2: install_callsign(installs[1])}
        self.caller = caller
        self.say = say
        self.templates = {}
        for st in (1, 2):
            p = self.dir / "messages" / f"station{st}.template.xml"
            if not p.exists():
                raise AutomationError(f"{p} missing: run `hfbench messages build` first")
            self.templates[st] = p.read_text(encoding="utf-8")
        if ui_factory is None:
            from .winlink_ui import WinlinkUI
            ui_factory = lambda call, install=None: WinlinkUI(call, log=say, install=install)
        try:
            self.ui = {st: ui_factory(self.calls[st], installs[st - 1]) for st in (1, 2)}
        except TypeError:          # a test's factory that takes the callsign only
            self.ui = {st: ui_factory(self.calls[st]) for st in (1, 2)}
        self.profile = profile or MODEM_PROFILES["ARDOP"]
        if procs is None:
            from .winlink_ui import WinlinkProcesses
            tnc = {installs[0]: self.profile.tnc1.format(install=installs[0]),
                   installs[1]: self.profile.tnc2.format(install=installs[1])}
            procs = WinlinkProcesses(tnc_exes=tnc)
        self.procs = procs
        self.sleep = sleep

    def _quarantine_partials(self, run_id: str) -> int:
        n = 0
        for inst, st in zip(self.installs, (1, 2)):
            for f in Path(inst, self.calls[st], "Partials").glob("*"):
                if f.is_file():
                    q = self.dir / "quarantine" / run_id / f"station{st}"
                    q.mkdir(parents=True, exist_ok=True)
                    f.replace(q / f.name)
                    n += 1
        return n

    def prepare(self, row: dict) -> dict:
        """Queue this run's messages at both stations. Resumable: messages already
        in an Outbox from *this* run's import file are kept; anything else in an
        Outbox stops the run, so the workload is always exact."""
        import xml.etree.ElementTree as ET

        run_id = row["run_id"]
        paths = {st: self.dir / "messages" / "runs" / f"{run_id}-station{st}.xml" for st in (1, 2)}
        planned = {}
        for st in (1, 2):
            if paths[st].exists():
                planned[st] = [m.find("id").text for m in
                               ET.parse(paths[st]).getroot().findall("message_list/message")]
        todo = []
        for st in (1, 2):
            have = self.ui[st].folder_mids("Outbox")
            if have and sorted(have) == sorted(planned.get(st, [])):
                self.say(f"station {st}: this run's {len(have)} messages already queued")
            elif have:
                raise AutomationError(f"station {st} ({self.calls[st]}) Outbox has {len(have)} message(s) "
                                      f"not from this run's import; clear it so the workload is exact")
            else:
                todo.append(st)
        if todo:
            moved = self._quarantine_partials(run_id)
            if moved:
                self.say(f"Moved {moved} stale partial file(s) to quarantine/{run_id}")
        for st in todo:
            if self.mg._ph_mid(1) not in self.templates[st]:
                planned[st] = []          # one-way workload: this station sends nothing
                continue
            if st not in planned:
                xml, planned[st] = self.mg.instantiate(self.templates[st], run_id)
                paths[st].parent.mkdir(parents=True, exist_ok=True)
                paths[st].write_bytes(xml)
            self.ui[st].import_xml(str(paths[st].resolve()))
            got = self.ui[st].folder_mids("Outbox")
            if not got and planned[st]:
                # Winlink skips Message-IDs it already holds (e.g. a re-run after an
                # earlier attempt was deleted): give this attempt fresh IDs.
                xml, planned[st] = self.mg.instantiate(self.templates[st], run_id)
                paths[st].write_bytes(xml)
                self.say(f"station {st}: re-import with fresh Message-IDs (the earlier IDs were already known)")
                self.ui[st].import_xml(str(paths[st].resolve()))
                got = self.ui[st].folder_mids("Outbox")
            if sorted(got) != sorted(planned[st]):
                raise AutomationError(f"station {st} Outbox after import has {len(got)} messages, "
                                      f"expected this run's {len(planned[st])}")
        all_mids = planned[1] + planned[2]
        self.say(f"Queued {len(all_mids)} messages ({len(planned[1])} + {len(planned[2])})")
        return {"mids": all_mids}

    def start(self) -> None:
        self.ui[self.caller].start(expect_target=self.calls[3 - self.caller])

    def abort(self) -> None:
        self.ui[self.caller].abort()

    def call_idle(self) -> bool:
        """True when the caller's session window is back to listening (Start enabled,
        Abort disabled, not connected): the last call failed ("Failure connecting")."""
        st = self.ui[self.caller].status()
        return not st.connected and st.can_start and not st.can_abort

    def recover(self, run_id: str) -> dict:
        """The operator's reset after a failed run, automated:
        1. abort the session if it is still connected;
        2. delete everything in both Outboxes (to Deleted Items, as by hand);
        3. close both session windows and both Winlink Express instances
           (force-stop any process of that install still running after 60 s);
        4. move partial files to quarantine/<run_id> while Winlink is closed;
        5. set the profile's session type in each install's RMS Express.ini (Winlink is
           closed, so it reads it on start), start both instances again and open
           their sessions;
        6. check both Outboxes are empty.
        Raises AutomationError if the bench isn't ready afterwards."""
        self.say(f"--- Recovery after {run_id}: clearing Outboxes and restarting Winlink Express "
                 f"({self.profile.session_type})")
        caller = self.ui[self.caller]
        try:
            if caller.has_session_window() and caller.status().connected:
                caller.abort()
                for _ in range(45):
                    self.sleep(2)
                    if not caller.status().connected:
                        break
                else:
                    raise AutomationError(f"{self.calls[self.caller]} still connected 90 s after Abort")
        except AutomationError:
            raise
        except Exception as e:      # a dead session window is what a restart is for
            self.say(f"  (session status not readable: {e})")
        for st in (1, 2):
            try:
                for t in self.ui[st].dismiss_message_boxes():
                    self.say(f"  {self.calls[st]}: dismissed message box: {t[:120]}")
            except Exception as e:
                self.say(f"  ({self.calls[st]}: message boxes not checked: {e})")
        deleted, forced = {}, {}
        for st in (1, 2):
            deleted[st] = self.ui[st].delete_folder_messages("Outbox") if self.ui[st].has_main_window() else []
        for st in (1, 2):
            ui = self.ui[st]
            try:
                ui.close_session_window()
            except Exception as e:
                self.say(f"  ({self.calls[st]}: {e}; Winlink will be closed anyway)")
            closed = ui.close_main()
            self.sleep(3)
            if not closed or self.procs.running(self.installs[st - 1]):
                forced[st] = self.procs.kill(self.installs[st - 1])
                self.say(f"  {self.calls[st]}: force-stopped processes {forced[st]}")
                self.sleep(3)
            if self.procs.running(self.installs[st - 1]):
                raise AutomationError(f"{self.calls[st]}: Winlink/ARDOP processes still running after stop")
        moved = self._quarantine_partials(run_id)
        if moved:
            self.say(f"  moved {moved} partial file(s) to quarantine/{run_id}")
        if self.profile.restart:
            for st in (1, 2):
                self.say(f"  station {st} modem: {self.procs.restart_modem(self.profile.restart, st)}")
        for st in (1, 2):
            was = set_session_type(self.installs[st - 1], self.profile.session_type)
            if was and was != self.profile.session_type:
                self.say(f"  {self.calls[st]}: session type set to {self.profile.session_type} (was {was})")
            peer = self.calls[3 - st]
            was = set_remote_callsign(self.installs[st - 1], self.profile.session_type, peer)
            if was is not None and was != peer:
                self.say(f"  {self.calls[st]}: {self.profile.session_type} remote callsign set to {peer} (was {was or 'empty'})")
        for st in (1, 2):
            self.procs.launch(self.installs[st - 1])
            self.ui[st].wait_main()
        for st in (1, 2):
            self.ui[st].open_session(self.profile.session_type)
        for st in (1, 2):
            left = self.ui[st].folder_mids("Outbox")
            if left:
                raise AutomationError(f"{self.calls[st]}: Outbox has {len(left)} message(s) after recovery")
        n = {st: len(v) for st, v in deleted.items()}
        note = (f"deleted {n[1]} + {n[2]} Outbox messages, {moved} partial(s) quarantined"
                + (f", force-stopped {sorted(forced)}" if forced else ""))
        self.say(f"--- Recovery done: {note}")
        return {"deleted": deleted, "forced": forced, "partials": moved, "note": note}

