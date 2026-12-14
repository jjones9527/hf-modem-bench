#!/usr/bin/env python3
"""Charts and points table for the fading report (docs/fading-report.md), built from the archived campaigns
in logs/archive/fade-*/ (runsheet.csv + runs.csv + snr.csv: channel and IONOS setting, net bit/s, measured S:N).

Modems and the campaigns that count (superseded and invalid ones are left out):
  VARA HF 4.9.1        fade-vara-{mpg,mpm,mpp}-{50k,5k}
  Data2G 0.5.1         fade-data2g-mpg-{50k,5k}-v2, fade-data2g-{mpm,mpp}-{50k,5k}   (MPG v1 superseded: level over the limit)
  Mercury 19947164     fade-mercuryv2-{mpg,mpm,mpp}-{50k,5k}
  ARDOP 1.0.3.587      fade-ardop587-{50k,5k}   (Burst, 2400 Hz, drive 80; one campaign, three channels)
  ARDOP 1.9.0.594      fade-ardop594-50k   (Phil's development build, Burst, 2400 Hz, drive 80, Express 1.8.6.6; 50 KB only, no 5 KB campaign;
                       the floor check floor-ardop594 is white noise and is not read here)
  ULTRA 0.6.4.5        fade-ultra645-{50k,5k}   (development build, bench relay, tx-drive 0.22; one campaign, three channels;
                       runs that delivered nothing (net 0, dnc) are in points.csv but not on the log-scale charts)

The VARA HF MPP 5 KB re-run (fade-vara-mpp-5k-rerun, station 2 ALC -5) is not read here: the 24 Nov runs stay the chart series.
Runs with no measured S:N (recorder gaps) are left off the S:N axis and counted in points.csv notes.
Net bit/s is the whole session (message bytes x 8 over connect to disconnect); Mercury's 50 KB runs are time-box
limited, so its net bit/s is what 60 minutes delivered.

  .venv/bin/python scripts/fading_report_charts.py [--svg-dir DIR]     # writes docs/charts/fading/*.png and points.csv
"""
import argparse
import csv
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from hfbench.report import GRID, INK, INK2, SURFACE  # noqa: E402

ARCH = ROOT / "logs" / "archive"
OUT = ROOT / "docs" / "charts" / "fading"
CH = ("MPG", "MPM", "MPP")
CH_LABEL = {"MPG": "MPG (good)", "MPM": "MPM (moderate)", "MPP": "MPP (poor)"}
COL = {"Data2G 0.5.1": "#1baf7a", "VARA HF 4.9.1": "#eb6834", "Mercury 19947164": "#7a3b8f", "ARDOP 1.0.3.587 Burst": "#e87ba4",
       "ARDOP 1.9.0.594 Burst": "#c0392b", "ULTRA 0.6.4.5": "#b8860b"}
MARK = {"Data2G 0.5.1": "o", "VARA HF 4.9.1": "s", "Mercury 19947164": "^", "ARDOP 1.0.3.587 Burst": "D", "ARDOP 1.9.0.594 Burst": "P", "ULTRA 0.6.4.5": "v"}


def campaigns():
    """(modem, campaign dir name) for every campaign that counts."""
    out = []
    for ch in ("mpg", "mpm", "mpp"):
        for pay in ("50k", "5k"):
            out.append(("VARA HF 4.9.1", f"fade-vara-{ch}-{pay}"))
            out.append(("Data2G 0.5.1", f"fade-data2g-{ch}-{pay}" + ("-v2" if ch == "mpg" else "")))
            out.append(("Mercury 19947164", f"fade-mercuryv2-{ch}-{pay}"))
    for pay in ("50k", "5k"):
        out.append(("ARDOP 1.0.3.587 Burst", f"fade-ardop587-{pay}"))
        out.append(("ULTRA 0.6.4.5", f"fade-ultra645-{pay}"))
    out.append(("ARDOP 1.9.0.594 Burst", "fade-ardop594-50k"))
    return out


def rows(path):
    return list(csv.DictReader(open(path))) if path.exists() else []


