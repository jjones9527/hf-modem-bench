#!/usr/bin/env python3
"""WGN report: PACTOR 4 (N5TW's published figures) against the measured modems.

Modems come from docs/charts/wgn/points.csv (measured S:N, 3 kHz, median per setting).
PACTOR 4 is NOT measured here: N5TW "Take Three" (2 Nov 2020, SCS DR-7800, ~120 KB transfers, white noise),
bytes/min x 8/60 from the workbook published with the IONOS firmware (HFSimulator repo, devices simulation/,
"HF Wide" sheet, PACTOR 4 WGN column; the numbers match his chart); his x axis is the IONOS setting, not a measured S:N.

  .venv/bin/python scripts/wgn_pactor_chart.py [--svg-dir DIR]
writes docs/charts/wgn/pactor4-wgn.png (and .svg into --svg-dir for the PDF) and prints the comparison table.
"""
import argparse
import csv
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from hfbench.report import GRID, INK, INK2, SURFACE, MODEM_SLOTS, modem_color  # noqa: E402

# bytes/min 1635, 3994, 15872, 24261, 40249, 40286, 40336 x 8/60 (IONOS setting 0..30 dB)
P4 = [(0, 218), (5, 533), (10, 2116), (15, 3235), (20, 5367), (25, 5371), (30, 5378)]
P4_COLOR = "#7a3b8f"
PICK = [20, 15, 10, 5, 0]


def load():
    d = {}
    for r in csv.DictReader(open(ROOT / "docs/charts/wgn/points.csv")):
        if not r["snr_db"] or not r["net_bps"] or float(r["net_bps"]) <= 0:
            continue
        slot = next(m for m in MODEM_SLOTS if r["modem"].startswith(m))
        d.setdefault((slot, r["modem"], r["payload"]), []).append((float(r["snr_db"]), float(r["net_bps"])))
    return {k: sorted(v) for k, v in d.items()}


def interp(pts, x):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= x <= x1 and x1 != x0:
            t = (x - x0) / (x1 - x0)
            return math.exp(math.log(y0) + t * (math.log(y1) - math.log(y0)))
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--svg-dir")
    a = ap.parse_args()
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D

    data = load()
    fig, ax = plt.subplots(figsize=(8, 4.8), dpi=150)
    fig.patch.set_facecolor(SURFACE)
    ax.set_facecolor(SURFACE)
    handles = []
    for slot in MODEM_SLOTS:
        keys = [k for k in data if k[0] == slot]
        if not keys:
            continue
        col = modem_color(slot)
        for k in sorted(keys, key=lambda k: k[2]):
            small = k[2].endswith("5KB")
            xs, ys = zip(*data[k])
            ax.plot(xs, ys, color=col, lw=1.6, ls=(0, (5, 3)) if small else "-", marker="o", ms=4.5,
                    mfc=SURFACE if small else col, mec=col, zorder=3, alpha=0.9)
        handles.append(Line2D([], [], color=col, lw=2, marker="o", ms=6, label=keys[0][1]))
    px, py = zip(*P4)
    ax.plot(px, py, color=P4_COLOR, lw=2.2, ls=":", marker="D", ms=6, mfc=SURFACE, mec=P4_COLOR, zorder=5)
    handles.append(Line2D([], [], color=P4_COLOR, lw=2.2, ls=":", marker="D", ms=6, mfc=SURFACE,
                          label="PACTOR 4 (N5TW 2020, not measured here)"))
    ax.set_yscale("log")
    ax.set_ylim(10, 9000)
    ax.set_xlim(-15, 31)
    ax.set_xlabel("S:N (dB, 3 kHz): modems measured at the receiver; PACTOR 4 as set on the IONOS", color=INK2, fontsize=9)
    ax.set_ylabel("Net speed (bit/s), whole session", color=INK2, fontsize=9)
    ax.set_title("Net throughput on white noise, with PACTOR 4 from N5TW's data", loc="left", fontsize=11, color=INK)
    ax.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=8)
    handles += [Line2D([], [], ls="-", lw=2, color=INK2, label="50 KB (solid)"),
                Line2D([], [], ls=(0, (5, 3)), lw=2, color=INK2, label="5 KB (dashed)")]
    fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=7.5, frameon=False, labelcolor=INK,
               bbox_to_anchor=(0.5, 0.0))
    fig.tight_layout(rect=(0, 0.14, 1, 1))
    out = ROOT / "docs/charts/wgn"
    fig.savefig(out / "pactor4-wgn.png", facecolor=SURFACE)
    if a.svg_dir:
        fig.savefig(Path(a.svg_dir) / "pactor4-wgn.svg", facecolor=SURFACE)

    # comparison: net bit/s at fixed measured S:N (50 KB at 15+, 5 KB below), P4 at the same number as setting
    p4pts = [(x, y) for x, y in P4]
    print("| S:N (dB) | PACTOR 4 | " + " | ".join(m for m in MODEM_SLOTS if any(k[0] == m for k in data)) + " |")
    print("|---|---|" + "---|" * sum(1 for m in MODEM_SLOTS if any(k[0] == m for k in data)))
    for x in PICK:
        pay = "Text_50KB" if x >= 15 else "Text_5KB"
        cells = []
        p4 = interp(p4pts, x) or (p4pts[0][1] if x == 0 else None)
        for m in MODEM_SLOTS:
            ks = [k for k in data if k[0] == m and k[2] == pay]
            if not ks:
                continue
            v = interp(data[ks[0]], x)
            cells.append("n/a" if v is None else f"{v:,.0f} ({100 * v / p4:.0f} %)")
        print(f"| {x} ({pay[5:]}) | {p4:,.0f} | " + " | ".join(cells) + " |")
    print()
    for m in MODEM_SLOTS:
        ks = [k for k in data if k[0] == m]
        if ks:
            best = max((y, x) for k in ks for x, y in data[k])
            print(m, f"best {best[0]:,.0f} at {best[1]:.1f} dB = {100 * best[0] / 5378:.0f} % of 5,378")


if __name__ == "__main__":
    main()
