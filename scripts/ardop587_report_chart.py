#!/usr/bin/env python3
"""Chart and matched-S:N table for the ARDOP 1.0.3.587 report (docs/ardop-1.0.3.587-report.md).

ARDOP 1.0.2.9, VARA HF 4.9.1 and Data2G 0.5.1 come from docs/charts/wgn/points.csv (measured S:N, 3 kHz).
ARDOP 1.0.3.587 is typed in below from docs/results/4b-ardop-1.0.3.587.md (median net bit/s per setting).
PACTOR 4 is NOT measured here: it is read off N5TW's "Take Three" chart (2 Nov 2020, SCS DR-7800, 120 KB
transfers, x axis = IONOS setting, bytes/min x 0.1333), good to about +-10 %, shown dashed.

  .venv/bin/python scripts/ardop587_report_chart.py            # writes docs/charts/ardop587/*.png, prints tables
"""
import csv
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "charts" / "ardop587"

# (measured S:N dB, net bit/s) ; payload
A587 = {
    "Text_50KB": [(24.3, 1108), (16.4, 1114), (12.2, 967)],
    "Text_5KB": [(12.1, 606), (8.6, 474), (4.5, 294), (0.23, 157), (-4.17, 123), (-5.0, 39)],
}
# N5TW Take Three, WGN, PACTOR 4, by IONOS setting (dB) -> bit/s (bytes/min x 8/60)
P4_N5TW = [(30, 5373), (25, 5373), (20, 5373), (15, 3240), (10, 2107), (5, 533), (0, 133)]


def load():
    rows = list(csv.DictReader(open(ROOT / "docs/charts/wgn/points.csv")))
    d = {}
    for r in rows:
        if not r["snr_db"] or not r["net_bps"]:
            continue
        name = r["modem"].split()[0] + (" HF" if r["modem"].startswith("VARA") else "")
        if r["modem"].startswith("ARDOP"):
            name = "ARDOP 1.0.2.9"
        d.setdefault(name, {}).setdefault(r["payload"], []).append((float(r["snr_db"]), float(r["net_bps"]), r["variant"]))
    return d


def interp(series, x):
    """Log-linear interpolation of net bit/s at measured S:N x; None outside the measured range."""
    pts = sorted((s, n) for s, n, _ in series if n > 0)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= x <= x1:
            t = (x - x0) / (x1 - x0) if x1 != x0 else 0
            return math.exp(math.log(y0) + t * (math.log(y1) - math.log(y0)))
    return None


def main():
    data = load()
    OUT.mkdir(parents=True, exist_ok=True)
    print("| Payload | ARDOP 587 S:N | ARDOP 587 | VARA HF | 587/VARA | Data2G | 587/Data2G | PACTOR 4 (N5TW) | 587/P4 |")
    print("|---|---|---|---|---|---|---|---|---|")
    for pay, pts in A587.items():
        for s, n in pts:
            v = interp(data["VARA HF"][pay], s)
            g = interp(data["Data2G"][pay], s)
            p4 = interp([(a, b, "") for a, b in sorted(P4_N5TW)], s) if 0 <= s <= 30 else None
            f = lambda y: f"{y:,.0f}" if y else "n/a"
            r = lambda y: f"{n / y * 100:.0f} %" if y else "n/a"
            print(f"| {pay[5:]} | {s:.1f} | {n:,} | {f(v)} | {r(v)} | {f(g)} | {r(g)} | {f(p4)} | {r(p4)} |")

    fig, ax = plt.subplots(figsize=(9.5, 6), dpi=140)
    colors = {"Data2G": "#0072B2", "VARA HF": "#D55E00", "ARDOP 1.0.2.9": "#888888", "ARDOP 1.0.3.587 (dev)": "#009E73"}
    from matplotlib.lines import Line2D
    for name in ("Data2G", "VARA HF", "ARDOP 1.0.2.9"):
        for pay, ls, mk in (("Text_5KB", "-", "o"), ("Text_50KB", "--", "s")):
            sweep = sorted((s_, n) for s_, n, v in data[name].get(pay, []) if n > 0 and not v.startswith("cliff"))
            cliff = sorted((s_, n) for s_, n, v in data[name].get(pay, []) if n > 0 and v.startswith("cliff"))
            if sweep:
                ax.plot(*zip(*sweep), ls, marker=mk, ms=4.5, lw=1.4, color=colors[name])
            if cliff:
                ax.plot(*zip(*cliff), "x", ms=5, color=colors[name])
    for pay, ls, mk in (("Text_5KB", "-", "o"), ("Text_50KB", "--", "s")):
        ax.plot(*zip(*sorted(A587[pay])), ls, marker=mk, ms=7, lw=2.6, color=colors["ARDOP 1.0.3.587 (dev)"])
    ax.plot(*zip(*sorted(P4_N5TW)), ":", marker="D", ms=5, mfc="none", lw=1.3, color="#CC79A7")
    handles = [Line2D([0], [0], color=c, lw=2.4, label=n) for n, c in colors.items()]
    handles.append(Line2D([0], [0], color="#CC79A7", ls=":", marker="D", mfc="none", label="PACTOR 4 (N5TW 2020, IONOS setting, read off a chart)"))
    handles += [Line2D([0], [0], color="k", ls="-", marker="o", ms=4, label="solid: 5 KB messages (sweep)"),
                Line2D([0], [0], color="k", ls="--", marker="s", ms=4, label="dashed: 50 KB messages (sweep)"),
                Line2D([0], [0], color="k", ls="", marker="x", label="x: cliff steps (own level lowered)")]
    ax.set_yscale("log")
    ax.set_xlabel("S:N (dB, 3 kHz); bench modems measured at the receiver, PACTOR 4 as set on the IONOS")
    ax.set_ylabel("Net speed (bit/s), whole session")
    ax.set_title("White Gaussian noise: ARDOP 1.0.3.587 development build against the others")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend(handles=handles, fontsize=7.5, loc="lower right")
    fig.tight_layout()
    fig.savefig(OUT / "net-vs-snr.png")
    print("wrote", OUT / "net-vs-snr.png")


if __name__ == "__main__":
    main()