def load():
    """One dict per run: modem, channel, setting, payload, net_bps, snr (or None), outcome, delivered, attempted."""
    pts = []
    for modem, name in campaigns():
        d = ARCH / name
        sheet = {r["run_id"]: r for r in rows(d / "runsheet.csv")}
        snr = {r["run_id"]: r for r in rows(d / "snr.csv")}
        if not sheet:
            print(f"note: no archive for {name}", file=sys.stderr)
            continue
        for r in rows(d / "runs.csv"):
            s = sheet.get(r["run_id"])
            if s is None or not r.get("net_bps"):
                continue
            x = snr.get(r["run_id"], {}).get("data_snr_db", "")
            pts.append(dict(modem=modem, campaign=name, run_id=r["run_id"], channel=s["profile"], setting=int(s["snr_db"]),
                            payload=s["payload_file"], net_bps=float(r["net_bps"]), snr=float(x) if x else None,
                            outcome=r["outcome"], delivered=int(r["delivered"]), attempted=int(r["attempted"]),
                            session_s=float(r["session_s"] or 0)))
    return pts


def by_setting(pts, modem, ch):
    """{setting: (median S:N or None, median net, [nets], payload)} for one modem and channel."""
    g = defaultdict(list)
    for p in pts:
        if p["modem"] == modem and p["channel"] == ch and p["net_bps"] > 0:  # a run that delivered nothing has no speed (log axis)
            g[p["setting"]].append(p)
    out = {}
    for s, ps in g.items():
        xs = [p["snr"] for p in ps if p["snr"] is not None]
        out[s] = (st.median(xs) if xs else None, st.median(p["net_bps"] for p in ps), [p["net_bps"] for p in ps], ps[0]["payload"])
    return out


def style(ax):
    ax.set_facecolor(SURFACE)
    ax.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=8)


def legend_handles(modems):
    h = [Line2D([0], [0], color=COL[m], lw=2, marker=MARK[m], ms=5, label=m) for m in modems]
    h += [Line2D([0], [0], color=INK2, lw=0, marker="o", ms=5, label="50 KB payload (filled)"),
          Line2D([0], [0], color=INK2, lw=0, marker="o", ms=5, mfc=SURFACE, label="5 KB payload (open)")]
    return h


def chart_net(pts, modems, save):
    """Net speed against measured S:N, one panel per channel, every modem; two runs per setting as dots, the median joined."""
    fig, axes = plt.subplots(1, 3, figsize=(12.5, 4.8), dpi=150, sharey=True)
    fig.patch.set_facecolor(SURFACE)
    for ax, ch in zip(axes, CH):
        style(ax)
        for m in modems:
            bs = by_setting(pts, m, ch)
            line = sorted((v[0], v[1]) for v in bs.values() if v[0] is not None)
            if line:
                ax.plot(*zip(*line), "-", color=COL[m], lw=1.6, alpha=0.9)
            for s, (x, med, nets, pay) in bs.items():
                if x is None:
                    continue
                big = pay == "Text_50KB"
                ax.plot([x] * len(nets), nets, MARK[m], ms=5, color=COL[m], mfc=COL[m] if big else SURFACE, alpha=0.9)
        ax.set_yscale("log")
        ax.set_title(CH_LABEL[ch], loc="left", fontsize=10, color=INK)
        ax.set_xlabel("Measured S:N at the receiver (dB, 3 kHz)", color=INK2, fontsize=8.5)
    axes[0].set_ylabel("Net speed (bit/s), whole session", color=INK2, fontsize=8.5)
    fig.suptitle("Fading channels: net speed against measured S:N", x=0.01, ha="left", fontsize=12, color=INK)
    fig.legend(handles=legend_handles(modems), loc="lower center", ncol=4, fontsize=8, frameon=False, labelcolor=INK)
    fig.tight_layout(rect=(0, 0.13, 1, 0.95))
    save(fig, "net-vs-snr-by-channel.png")


