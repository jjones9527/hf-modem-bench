# ARDOP 1.0.3.587 (development build) on white noise: bench results against VARA HF, Data2G and PACTOR 4

For Phil (ARDOP development). From VA3ZTF's HF modem bench, 4–5 Dec 2026. **Development build, not for publication.**
The full run record is in the bench repository (`docs/results/4b-ardop-1.0.3.587.md`); the other modems' figures are the
published ones in the WGN report (`docs/wgn-report.md`).

> **Correction (5 Dec 2026), after Phil's reading of our logs.** Every session in this report ran in **legacy mode at
> 2000 Hz**, not Burst: `BURST-SELECTION Legacy`, `SESSION BW = 2000 HZ`, the old `ofdm` offer, and no Burst bulk
> frame. Our Winlink Express sent `2000MAX` and so overrode the TNC's own 2400 setting. **Read every figure below as the
> 2000 Hz legacy path.** The flat top speed (about 1,108 bit/s), the comparison with VARA HF and Data2G at good S:N
> and the remarks on S:N changing with frame type describe that path and say nothing about Burst. The report's
> conclusions about progress are withdrawn. What stands is that the legacy path works (291/291 identical) and its
> weak-signal floor. A Burst re-run (Express patch, 2400 Hz, build 588 or current) follows.

## Summary

- **Nothing was corrupted and nothing was lost to the bench.** 291 of 291 delivered attachments were byte-identical.
  Connect takes 4–12 s.
- **It works lower than 1.0.2.9 did.** It delivered at −5.0 dB measured S:N (all three runs at the −5 setting, 4 of 10
  messages each in the 60-minute box) and at −5.9 dB in one run. 1.0.2.9 delivered down to −2.9 dB and nothing at −6.0 dB.
- **It is faster than 1.0.2.9 at every S:N except the very top.** About 2× at 0 to 9 dB, 1.75× at 12 dB (50 KB), and
  slower at the top: 1,108 against 1,259 bit/s at the best point.
- **Against VARA HF and Data2G it is far behind in good conditions and level with VARA at 0 dB and below.** At 24 dB it
  runs at about a third of VARA HF and a fifth of Data2G. At 0 dB it is at about 90 % of VARA HF, and at −4 dB it is level
  with it. Data2G is ahead of it at every point except an unsettled one near −4 dB.
