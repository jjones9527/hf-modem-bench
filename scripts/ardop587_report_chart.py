#!/usr/bin/env python3
"""Chart and matched-S:N table for the ARDOP 1.0.3.587 report (docs/ardop-1.0.3.587-report.md).

ARDOP 1.0.2.9, VARA HF 4.9.1 and Data2G 0.5.1 come from docs/charts/wgn/points.csv (measured S:N, 3 kHz).
ARDOP 1.0.3.587 is typed in below from docs/results/4b-ardop-1.0.3.587.md (median net bit/s per setting).
PACTOR 4 is NOT measured here: it is N5TW's "Take Three" figures (his published workbook) (2 Nov 2020, SCS DR-7800, 120 KB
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
# Legacy 2000 Hz path (4-5 Dec 2026; Express sent 2000MAX, so Burst never ran)
A587 = {
    "Text_50KB": [(24.3, 1108), (16.4, 1114), (12.2, 967)],
    "Text_5KB": [(12.1, 606), (8.6, 474), (4.5, 294), (0.23, 157), (-4.17, 123), (-5.0, 39)],
}
# Burst at 2400 Hz (6 Dec 2026, Express 1.8.6.5, DriveLevel 86): docs/results/4b-ardop-1.0.3.587.md, Stage 4c
A587B = {
    "Text_50KB": [(28.5, 5494), (19.2, 4932), (15.7, 3838)],
    "Text_5KB": [(15.8, 2505), (12.0, 1804), (7.5, 1244), (2.8, 729), (1.0, 618), (-0.9, 315), (-3.9, 233)],
}
# N5TW Take Three, WGN, PACTOR 4, by IONOS setting (dB) -> bit/s (bytes/min x 8/60)
# from the workbook published with the IONOS firmware (HFSimulator repo): bytes/min 40336, 40286, 40249, 24261, 15872, 3994, 1635 x 8/60
P4_N5TW = [(30, 5378), (25, 5371), (20, 5367), (15, 3235), (10, 2116), (5, 533), (0, 218)]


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


def table(data, series, title):
    print(f"\n### {title}")
    print("| Payload | ARDOP 587 S:N | ARDOP 587 | VARA HF | 587/VARA | Data2G | 587/Data2G | PACTOR 4 (N5TW) | 587/P4 |")
    print("|---|---|---|---|---|---|---|---|---|")
    for pay, pts in series.items():
        for s, n in pts:
            v = interp(data["VARA HF"][pay], s)
            g = interp(data["Data2G"][pay], s)
            p4 = interp([(a, b, "") for a, b in sorted(P4_N5TW)], s) if 0 <= s <= 30 else None
            f = lambda y: f"{y:,.0f}" if y else "n/a"
            r = lambda y: f"{n / y * 100:.0f} %" if y else "n/a"
            print(f"| {pay[5:]} | {s:.1f} | {n:,} | {f(v)} | {r(v)} | {f(g)} | {r(g)} | {f(p4)} | {r(p4)} |")


def main():
    ap = __import__("argparse").ArgumentParser()
    ap.add_argument("--svg-dir")
    a = ap.parse_args()
    data = load()
    OUT.mkdir(parents=True, exist_ok=True)
    table(data, A587B, "Burst 2400 Hz")
    table(data, A587, "Legacy 2000 Hz")

    import sys
    sys.path.insert(0, str(ROOT / "src"))
    from hfbench.report import GRID, INK, INK2, SURFACE
    col = {"Data2G": "#1baf7a", "VARA HF": "#eb6834", "ARDOP 1.0.2.9": "#2a78d6", "587": "#e87ba4", "P4": "#7a3b8f"}
    from matplotlib.lines import Line2D
    fig, ax = plt.subplots(figsize=(8.6, 5.4), dpi=150)
    fig.patch.set_facecolor(SURFACE)
    ax.set_facecolor(SURFACE)
    for name in ("Data2G", "VARA HF", "ARDOP 1.0.2.9"):
        for pay, ls, small in (("Text_5KB", (0, (5, 3)), True), ("Text_50KB", "-", False)):
            sweep = sorted((s_, n) for s_, n, v in data[name].get(pay, []) if n > 0 and not v.startswith("cliff"))
            cliff = sorted((s_, n) for s_, n, v in data[name].get(pay, []) if n > 0 and v.startswith("cliff"))
            allp = sorted(sweep + cliff)
            if allp:
                ax.plot(*zip(*allp), ls=ls, marker="o", ms=4, lw=1.3, color=col[name], mfc=SURFACE if small else col[name], alpha=0.85)
    for pay, small in (("Text_5KB", True), ("Text_50KB", False)):
        ax.plot(*zip(*sorted(A587[pay])), ls=(0, (5, 3)) if small else "-", marker="o", ms=5, lw=1.4,
                color=col["587"], mfc=SURFACE if small else col["587"], alpha=0.55)
        ax.plot(*zip(*sorted(A587B[pay])), ls=(0, (5, 3)) if small else "-", marker="o", ms=7, lw=2.6,
                color=col["587"], mfc=SURFACE if small else col["587"], zorder=5)
    ax.plot(*zip(*sorted(P4_N5TW)), ":", marker="D", ms=6, mfc=SURFACE, lw=2.0, color=col["P4"], zorder=4)
    handles = [Line2D([0], [0], color=col["587"], lw=2.8, label="ARDOP 1.0.3.587 Burst, 2400 Hz (6 Dec)"),
               Line2D([0], [0], color=col["587"], lw=1.4, alpha=0.55, label="ARDOP 1.0.3.587 legacy, 2000 Hz (4-5 Dec)"),
               Line2D([0], [0], color=col["ARDOP 1.0.2.9"], lw=2, label="ARDOP 1.0.2.9"),
               Line2D([0], [0], color=col["VARA HF"], lw=2, label="VARA HF 4.9.1"),
               Line2D([0], [0], color=col["Data2G"], lw=2, label="Data2G 0.5.1"),
               Line2D([0], [0], color=col["P4"], ls=":", lw=2, marker="D", mfc=SURFACE, label="PACTOR 4 (N5TW 2020, not measured here)"),
               Line2D([0], [0], color=INK2, ls="-", lw=2, label="50 KB (solid)"),
               Line2D([0], [0], color=INK2, ls=(0, (5, 3)), lw=2, label="5 KB (dashed)")]
    ax.set_yscale("log")
    ax.set_xlabel("S:N (dB, 3 kHz): modems measured at the receiver; PACTOR 4 as set on the IONOS", color=INK2, fontsize=9)
    ax.set_ylabel("Net speed (bit/s), whole session", color=INK2, fontsize=9)
    ax.set_title("White Gaussian noise: ARDOP 1.0.3.587 (Burst) against the others", loc="left", fontsize=11, color=INK)
    ax.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=8)
    fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=7.5, frameon=False, labelcolor=INK, bbox_to_anchor=(0.5, 0.0))
    fig.tight_layout(rect=(0, 0.16, 1, 1))
    fig.savefig(OUT / "net-vs-snr.png", facecolor=SURFACE)
    if a.svg_dir:
        fig.savefig(Path(a.svg_dir) / "net-vs-snr.svg", facecolor=SURFACE)
    print("wrote", OUT / "net-vs-snr.png")


if __name__ == "__main__":
    main()