def chart_modem(pts, modems, save):
    """One panel per modem: the three channels on the same axes, to show how much the channel type matters."""
    cc = {"MPG": "#2a78d6", "MPM": "#eb6834", "MPP": "#7a3b8f"}
    fig, axes = plt.subplots(1, len(modems), figsize=(2.9 * len(modems), 4.6), dpi=150, sharey=True)
    fig.patch.set_facecolor(SURFACE)
    for ax, m in zip(axes, modems):
        style(ax)
        for ch in CH:
            bs = by_setting(pts, m, ch)
            line = sorted((v[0], v[1]) for v in bs.values() if v[0] is not None)
            if line:
                ax.plot(*zip(*line), "-o", ms=4, lw=1.5, color=cc[ch], label=ch)
        ax.set_yscale("log")
        ax.set_title(m, loc="left", fontsize=9.5, color=INK)
        ax.set_xlabel("Measured S:N (dB)", color=INK2, fontsize=8.5)
    axes[0].set_ylabel("Net speed (bit/s), median of two runs", color=INK2, fontsize=8.5)
    axes[-1].legend(frameon=False, fontsize=8, labelcolor=INK)
    fig.suptitle("Does the fading type matter? MPG, MPM and MPP for each modem", x=0.01, ha="left", fontsize=12, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    save(fig, "channel-effect-by-modem.png")


def chart_ratio(pts, modems, save):
    """Net speed at the three 50 KB settings, as a share of the best modem on the same channel and setting."""
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.2), dpi=150, sharey=True)
    fig.patch.set_facecolor(SURFACE)
    sets = (30, 25, 20, 15, 10, 5, 0)
    for ax, ch in zip(axes, CH):
        style(ax)
        tab = {m: by_setting(pts, m, ch) for m in modems}
        w = 0.8 / len(modems)
        for i, m in enumerate(modems):
            vals = []
            for s in sets:
                best = max((tab[k][s][1] for k in modems if s in tab[k]), default=None)
                vals.append(tab[m][s][1] / best * 100 if best and s in tab[m] else 0)
            ax.bar([j + i * w for j in range(len(sets))], vals, w * 0.92, color=COL[m], label=m)
        ax.set_xticks([j + 0.4 - w / 2 for j in range(len(sets))])
        ax.set_xticklabels([str(s) for s in sets])
        ax.set_title(CH_LABEL[ch], loc="left", fontsize=10, color=INK)
        ax.set_xlabel("IONOS setting (dB)", color=INK2, fontsize=8.5)
    axes[0].set_ylabel("% of the fastest modem at that setting", color=INK2, fontsize=8.5)
    fig.suptitle("Share of the fastest modem, by IONOS setting (setting, not measured S:N, since modem drive levels differ)", x=0.01,
                 ha="left", fontsize=11, color=INK)
    fig.legend(handles=[Line2D([0], [0], color=COL[m], lw=6, label=m) for m in modems], loc="lower center", ncol=3, fontsize=8,
               frameon=False, labelcolor=INK)
    fig.tight_layout(rect=(0, 0.12, 1, 0.94))
    save(fig, "share-of-fastest.png")


def write_points(pts, modems):
    path = OUT / "points.csv"
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["modem", "channel", "setting_db", "payload", "runs", "snr_runs", "snr_db_median", "net_bps_median", "net_bps_min",
                    "net_bps_max", "delivered", "attempted", "outcomes"])
        for m in modems:
            for ch in CH:
                for s in sorted({p["setting"] for p in pts if p["modem"] == m and p["channel"] == ch}, reverse=True):
                    ps = [p for p in pts if p["modem"] == m and p["channel"] == ch and p["setting"] == s]
                    xs = [p["snr"] for p in ps if p["snr"] is not None]
                    # speed statistics over the runs that delivered something (outcomes lists them all, dnc included)
                    nets = [p["net_bps"] for p in ps if p["net_bps"] > 0] or [0.0]
                    w.writerow([m, ch, s, ps[0]["payload"], len(ps), len(xs), f"{st.median(xs):.2f}" if xs else "",
                                f"{st.median(nets):.0f}", f"{min(nets):.0f}", f"{max(nets):.0f}", sum(p["delivered"] for p in ps),
                                sum(p["attempted"] for p in ps), " ".join(p["outcome"] for p in ps)])
    return path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--svg-dir")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    pts = load()
    modems = [m for m in COL if any(p["modem"] == m for p in pts)]

    def save(fig, name):
        fig.savefig(OUT / name, facecolor=SURFACE)
        if a.svg_dir:
            fig.savefig(Path(a.svg_dir) / (Path(name).stem + ".svg"), facecolor=SURFACE)
        plt.close(fig)
        print("wrote", OUT / name)

    chart_net(pts, modems, save)
    chart_modem(pts, modems, save)
    chart_ratio(pts, modems, save)
    print("wrote", write_points(pts, modems))
    print(f"{len(pts)} runs, {sum(1 for p in pts if p['snr'] is None)} without measured S:N, modems: {', '.join(modems)}")


if __name__ == "__main__":
    main()