- **Against PACTOR 4 (not measured here; read off N5TW's 2020 chart),** it is at about a fifth to two-fifths of PACTOR 4's
  speed from 24 dB down to 8 dB, and close to it at 0 to 5 dB.

![Net speed against measured S:N](charts/ardop587/net-vs-snr.png)

## What was tested

| | |
|---|---|
| Build | ARDOP_Win "1.0.3.0.587" (called 1.0.3.587 here), sent 3 Dec 2026, no commit hash given. sha256 `804f8882ef5b411e8430d9397e6650e673f7d1519b598dedc563e9991bd525b2` |
| Setup | Two Winlink Express 1.8.6.0 instances on one Windows machine, one IONOS HF channel simulator, audio only. ARDOP's drive (DriveLevel 90 / 75) and every other TNC setting unchanged from 1.0.2.9 and 1.0.3.3. **Express's ARDOP bandwidth was 2000 Hz, so Burst never started (see the correction above)** |
| Channel | White Gaussian noise only, 3 kHz. No fading yet for this build |
| Workload | One-way, station 2 to station 1, ten messages per run: 50 KB at the good-S:N settings, 5 KB below. Three runs per setting, 60-minute time box |
| S:N axis | **Measured at the receiver** for ARDOP's own data frames (3 kHz), not the IONOS setting |
| Speed | Net bit/s: message bytes × 8 over the whole session, connect to disconnect |

Measured S:N depends on which frame type ARDOP picks. The same IONOS setting gave different S:N for different waveforms
(WGN 12: 7.5 or 9.2 dB; WGN −2: −2.0, −5.5 or −5.9 dB), so each point means "this waveform at this S:N".

## ARDOP 1.0.3.587 results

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

## Against ARDOP 1.0.2.9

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

## Against VARA HF 4.9.1 and Data2G 0.5.1, at the same measured S:N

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

## Against PACTOR 4 (extrapolated, not measured on this bench)

We have no PACTOR 4 hardware. The figures are N5TW's, from the SCS DR-7800 TNC in *A comparison of Winlink digital mode
performance… Take Three* (Nov 2020), read off his chart for white noise (±10 %, bytes per minute × 0.133):

| IONOS setting (dB) | 30 | 25 | 20 | 15 | 10 | 5 | 0 |
|---|---|---|---|---|---|---|---|
| PACTOR 4 (bit/s) | 5,370 | 5,370 | 5,370 | 3,240 | 2,110 | 530 | 130 |

His paper stops at 0 dB. Against ARDOP 1.0.3.587 (interpolated at its measured S:N):

| S:N (dB) | ARDOP 1.0.3.587 | PACTOR 4 (N5TW) | ARDOP / PACTOR 4 |
|---|---|---|---|
| 24.3 | 1,108 | 5,373 | 21 % |
| 16.4 | 1,114 | 3,733 | 30 % |
| 12.1 (5 KB) | 606 | 2,524 | 24 % |
| 8.6 (5 KB) | 474 | 1,434 | 33 % |
| 4.5 (5 KB) | 294 | 464 | 63 % |
| 0.2 (5 KB) | 157 | 142 | about equal |

What limits this comparison:
- **Different axes.** His S:N is the IONOS setting. Ours is measured at the receiver. For ARDOP the two differ by about 16 dB at WGN 40 (24.3 dB
  measured) and by 2–6 dB below that, so a comparison by setting would give lower ARDOP ratios (about 21 % at setting 22, 24 %
  at setting 17).
- **Different workload and hardware.** He used about 120 KB transfers for the fast modes, two SCS TNCs and sound cards
  with isolation transformers. Fast modes run faster on larger transfers, and our 50 KB runs sit below that.
- **One run per point, as far as the paper says.** There is no spread on his chart.
- **Take Two (July 2020) of the same paper has different PACTOR 4 numbers** because the simulator was revised; Take Three
  is the one used here.
- **Context for ARDOP:** N5TW's own ARDOP 2000 figures are about 1,360 bit/s at 30 dB and 170–330 bit/s at 10–15 dB. On a
  different bench and an unknown build, 1.0.3.587 reads about 2 to 4 times higher at 10–15 dB.

## Things the data suggests looking at

These are observations, not diagnoses.

1. **The top speed is flat.** From 16 to 24 dB it sits at about 1,110 bit/s, below the 1,259 bit/s of 1.0.2.9's 16QAM.2000.
   Per-message speeds are 1,200–1,300 bit/s, so about 10 % of the session is connect and handover. At 5 KB the gap to the
   per-message rate is larger.
2. **Two sessions failed at about −2 dB setting** (5 KB sweep run 0016 after 2 messages, crest run 0007 after none, both at
   about −6 dB measured), with the remaining messages stalled when the ARQ session gave out. Both stations' debug logs are
   available.
3. **Run 0002 (WGN 40, 50 KB) hit the 60-minute box at 9 of 10 messages** while its neighbours at the same setting
   finished. It is the only top-end run that did; the net rates at this setting range from 841 to 1,159 bit/s.
4. **Frame choice at the same setting changes the S:N by up to 4 dB** (above). One run sent 4FSK and measured −2.0 dB; the two
   runs with other waveforms (PAPR 6.3–6.9 dB) measured −5.5 and −5.9 dB at the same IONOS setting. The curve above is the speed each waveform gives at the S:N
   it measures.

## Limits of this comparison

- **White noise only.** Fading (MPG, MPM, MPP) has not been run for this build. VARA HF and Data2G are done on fading.
- **Audio only.** No transmitter or receiver is in the loop, so ALC, linearity and AGC effects are not exercised. Dense
  constellations such as 16QAM are the most sensitive to them.
- **One-way workload, one payload type** (incompressible text attachments), so no effect of Winlink's compression.
- **Single bench, single machine.** Both Winlink instances share one Windows PC and one simulator.
- **Development build.** The commit it was built from is unknown, so a later build may behave differently.

## Where the data is

Run sheets, per-run results and measured S:N are in `runs/*ardop587*` and the stage file `docs/results/4b-ardop-1.0.3.587.md`
of the bench repository; the chart and the matched-S:N table are generated by `scripts/ardop587_report_chart.py`.
Station debug logs for any run above are available on request.
