import json

from hfbench.ionos import Ionos, LevelMonitor, parse_status, read_status

LINE = ("STATUS MODE=MPG S:N_DB=0 REV=2.06 GEN=453 INPUT_MVPP=47 INPUT_MVPP_MAXHOLD=86.5 BUILD=7af739e-bench@x")


class FakeSer:
    timeout = 1.0

    def __init__(self, mvpp, hold):
        self.mvpp, self.hold, self.buf = mvpp, hold, []

    def reset_input_buffer(self):
        self.buf = []

    def write(self, b):
        if b.startswith(b"STATUS"):
            self.buf.append(f"STATUS MODE=MPG S:N_DB=0 GEN=1 INPUT_MVPP={self.mvpp} INPUT_MVPP_MAXHOLD={self.hold}\r\n".encode())

    def readline(self):
        return self.buf.pop(0) if self.buf else b""


def test_parse_status():
    d = parse_status(LINE)
    assert d["MODE"] == "MPG" and d["INPUT_MVPP"] == 47.0 and d["INPUT_MVPP_MAXHOLD"] == 86.5 and d["S:N_DB"] == 0.0


def test_read_status_none_when_silent():
    class Silent(FakeSer):
        def write(self, b):
            pass
    assert read_status(Ionos(Silent(1, 1))) is None


def test_monitor_peak_and_log(tmp_path):
    ser = FakeSer(300, 86.5)
    m = LevelMonitor(Ionos(ser), tmp_path / "l.jsonl")
    m.poll_once()
    m.begin("r1")
    for v in (400, 1150, 600):
        ser.mvpp = v
        m.poll_once()
    info = m.end()
    assert info == {"peak_mvpp": 1150.0, "over_warn": True, "over_limit": False}
    recs = [json.loads(x) for x in (tmp_path / "l.jsonl").read_text().splitlines()]
    assert recs[-1]["event"] == "run_end" and recs[2]["run_id"] == "r1"


def test_maxhold_rise_counts(tmp_path):
    ser = FakeSer(300, 86.5)
    m = LevelMonitor(Ionos(ser), tmp_path / "l.jsonl")
    m.poll_once()
    m.begin("r1")
    ser.hold = 1250
    m.poll_once()
    assert m.end()["over_limit"] is True
