# ARDOP 1.0.3.587 (development build) on white noise: Burst at 2400 Hz against VARA HF, Data2G and PACTOR 4

For Phil (ARDOP development). From VA3ZTF's HF modem bench, 6 Dec 2026 (Burst re-run); the earlier 4–5 Dec legacy-path
results are kept in the appendix. **Development build, not for publication.** The full run record is in the bench
repository (`docs/results/4b-ardop-1.0.3.587.md`, Stage 4c); the other modems' figures are the published ones in the
WGN report (`docs/wgn-report.md`).

**Why a re-run.** Our first report (4–5 Dec) was all in legacy mode at 2000 Hz: Winlink Express sent `2000MAX`, which overrode
the TNC's 2400 setting (`BURST-SELECTION Legacy`, no Burst frame). Following your note we applied your Express patch
(1.8.6.5), set the P2P channel bandwidth to 2400 in both Express installs, confirmed Burst on the smoke runs, and repeated
the white-noise sweeps in full. **This report is that re-run; the first report's conclusions are withdrawn** (appendix).

## Summary

- **Burst works, and it is a large step.** 324 of 324 messages delivered and all 324 attachments byte-identical, across 38
  runs with no corruption, stall, cut or time-boxed run. Burst is confirmed in the TNC debug logs of both stations for
  38 of 38 sessions (`BURST-SELECTION Armed` / `Probing`, then `Burst <id>`, `BURST-STREAM-*` frames; no `Legacy`).
- **Speed.** Net **5,494 bit/s at 28.5 dB** measured S:N (50 KB messages), 4,932 at 19.2 dB and 3,838 at 15.7 dB. The legacy
  path gave 1,108, 1,114 and 967 bit/s at 24.3, 16.4 and 11.9 dB, so Burst is about 4 to 5 times as fast at the same
  settings. On 5 KB messages it runs 2,505 bit/s at 15.8 dB and 1,804 at 12.0 dB (legacy: 606 at 12.1).
- **Weak signals.** Every run delivered 10 of 10 down to the lowest setting, **−3.9 dB** measured (233 bit/s), where the
  legacy path delivered 4 of 10 at best and ARDOP 1.0.2.9 delivered nothing below about −3 dB. We did not go lower, so the
  floor is not found.
- **Against VARA HF and Data2G** (same measured S:N): well ahead of VARA HF everywhere both were measured (about 1.5 to 2.9
  times), and **level with Data2G** from about 1 to 28 dB on the same payload size (94–116 %), 70 % at −0.9 dB and ahead
  at −3.9 dB. Data2G's own curve below −3 dB is a "cliff" series and not monotonic, so that last comparison is indicative.
- **Against PACTOR 4 (not measured here; N5TW's 2020 chart, extrapolated):** the 50 KB Burst points sit at about 100–110 %
  of PACTOR 4's figure at 15.7, 19.2 and 28.5 dB; the 5 KB points are 70 % of it at 12–16 dB and above it at 7.5 dB and
  below. Read this loosely; the limits are listed below.
- **Drive level.** DriveLevel was lowered from 90 to 86: at 90 the IONOS Lvl peaked at about 1,100 mV p-p against our
  1,200 limit (Burst peaks higher than the legacy frames). At 86 the operator read about 850 mV p-p.

![Net speed against measured S:N](charts/ardop587/net-vs-snr.png)

## What was tested

| | |
|---|---|
| Build | ARDOP_Win "1.0.3.0.587" (called 1.0.3.587 here), sent 3 Dec 2026, no commit hash. sha256 `804f8882ef5b411e8430d9397e6650e673f7d1519b598dedc563e9991bd525b2` |
| Setup | Two Winlink Express **1.8.6.5** instances (your patch, Express_13.zip) on one Windows machine, one IONOS HF channel simulator (firmware 2.06), audio only. **Ardop P2P Channel Bandwidth 2400** in both Express inis; TNC `ARQBandwidth=2400MAX`. **DriveLevel 86**, both stations; other TNC settings unchanged. No relay (not needed for ARDOP) |
| Channel | White Gaussian noise only, 3 kHz. No fading yet for this build |
| Workload | One-way, station 2 to station 1, ten messages per run: 50 KB at the good-S:N settings (WGN 40, 22, 17), 5 KB below (WGN 17, 12, 7, 2, 0, −2, −5). Three runs per setting, 60-minute time box (none reached it). A crest campaign adds one run of 3 × 5 KB at each of eight settings, for the PAPR figures |
| S:N axis | **Measured at the receiver** for ARDOP's own data frames (3 kHz), not the IONOS setting |
| Speed | Net bit/s: message bytes × 8 over the whole session, connect to disconnect. Per-message rates are higher (below) |

Measured S:N depends on the waveform, so compare modems at equal measured S:N, not at equal IONOS setting. At the same
setting the Burst data frames measured 3 to 4 dB above the legacy ones (WGN 40: 28.5 against 24.3 dB; WGN 17: 15.7 against 12.0 dB).

## Results: ARDOP 1.0.3.587, Burst at 2400 Hz

All runs completed; every message was delivered and identical. Net bit/s is the median of three runs (range in brackets).

| IONOS setting | Measured S:N | Delivered | Net bit/s | Per message | Connect | PAPR (0.01 %) |
|---|---|---|---|---|---|---|
| WGN 40, 50 KB | 28.5 dB | 30 of 30 | **5,494** (5,198–5,776) | 6,367 | 5–8 s | 7.9 dB |
| WGN 22, 50 KB | 19.2 | 30 of 30 | **4,932** (4,738–4,946) | 5,530 | 4–12 s | 7.9 |
| WGN 17, 50 KB | 15.7 | 30 of 30 | **3,838** (3,699–3,855) | 4,162 | 4–9 s | 6.8 |
| WGN 17, 5 KB | 15.8 | 30 of 30 | **2,505** (2,488–2,523) | 3,440 | 4 s | 6.6 |
| WGN 12, 5 KB | 12.0 | 30 of 30 | **1,804** (1,795–1,919) | 2,483 | 4 s | 5.6 |
| WGN 7, 5 KB | 7.5–7.7 | 30 of 30 | **1,244** (1,138–1,415) | 1,716 | 4–5 s | 5.1–5.4 |
| WGN 2, 5 KB | 2.8–2.9 | 30 of 30 | **729** (614–750) | 801 | 4–8 s | 5.0 |
| WGN 0, 5 KB | 0.9–1.0 | 30 of 30 | **618** (617–643) | 729 | 4–8 s | 4.8 |
| WGN −2, 5 KB | −0.9 | 30 of 30 | **315** (285–350) | 385 | 4 s | 4.7 |
| WGN −5, 5 KB | −3.9 to −3.8 | 30 of 30 | **233** (229–241) | 286 | 4–8 s | 4.7 |

Smoke runs at WGN 40 (3 × 50 KB, drive 86) gave per-message rates of 6,745 / 8,432 / 8,439 bit/s. Station 2's mean data
level falls from −14.2 to −10.9 dBFS as ARDOP moves to lower-order frames, at an almost constant peak of about −6 dBFS
digital (−5.4 to −6.1 in every run), so the PAPR falls from 7.9 to 4.7 dB. At the WGN 40 and 22 settings the first message of
a run is the slowest (5,300–5,500 bit/s against about 6,900 for the rest); about 14 % of a session is connect and handover.

## Against ARDOP 1.0.2.9 and the legacy path of this build

| Measured S:N | ARDOP 1.0.2.9 | 1.0.3.587 legacy 2000 Hz | 1.0.3.587 Burst 2400 Hz |
|---|---|---|---|
| about 20–28 dB (50 KB) | 1,259 (21.9 dB) | 1,108 (24.3 dB) | 4,932 (19.2 dB), 5,494 (28.5 dB) |
| about 16 dB (50 KB) | 999 (15.4 dB) | 1,114 (16.4 dB) | 3,838 (15.7 dB) |
| about 12 dB (5 KB) | 499 (10.8 dB) | 606 (12.1 dB) | 1,804 (12.0 dB) |
| about 3–4 dB (5 KB) | 143 (3.1 dB) | 294 (4.5 dB) | 729 (2.8 dB) |
| about 0–1 dB (5 KB) | 79 (−0.8 dB) | 157 (0.2 dB) | 618 (1.0 dB) |
| about −4 dB (5 KB) | nothing delivered at −6.0; 69 at −2.9 | 123 (−4.0 dB) | 233 (−3.9 dB) |

## Against VARA HF 4.9.1 and Data2G 0.5.1, at the same measured S:N

Their speeds are interpolated (log-linear, same payload size) between their measured points at ARDOP's S:N. Where ARDOP's
S:N is outside what they measured, the cell is "n/a".

| Payload | S:N (dB) | ARDOP 587 Burst | VARA HF | ARDOP / VARA | Data2G | ARDOP / Data2G |
|---|---|---|---|---|---|---|
| 50 KB | 28.5 | 5,494 | n/a | n/a | 5,205 | 106 % |
| 50 KB | 19.2 | 4,932 | 2,886 | 171 % | 4,339 | 114 % |
| 50 KB | 15.7 | 3,838 | 2,315 | 166 % | n/a | n/a |
| 5 KB | 15.8 | 2,505 | n/a | n/a | 2,166 | 116 % |
| 5 KB | 12.0 | 1,804 | 1,160 | 155 % | 1,778 | 101 % |
| 5 KB | 7.5 | 1,244 | 774 | 161 % | 1,298 | 96 % |
| 5 KB | 2.8 | 729 | 329 | 222 % | 776 | 94 % |
| 5 KB | 1.0 | 618 | 212 | 291 % | 634 | 97 % |
| 5 KB | −0.9 | 315 | 139 | 227 % | 449 | 70 % |
| 5 KB | −3.9 | 233 | 119 | 195 % | 111 | 211 % |

- **Read the last two rows loosely.** VARA HF's and Data2G's points below −3 dB come from a "cliff" series in which each
  modem's own level was lowered; their modes switch with it, so Data2G's curve is not monotonic there (111 bit/s at −3.6 dB,
  325 at −2.7 dB).
- **Payload size matters:** the same modem at the same S:N is slower on 5 KB than on 50 KB. Compare within a payload size, as the table does.
- **Different levels and modes:** VARA HF ran 5.4 dB below the bench's equal-average-power level (its peaks turned the IONOS
  level red). ARDOP Burst ran at drive 86 with digital peaks at about −6 dBFS, and its measured S:N is for its own frames. The
  comparison is at equal average power at the receiver, not at equal peak power; Burst's PAPR (4.7 to 7.9 dB) is lower than
  VARA HF's 11.7 dB at its fast modes, so at equal peak power its position would improve against VARA HF. The Data2G build and drive are in the WGN report.

## Against PACTOR 4 (extrapolated, not measured on this bench)

We have no PACTOR 4 hardware. The figures are N5TW's, from the SCS DR-7800 TNC in *A comparison of Winlink digital mode
performance… Take Three* (Nov 2020), read off his chart for white noise (±10 %, bytes per minute × 8/60):

| IONOS setting (dB) | 30 | 25 | 20 | 15 | 10 | 5 | 0 |
|---|---|---|---|---|---|---|---|
| PACTOR 4 (bit/s) | 5,370 | 5,370 | 5,370 | 3,240 | 2,110 | 530 | 130 |

His paper stops at 0 dB. Against ARDOP 1.0.3.587 Burst (PACTOR 4 interpolated at ARDOP's measured S:N):

| S:N (dB) | ARDOP 587 Burst | PACTOR 4 (N5TW) | ARDOP / PACTOR 4 |
|---|---|---|---|
| 28.5 (50 KB) | 5,494 | 5,373 | 102 % |
| 19.2 (50 KB) | 4,932 | 4,955 | 100 % |
| 15.7 (50 KB) | 3,838 | 3,478 | 110 % |
| 15.8 (5 KB) | 2,505 | 3,513 | 71 % |
| 12.0 (5 KB) | 1,804 | 2,503 | 72 % |
| 7.5 (5 KB) | 1,244 | 1,060 | 117 % |
| 2.8 (5 KB) | 729 | 289 | 252 % |
| 1.0 (5 KB) | 618 | 176 | 352 % |

What limits this comparison:
- **Different axes.** His S:N is the IONOS setting. Ours is measured at the receiver, and each modem's measured value differs from
  its setting by a different amount (3 to 4 dB for Burst against legacy). Comparing by setting would move ARDOP's points by
  those differences, so the ratios carry that on top of the ±10 % reading error.
- **Different workload and hardware.** He used about 120 KB transfers for the fast modes, two SCS TNCs and sound cards with
  isolation transformers. Fast modes run faster on larger transfers; our 5 KB points sit below what the same modem
  does at 120 KB, which is why the 5 KB rows at 12–16 dB look lower than the 50 KB rows.
- **One run per point, as far as the paper says;** no spread on his chart.
- **Take Two (July 2020) of the same paper has different PACTOR 4 numbers** because the simulator was revised; Take Three
  is the one used here.
- **PACTOR 4 fades.** On his fading channels PACTOR 4 leads (see the bench's fading report); we have not run fading for 1.0.3.587.

## Things the data suggests looking at

These are observations, not diagnoses.

1. **The connect line still reads `SESSION BW = 2000 HZ` in Burst sessions.** Burst is selected after probing (`Armed` / `Probing`,
   then `Burst <id>`); anyone checking mode from the connect line alone will think it is legacy. We now check the Burst lines.
2. **No floor yet.** Every WGN −5 run (−3.9 dB measured) delivered 10 of 10 with no time-boxing, so the weak-signal limit of Burst
   was not reached by this sweep. We could add settings below −5 if that is useful.
3. **First message slower than the rest** at the top settings (5,300–5,500 against about 6,900 bit/s at WGN 22), which looks like
   a mode ramp-up; net speed at 50 KB would gain a little if it were faster.
4. **Drive level and Lvl.** Burst peaks about 6 dBFS digital at DriveLevel 86 and 90 alike in our transmit logs, but the IONOS
   Lvl read about 1,100 mV p-p at 90 and about 850 at 86, and 500 at 75 (−13.5 dBFS digital). We can't explain the 86 against 90
   difference from the logs. Its sweeps' peaks are all −5.4 to −6.1 dBFS.
5. **Routine bench noise only:** the Winlink automation logs `COMError` lines and one retry per sweep; no run was lost and
   there was no duplicate-message reset.

## Limits of this comparison

- **White noise only.** Fading (MPG, MPM, MPP) has not been run for this build. VARA HF and Data2G are done on fading.
- **Audio only.** No transmitter or receiver is in the loop, so ALC, linearity and AGC effects are not exercised. Dense
  constellations such as 16QAM are the most sensitive to them.
- **One-way workload, one payload type** (incompressible text attachments), so no effect of Winlink's compression.
- **Single bench, single machine.** Both Winlink instances share one Windows PC and one simulator.
- **Development build.** The commit it was built from is unknown, so a later build may behave differently.
- **Drive level changed between the two reports** (90 / 75 legacy, 86 Burst); levels are in the setup table.

## Where the data is

Run sheets, per-run results and measured S:N are in `runs/*ardop587*` and the stage file `docs/results/4b-ardop-1.0.3.587.md`
(Stage 4c) of the bench repository; the chart and the matched-S:N tables are generated by `scripts/ardop587_report_chart.py`.
The package this report came in also holds both stations' TNC debug and ARQ session logs for the Burst runs (README.txt lists them).

## Appendix: the first report (4–5 Dec 2026), legacy 2000 Hz path, withdrawn

> **Correction (5 Dec 2026), after Phil's reading of our logs.** Every session in these results ran in **legacy mode at
> 2000 Hz**, not Burst: `BURST-SELECTION Legacy`, `SESSION BW = 2000 HZ`, the old `ofdm` offer, and no Burst bulk
> frame. Our Winlink Express sent `2000MAX` and so overrode the TNC's own 2400 setting. The conclusions of that report about
> progress are withdrawn. What stands is that the legacy path works (291/291 identical) and its weak-signal floor. Setup then:
> Express 1.8.6.0, bandwidth 2000, DriveLevel 90 / 75.

### A.1 Results, legacy 2000 Hz path

| IONOS setting | Measured S:N | Delivered | Net bit/s (median of runs) | Connect |
|---|---|---|---|---|
| WGN 40, 50 KB | 24.3 to 25.1 dB | 29 of 29 | 1,108 | 4–12 s |
| WGN 22, 50 KB | 16.4 dB | 30 of 30 | 1,114 | 4–8 s |
| WGN 17, 50 KB | 11.9 to 12.7 dB | 29 of 29 | 967 | 4–7 s |
| WGN 17, 5 KB | 12.1 dB | 30 of 30 | 606 | 4–8 s |
| WGN 12, 5 KB | 7.5 to 9.2 dB | 30 of 30 | 474 | 4–5 s |
| WGN 7, 5 KB | 4.5 dB | 30 of 30 | 294 | 4–5 s |
| WGN 2, 5 KB | 0.2 to 0.3 dB | 30 of 30 | 157 | 4–5 s |
| WGN 0, 5 KB | −4.0 to −4.5 dB | 30 of 30 | 123 | 4 s |
| WGN −2, 5 KB | −2.0 / −5.5 / −5.9 dB | 16 of 18 (two runs time-boxed, one `dnc`) | 58 | 4 s |
| WGN −5, 5 KB | −4.9 to −5.1 dB | 12 of 12 attempted (all three runs time-boxed at 4 of 10) | 39 | 4–7 s |

The first smoke run (3 × 50 KB at WGN 40) gave 1,185 and 1,170 bit/s net. The IONOS Lvl peak stayed under 1,000 mV p-p. Peaks
reach about −6 dBFS digital, as for 1.0.3.3. The data waveform's PAPR runs 3.1 to 9.1 dB.

### A.2 Against ARDOP 1.0.2.9

| Measured S:N, 1.0.2.9 vs 1.0.3.587 | 1.0.2.9 net bit/s | 1.0.3.587 net bit/s |
|---|---|---|
| 21.9 dB vs 24.3 dB | 1,259 | 1,108 (12 % slower, on 2 dB more S:N) |
| 15.4 dB vs 16.4 dB | 999 (2 corrupted messages) | 1,114 (no corruption) |
| 10.8 dB vs 11.9–12.7 dB, 50 KB | 552 (time-boxed) | 967 (1.75×) |
| 6.7 dB vs 7.5–9.2 dB | 206 | 474 (about 2.3×) |
| 3.1 dB vs 4.5 dB | 143 | 294 (about 2×) |
| −0.8 dB vs 0.2 dB | 79 | 157 (about 2×) |
| −2.9 dB vs −4.0 dB | 69 | 123 (1.8×, at 1.1 dB lower S:N) |
| −6.0 dB vs −5.0 dB | nothing delivered | 39 |

1.0.3.3 ran the 50 KB sweep only and its S:N was never measured. By setting, 1.0.3.587 is level with it at WGN 40 and 22
(1,108 and 1,114 against 1,110 and 1,107) and 7 % lower at WGN 17.

### A.3 Against VARA HF and Data2G, legacy path

Their speeds are interpolated (log-linear, same payload size) between their measured points at ARDOP's S:N. Where the
ARDOP S:N is outside what they measured, the cell is "n/a".

| Payload | S:N (dB) | ARDOP 1.0.3.587 | VARA HF | ARDOP / VARA | Data2G | ARDOP / Data2G |
|---|---|---|---|---|---|---|
| 50 KB | 24.3 | 1,108 | 3,230 | 34 % | 5,069 | 22 % |
| 50 KB | 16.4 | 1,114 | 2,462 | 45 % | n/a | n/a |
| 5 KB | 12.1 | 606 | 1,168 | 52 % | 1,784 | 34 % |
| 5 KB | 8.6 | 474 | 897 | 53 % | 1,492 | 32 % |
| 5 KB | 4.5 | 294 | 479 | 61 % | 912 | 32 % |
| 5 KB | 0.2 | 157 | 172 | 91 % | 551 | 28 % |
| 5 KB | −4.2 | 123 | 109 | 113 % | 111 | 111 % |
| 5 KB | −5.0 | 39 | 83 | 47 % | 145 | 27 % |

- **The gap is widest where the others use their fastest modes** (above about 15 dB), and closes toward 0 dB. Their speed
  falls faster with S:N than ARDOP's does. Below about −3 dB all three deliver 100–150 bit/s.
- **Read the last two rows loosely.** VARA HF's and Data2G's points below −3 dB come from a "cliff" series in which each
  modem's own level was lowered. Their modes switch with it, so Data2G's curve is not monotonic there (111 bit/s at −3.6 dB,
  325 at −2.7 dB). The percentages in those rows are indicative only.
- **Payload size matters:** the same modem at the same S:N is slower on 5 KB than on 50 KB (ARDOP at 12 dB: 606 against 967;
  VARA HF at 13.4 dB: 1,274 against 1,898). Compare within a payload size, as the table does.
- **Other differences:** VARA HF ran 5.4 dB below the bench's equal-average-power level (its peaks turned the IONOS level
  red) and was registered at both ends. The Data2G build and drive are in the WGN report. Neither modem's figures were
  tuned for this comparison.
