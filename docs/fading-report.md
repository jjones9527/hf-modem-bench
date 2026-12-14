# HF modems for Winlink on fading channels: report

**Data2G, ARDOP (two builds), VARA HF, Mercury and ULTRA through MPG, MPM and MPP on one bench, 21 November – 13 December 2026**

This report gives the fading-channel results of hf-modem-bench, how they were measured and how far they
can be trusted. Its purpose is to help Winlink users choose a modem. It follows the white-noise report
([wgn-report.md](wgn-report.md)), which explains the bench, the levels and the measured S:N in full; this
report repeats only what a reader needs here. The day-by-day record, with every fault, is in
[results/7-fading.md](results/7-fading.md).

**Scope.** Five modems, six builds, have been tested on fading so far: **Data2G 0.5.1, ARDOP 1.0.3.587 (Burst), ARDOP 1.9.0.594 (Burst), VARA HF 4.9.1,
Mercury development build 19947164 and ULTRA 0.6.4.5 (development build, run through the bench relay)**, each with 42 runs of 10 messages except
**ARDOP 1.9.0.594, which has 18 runs: 50 KB at settings 30, 25 and 20 only, with no 5 KB campaign** (it was run for the 50 KB comparison with 587 only). ARDOP 587 and 594 are two builds of the same modem. **Aether HF 0.2.0-beta.159 and
ARDOP 1.0.2.9 are still to run**; this report will be updated when they are. ARDOP 1.0.3.587, ARDOP 1.9.0.594, Mercury 19947164 and ULTRA 0.6.4.5 are
**development builds**, not releases. Results apply to the versions named.

## Contents

1. Summary
2. How the tests were done
3. Results compared
4. Against PACTOR 4 (N5TW's figures, not measured on this bench)
5. Results by modem
6. Fairness and limitations
7. Data and reproducibility

## 1. Summary

- **Five of six builds delivered every message they reached.** VARA HF 420 of 420, Data2G 420 of 420, ARDOP 1.0.3.587 420 of 420, ARDOP 1.9.0.594 180 of 180 (50 KB only), all attachments
  identical to what was sent. Mercury 349 of 350 of the messages that its 60-minute time box let it reach, none corrupted.
  None of these five failed to connect on any of the three channels, down to a measured S:N of about -3 dB (Mercury had one run recorded `dnc`, by a false freeze alert, section 5).
- **ULTRA 0.6.4.5 (development build, relay) did not: 188 of 420 delivered, all identical.** MPG 90 and MPM 84 of 140, **MPP 14 of 140: nothing at 50 KB on MPP**
  (measured 12.9-21.1 dB) and nothing on any channel at the 5 and 0 dB settings (measured -4.9 to 1.3 dB). It connected every time; in the failing runs the link then dropped before the first message (or batch) was complete, apart from two partial runs of 4 of 10.
- **Speed is where they differ.** At about 22-24 dB measured S:N (net bit/s over the whole session, median of two runs):
  **Data2G 4.2-4.3 kbit/s, ARDOP 1.9.0.594 Burst 4.1-4.3 (at 22 dB measured; 50 KB only), ARDOP 1.0.3.587 Burst 3.4-3.5, VARA HF 1.4-1.8, Mercury 0.7-0.8.** At about 11-14 dB: Data2G 1.3-1.6,
  ARDOP 587 1.1-1.4 (594 was not run at 5 KB), VARA HF 0.8, Mercury 0.4 (Mercury's measured S:N is lower at the same setting). At the 0 dB setting
  (measured -3 to +2.4 dB): Data2G 290-350, ARDOP 170-190, VARA HF 110-135, Mercury 40-55 bit/s.
- **Like for like (the same measured S:N), ARDOP 587 Burst and Data2G are level from 2 to 19 dB, within about 10 %.** 587 is ahead by
  15-35 % near 15 dB and behind by 15-20 % near 22 dB, where its speed levelled off at about 3.4-3.5 kbit/s and Data2G's is still
  rising. **ARDOP 594 is about 20-25 % faster than 587 at about 22 dB and level with Data2G there (0.99-1.04 times)**, ahead of Data2G by about 10-15 % at 19 dB and by 30-50 % near 15 dB
  (partly a payload boundary, section 3); it has no points below 15 dB. ARDOP (either build) is **about 2-3 times VARA HF** and **2-6 times Mercury** at the same measured S:N, and Data2G more than VARA HF and Mercury.
- **The fading type barely matters to any of them at the average S:N that fading channels give.** MPG, MPM and MPP are within
  run-to-run spread of each other for Data2G, both ARDOP builds and Mercury at almost every point. **VARA HF is the exception on MPP at high S:N**: it
  loses 15-25 % at 20-30 dB setting (1,382 against 1,806 bit/s at 30 dB), and is level with MPG and MPM from 15 dB down.
- **Fading costs speed against white noise, by modem** (at the same measured S:N, roughly; section 3). At IONOS settings 30-25 Data2G keeps about 80-90 % of its
  white-noise speed, Mercury 55-70 %, ARDOP Burst 65-70 % (587; 594 about 65-72 % at 22 dB against its own floor check) and VARA HF 40-55 % (MPP the lowest); from setting 10 down Data2G keeps 55-70 %, ARDOP 55-75 %, VARA HF 40-60 % and Mercury 35-50 %.
  These are approximate (white-noise speeds are interpolated, and payload sizes differ).
- **ULTRA, where it works, is behind Data2G and ARDOP Burst** at the same measured S:N: about 1.9-2.0 kbit/s at 18 dB on MPG and 1.5 at 20 dB on MPM (50 KB); 0.4-1.0 times Data2G and
  0.4-0.9 times ARDOP at 12-20 dB, 0.95-1.65 times VARA HF and about 2-2.5 times Mercury (section 3). MPG is about 30 % faster than MPM for it at the same S:N.
- **Hardware PACTOR 4, by IONOS setting and from N5TW's 2020 chart, is ahead of every software modem at 30 dB and at 15 dB (ARDOP 594 was not run at 15), level with Data2G and ARDOP 594 at 20 dB, level with Data2G
  at 25 dB with ARDOP 594 ahead of it on MPP, and behind Data2G at 10 and 5 dB** (section 4). It is a labelled reference, not a measurement.

![Net speed against measured S:N, one panel per channel](charts/fading/net-vs-snr-by-channel.png)

## 2. How the tests were done

**Bench.** As in the white-noise report: two Winlink Express stations on one Windows machine, peer to peer, audio only through one
IONOS HF channel simulator at 3 kHz bandwidth. Data flows one way, station 2 to station 1.
**Channels.** N5TW's sweep plus MPM: **MPG (good), MPM (moderate) and MPP (poor), 2 paths**, at IONOS S:N settings of **30, 25, 20, 15, 10, 5 and 0 dB**,
two runs per setting, so **42 runs per modem**. Each run queues 10 messages, each with one attachment: **50 KB at settings 30-20, 5 KB at 15-0**
(the white-noise stage's payload split, and the same sets for every modem). Each run has a **60-minute time box**: when it expires the session is ended and what
was delivered counts. Runs ran in random order within each campaign.

**Setting the channel.** On IONOS firmware 2.03 a channel-type command over USB changed only the display and the S:N, not the fading, which cost a first,
invalid attempt (20-21 November; the 15 runs were white noise and were discarded). So **VARA HF, Data2G and Mercury were run with the channel set by the knob**, runs
grouped by channel, with the operator turning it at each change. **The IONOS was flashed to firmware 2.06 on 6 December, where USB channel selection works,
and ARDOP (587 and 594) was run with the channel set over USB**, all three channels in one campaign. A **tone check** came before every group: a steady 1,500 Hz tone through the
channel, measured in 50 ms blocks. White noise gives a spread (10-90 %) of about 0 dB; the fading channels 8-16 dB:

| Channel | VARA HF (knob) | Mercury (knob) | ARDOP 587, 7 Dec (USB, firmware 2.06) | ARDOP 594, 10 Dec (USB, firmware 2.06) |
|---|---|---|---|---|
| MPG | 6-13 dB, 0.16-0.32 crossings/s | 8.0-12.4 dB | 11.4 dB, 0.32/s | 14.4 dB, 0.42/s |
| MPM | 11-12 dB, 0.8-0.95/s | 15.3 dB, 0.63/s | 13.8 dB, 0.74/s | 13.1 dB, 0.74/s |
| MPP | 15.8 dB, 1.37/s | 16.2 dB, 1.58/s | 13.4 dB, 1.74/s | 10.4 dB, 1.74/s |

ULTRA's tone check, 9 Dec (USB, firmware 2.06, before its campaigns): MPG 16.1 dB, 0.16/s; MPM 14.4 dB, 0.58/s; MPP 15.3 dB, 1.58/s.

Data2G was checked the same way before each group (its numbers are in the stage file). The channels are those of the same IONOS profiles in both
firmware versions, and the tone checks agree to within the spread of a single 20-second measurement of a slow fade.

**Measured S:N.** As in the white-noise report, **the x-axis is the S:N of each modem's own data frames at the receiver**, not the IONOS setting
(per run, from the sender's transmit log and station 1's recording, `scripts/txlog_snr.py`). The two differ by a modem's drive level: at setting 30 the measured S:N is
5-12 dB lower (ULTRA's the most), and at setting 0 it is between 5 dB lower and 2.4 dB higher. **The modems' drive levels were set to keep the IONOS input level under its
1,200 mV p-p limit on the worst fading channel, and differ**, which is why measured S:N is the fair axis:

| Modem | Drive / level setting | IONOS input level |
|---|---|---|
| Data2G 0.5.1 | `output_volume` -5.0 (at -1.0 and -3.0 the level passed 1,200 mV p-p at MPG, S:N 0; the first group was discarded and rerun) | under 1,000-1,100 mV p-p by eye |
| VARA HF 4.9.1 | ALC drive -3 | by eye, within limits |
| Mercury 19947164 | `tx_gain_db` -7.5 (station 1), -8.0 (station 2) | under 500-1,000 mV p-p by eye |
| ARDOP 1.0.3.587 Burst | Drive Level 80, set in Winlink Express's `RMS Express.ini` (the TNC ini does not hold) | **650-867 mV p-p, logged once a second** |
| ARDOP 1.9.0.594 Burst (dev build) | Drive Level 80, as for 587 | **580-771 mV p-p, logged once a second** (per-run peaks) |
| ULTRA 0.6.4.5 (dev build) | `--tx-drive` 0.22 (0.35 in the white-noise stage: it peaked 1,343 mV p-p on MPM at S:N 0 in the level check; at 0.22, 855 on MPP) | **694-899 mV p-p, logged once a second** |

For ARDOP (both builds) and ULTRA the IONOS level was **logged over USB** (firmware 2.06 `STATUS`, `INPUT_MVPP`, the same as the front-panel meter): no run went near the limit; the highest peak
was 867 mV p-p (MPG, S:N 0) for ARDOP 587, 771 for ARDOP 594 (580-771 over its 18 runs) and 899 (MPM, setting 10) for ULTRA, and ARDOP 587's peaks grow as S:N falls. The three earlier modems were watched by eye on the IONOS.

**Relay.** VARA-protocol modems (VARA HF, Data2G, ULTRA) ran with the bench relay, which holds Winlink Express's 5-minute P2P timer from disconnecting and
drops VARA's BUSY reports; Mercury's relay only logged. ARDOP (both builds) ran without a relay. Label VARA HF, Data2G and ULTRA results accordingly. ULTRA also ran one-way from station 2 under the callsign VE3XZQ, because it rejects a call from its own callsign.

**What "net" means.** Net bit/s is the message bytes delivered times 8, over the whole session from connect to disconnect: it includes connect time,
retries and every mode change, which is what a user waits for. (Per-message rates, in the stage file, are higher.)
For Mercury's 50 KB runs the 60-minute box ended 17 of 18 runs before all ten messages were delivered; their net bit/s is what 60 minutes delivered.

## 3. Results compared

Net speed against measured S:N, with the two runs at each setting as dots and the median joined. Filled markers are the 50 KB runs, open markers the 5 KB runs:

![Net speed against measured S:N, one panel per channel](charts/fading/net-vs-snr-by-channel.png)

**MPG (good)**: net bit/s, median of two runs, with the median measured S:N in brackets.

| IONOS setting | Payload | Data2G | ARDOP 587 Burst | ARDOP 594 Burst | VARA HF | Mercury | ULTRA 0.6.4.5 (relay) |
|---|---|---|---|---|---|---|---|
| 30 | 50KB | 4,282 (23.4 dB) | 3,454 (21.9 dB) | 4,297 (22.1 dB) | 1,806 (23.4 dB) | 838 (22.6 dB) | 1,920 (18.4 dB) |
| 25 | 50KB | 3,966 (20.5 dB) | 3,405 (18.7 dB) | 3,975 (19.0 dB) | 1,622 (20.5 dB) | 792 (19.1 dB) | 1,570 (15.9 dB) |
| 20 | 50KB | 2,945 (17.5 dB) | 2,511 (15.2 dB) | 2,933 (15.4 dB) | 1,396 (16.6 dB) | 723 (14.8 dB) | 1,198 (12.2 dB) |
| 15 | 5KB | 1,261 (13.3 dB) | 1,115 (11.2 dB) | not run | 796 (12.9 dB) | 387 (7.9 dB) | 445 (7.5 dB) |
| 10 | 5KB | 1,079 (9.9 dB) | 796 (6.1 dB) | not run | 478 (9.0 dB) | 182 (3.4 dB) | 148 (3.3 dB), 1 of 2 runs |
| 5 | 5KB | 569 (4.5 dB) | 379 (1.8 dB) | not run | 209 (5.3 dB) | 104 (-0.1 dB) | none delivered |
| 0 | 5KB | 286 (-0.7 dB) | 171 (-2.7 dB) | not run | 113 (1.6 dB) | 42 (-2.6 dB) | none delivered |

**MPM (moderate)**: net bit/s, median of two runs, with the median measured S:N in brackets.

| IONOS setting | Payload | Data2G | ARDOP 587 Burst | ARDOP 594 Burst | VARA HF | Mercury | ULTRA 0.6.4.5 (relay) |
|---|---|---|---|---|---|---|---|
| 30 | 50KB | 4,347 (24.4 dB) | 3,373 (22.4 dB) | 4,245 (22.0 dB) | 1,689 (24.3 dB) | 723 (22.6 dB) | 1,493 (20.2 dB) |
| 25 | 50KB | 4,285 (20.6 dB) | 3,464 (18.9 dB) | 3,973 (18.9 dB) | 1,637 (21.4 dB) | 745 (19.5 dB) | 1,409 (17.0 dB) |
| 20 | 50KB | 3,250 (17.6 dB) | 2,405 (15.4 dB) | 2,800 (15.5 dB) | 1,411 (17.4 dB) | 606 (15.2 dB) | 1,101 (12.7 dB) |
| 15 | 5KB | 1,416 (13.7 dB) | 1,316 (11.4 dB) | not run | 772 (13.2 dB) | 361 (8.7 dB) | 213 (8.4 dB) |
| 10 | 5KB | 1,059 (10.2 dB) | 810 (6.6 dB) | not run | 504 (9.1 dB) | 159 (3.1 dB) | none complete (4/10 once) |
| 5 | 5KB | 572 (5.6 dB) | 387 (2.2 dB) | not run | 239 (5.6 dB) | 114 (0.6 dB) | none delivered |
| 0 | 5KB | 312 (-0.2 dB) | 188 (-2.6 dB) | not run | 128 (2.4 dB) | 47 (-2.2 dB) | none delivered |

**MPP (poor)**: net bit/s, median of two runs, with the median measured S:N in brackets.

| IONOS setting | Payload | Data2G | ARDOP 587 Burst | ARDOP 594 Burst | VARA HF | Mercury | ULTRA 0.6.4.5 (relay) |
|---|---|---|---|---|---|---|---|
| 30 | 50KB | 4,236 (23.7 dB) | 3,446 (22.2 dB) | 4,115 (22.3 dB) | 1,382 (24.6 dB) | 744 (22.5 dB) | none delivered |
| 25 | 50KB | 3,875 (20.8 dB) | 3,470 (19.1 dB) | 3,989 (18.9 dB) | 1,346 (21.5 dB) | 698 (19.5 dB) | none delivered |
| 20 | 50KB | 3,221 (17.8 dB) | 2,291 (15.4 dB) | 2,655 (15.5 dB) | 1,259 (17.5 dB) | 558 (14.4 dB) | none delivered |
| 15 | 5KB | 1,567 (14.3 dB) | 1,359 (11.0 dB) | not run | 773 (13.0 dB) | 370 (8.4 dB) | 119 (no S:N), 1 of 2 runs |
| 10 | 5KB | 1,148 (10.2 dB) | 766 (6.7 dB) | not run | 575 (9.1 dB) | 167 (3.3 dB) | none delivered |
| 5 | 5KB | 616 (5.3 dB) | 472 (2.2 dB) | not run | 233 (5.9 dB) | 127 (1.1 dB) | none delivered |
| 0 | 5KB | 353 (0.3 dB) | 189 (-2.5 dB) | not run | 136 (no S:N) | 56 (-2.1 dB) | none delivered |


The tables repeat the chart's data. Medians are of two runs; the 50 KB rows are the first three. **ARDOP 594 was run at 50 KB only (settings 30, 25 and 20)**: its 5 KB rows are "not run", not failures. Mercury's 50 KB figures step by about 93 bit/s per message, because the time box
ends the run: read differences of one message as noise. VARA HF's MPP 5 KB runs at settings 5 and 0 have no measured S:N for four runs (a recorder gap), so the 0 dB MPP
figure is by setting only. **The four runs were repeated on 13 Dec** (`fade-vara-mpp-5k-rerun`, 11.8 / 4.5 / 0.4 dB measured at settings 15 / 5 / 0 on MPP); that re-run is at a different level and is **not pooled with these runs** (section 5, VARA HF). **ULTRA's cells are medians of the runs that delivered**: "none delivered" means both runs ended `dnc` with nothing (or a partial) received; "1 of 2 runs" means the other run did not complete. ULTRA's MPP 15 figure is one run (119 bit/s) with no measured S:N (the recorder had stopped), beside a second run that delivered 4 of 10.

### Does the fading type matter?

![Net speed for MPG, MPM and MPP, one panel per modem](charts/fading/channel-effect-by-modem.png)

- **Data2G, ARDOP and Mercury hardly notice the channel.** At the same measured S:N, MPG, MPM and MPP are within run-to-run spread: at about 22 dB 4.2-4.3
  kbit/s for Data2G, 3.4-3.5 for ARDOP 587 and 4.1-4.3 for ARDOP 594 on all three (594 at 15 dB: MPP 2,655 against MPG 2,933, about 9 % lower, one pair of runs each). In places MPP is slightly ahead at low S:N (ARDOP at 5 dB: 472 against 379-387; Data2G at 5 dB: 616
  against 569-572).
- **VARA HF is the only modem that loses on the poor channel**, and only at high S:N: at settings 30-20, MPP is 15-25 % under MPG and MPM
  (1,382 against 1,689-1,806 at 30). From 15 dB down all three are level, and at 10 dB and 0 dB MPP is slightly ahead.
- **ULTRA is the exception**: it is about 30 % faster on MPG than on MPM at the same measured S:N at 50 KB (1,920 bit/s at 18.4 dB against about 1,450 interpolated), about twice as fast at 7.5-8.4 dB (445 against 213), and **delivered nothing on MPP at 50 KB** (0 of 60 messages at 12.9-21.1 dB measured) and only 14 of 80 at 5 KB. Its failure is not a plain S:N floor: the same S:N delivered on MPG and MPM.
- **The measured S:N of the three channels agrees within about 1 dB at each setting** for the other four modems (ULTRA's differ by up to 3 dB at 50 KB, MPG lowest), so the comparison across channels stands on measured S:N. (ARDOP 594's agree within 0.5 dB at each setting.)

### Share of the fastest modem

![Share of the fastest modem at each IONOS setting](charts/fading/share-of-fastest.png)

By IONOS setting, **Data2G is the fastest at every setting and channel except three 50 KB cells where ARDOP 594 is level with it or just ahead** (MPG 30: 4,297 against 4,282; MPG 25: 3,975 against 3,966; MPP 25: 3,989 against 3,875, 3 % ahead), ARDOP 594 82-100 % of the fastest at 50 KB, ARDOP 587 Burst about 54-93 %, VARA HF about 30-60 %, Mercury about 15-30 % and ULTRA about 40-45 % at 50 KB on MPG, 33-34 % on MPM and 0 on MPP, and 5-35 % at 5 KB where it delivered at all. **This chart is by setting, which flatters Data2G**:
its lower drive puts its measured S:N 2-4 dB higher than ARDOP's at the same setting. At the same measured S:N Data2G and ARDOP 587 are level, and ARDOP 594 is level to ahead (next).

### Like for like: the same measured S:N

ARDOP Burst's net bit/s over each other modem's, interpolated log-linearly between that modem's own measured points at ARDOP's measured S:N (no extrapolation; the range over
MPG, MPM and MPP; `charts/fading/points.csv`). 587 first, then 594 (50 KB only, so only the top three rows):

| ARDOP 587 measured S:N (about) | 587 / Data2G | 587 / VARA HF | 587 / Mercury |
|---|---|---|---|
| 22 dB | 0.78-0.85 | 2.0-2.5 | 4.2-4.7 |
| 19 dB | 0.94-1.03 | 2.3-2.7 | 4.3-5.1 |
| 15 dB | 1.16-1.37 | 2.3 | 3.5-3.9 |
| 11 dB | 0.98-1.12 | 1.8-2.1 | 2.1-3.1 |
| 6.5 dB | 1.04-1.23 | 2.6-3.2 | 2.7-3.0 |
| 2 dB | 0.95-1.09 | 3.3 (MPG only) | 2.7-3.3 |

| ARDOP 594 measured S:N (about) | 594 / Data2G | 594 / VARA HF | 594 / Mercury |
|---|---|---|---|
| 22 dB | 0.99-1.04 | 2.5-3.0 | 5.2-5.8 |
| 19 dB | 1.08-1.17 | 2.6-3.1 | 5.0-5.9 |
| 15.5 dB | 1.32-1.53 | 2.5-2.6 | 4.0-4.5 |

ARDOP 587 Burst is **level with Data2G, within about 10 %, from 2 to 19 dB, ahead by 15-35 % near 15 dB, and behind by 15-20 % only near 22 dB**. Below about -2.5 dB no other
modem was measured, so ARDOP's 165-200 bit/s at -2.7 dB has no comparison. The 15 dB advantage is partly the payload boundary: Data2G's two nearest points are a 50 KB run at 17.5 dB and a 5 KB run at 13.3 dB, and the interpolation between them is
lower than a single payload would give, while ARDOP has a 50 KB point at 15.2 dB. Treat the 15 dB row as 'level or ahead', not as a 35 % lead. The same caveat applies to the 594 row at 15.5 dB (30-50 %): its two 50 KB points at 15.4-15.5 dB meet the same interpolated Data2G figure. At 22 dB, where Data2G also has 50 KB points, **ARDOP 594 is level with Data2G (within 4 %)** and about 20-25 % above 587 (4,025-4,426 against 3,237-3,510 bit/s at 21.4-22.5 dB).

**ULTRA 0.6.4.5 against the others at the same measured S:N** (ULTRA's net over each other modem's, the same interpolation, no extrapolation; ULTRA's median points, MPG and MPM only because MPP delivered nothing at 50 KB):

| ULTRA measured S:N (channel) | ULTRA net bit/s | ULTRA / Data2G | ULTRA / ARDOP | ULTRA / VARA HF | ULTRA / Mercury |
|---|---|---|---|---|---|
| 18.4 dB (MPG) | 1,920 | 0.59 | 0.58 | 1.28 | 2.46 |
| 12.2 dB (MPG) | 1,198 | 1.00 | 0.86 | 1.65 | 2.09 |
| 7.5 dB (MPG, 5 KB) | 445 | 0.55 | 0.51 | 1.31 | 1.23 |
| 20.2 dB (MPM) | 1,493 | 0.36 | 0.44 | 0.95 | 2.02 |
| 12.7 dB (MPM) | 1,101 | 0.85 | 0.69 | 1.51 | 2.22 |
| 8.4 dB (MPM, 5 KB) | 213 | 0.26 | 0.22 | 0.49 | 0.62 |

At 12-20 dB ULTRA is about 0.4-1.0 times Data2G, 0.4-0.9 times ARDOP Burst, 0.95-1.65 times VARA HF and 2-2.5 times Mercury; at 8 dB on MPM it is behind all four. It reaches that speed only on MPG and MPM and delivered reliably only down to about 7-8 dB measured (one of two runs delivered at 3.3 dB on MPG, one partial at 4.1 dB on MPM), where the other four modems delivered 100 % down to about -3 dB. The 5 KB points are low partly because of fixed session cost.

### What fading costs

Net speed on fading at a given measured S:N, as a share of the same modem's white-noise speed at the same measured S:N (white-noise results from the white-noise report,
interpolated; ranges over the three channels; approximate, because the white-noise and fading runs use different payload sizes at some points):

| Modem | Setting 30-25 | 20 | 15-10 | 5-0 |
|---|---|---|---|---|
| Data2G | 0.80-0.90 | 0.76-0.83 | 0.63-0.81 | 0.56-0.63 |
| ARDOP 587 Burst | 0.66-0.72 | 0.94-1.06 (see below) | 0.66-0.82 | 0.56-0.71 |
| VARA HF | 0.42-0.57 | 0.46-0.56 | 0.50-0.65 | 0.37-0.45 |
| Mercury | 0.56-0.70 | 0.42-0.55 | 0.42-0.59 | 0.33-0.48 |

Fading takes about **10-20 % from Data2G at settings 30-25, about 30 % from ARDOP 587 Burst, 45-60 % from VARA HF and 30-45 % from Mercury**, and from setting 10 down every modem keeps only
roughly 35-75 % of its white-noise speed. **ARDOP's setting-20 figure is not trustworthy**: at its measured 15 dB the white-noise curve has only a few points, and the ARDOP white-noise 50 KB and 5 KB points sit either side of it.

**ARDOP 594** has no white-noise sweep of its own. Its only white-noise data is the floor check below (50 KB, 60 of 60 delivered): 5,990 and 6,315 bit/s at 22.4 dB measured (setting 35). Against that, its fading speed at about 22 dB (4,025-4,426) is about **65-72 %** of the white-noise speed, the same share as 587's. This is one white-noise point at one drive level, not a curve.

## 4. Against PACTOR 4 (N5TW's figures, not measured on this bench)

We have no PACTOR 4 hardware. N5TW's 2020 IONOS study (*Take Three*) tested the SCS DR-7800 on the same simulator, with **the IONOS setting as the x-axis, one run per point, 120 KB transfers**, and published his numbers in a workbook with the IONOS firmware (MPG and MPP, 2 paths; the figures below are from it, bytes per minute × 8/60). Put by IONOS setting (our modems' measured S:N is 3-7 dB under the setting at the top, so this is the friendliest reading for PACTOR 4 and the least for us), net kbit/s:

| IONOS setting | PACTOR 4 MPG | Data2G MPG | ARDOP 587 MPG | ARDOP 594 MPG | VARA HF MPG | PACTOR 4 MPP | Data2G MPP | ARDOP 587 MPP | ARDOP 594 MPP | VARA HF MPP |
|---|---|---|---|---|---|---|---|---|---|---|
| 30 | 5.0 | 4.3 | 3.5 | 4.3 | 1.8 | 4.6 | 4.2 | 3.4 | 4.1 | 1.4 |
| 25 | 3.8 | 4.0 | 3.4 | 4.0 | 1.6 | 3.2 | 3.9 | 3.5 | 4.0 | 1.3 |
| 20 | 2.9 | 2.9 | 2.5 | 2.9 | 1.4 | 2.9 | 3.2 | 2.3 | 2.7 | 1.3 |
| 15 | 2.1 | 1.3 | 1.1 | not run | 0.8 | 2.0 | 1.6 | 1.4 | not run | 0.8 |
| 10 | 1.0 | 1.1 | 0.8 | not run | 0.5 | 1.4 | 1.1 | 0.8 | not run | 0.6 |
| 5 | 0.3 | 0.6 | 0.4 | not run | 0.2 | 0.4 | 0.6 | 0.5 | not run | 0.2 |
| 0 | 0.18 | 0.29 | 0.17 | not run | 0.11 | 0.15 | 0.35 | 0.19 | not run | 0.14 |

By setting, PACTOR 4 is ahead of Data2G at 30 dB and at 15 dB, level with it at 20 dB (and at 25 dB on MPG; Data2G is ahead on MPP), and **behind Data2G at 10 dB on MPG and at 5 and 0 dB on both channels**. Against ARDOP 587 Burst it
is ahead at settings 30 to 10 dB except MPP at 25 dB, behind it at 5 dB and on MPP at 0 dB, and level with it on MPG at 0 dB. **Against ARDOP 594** (50 KB, settings 30-20 only): PACTOR 4 is ahead at 30 dB (5.0 against 4.3 on MPG, 4.6 against 4.1 on MPP), level at 20 dB on MPG (2.9 and 2.9; on MPP 2.9 against 2.7), and behind it at 25 dB (3.8 against 4.0 on MPG, 3.2 against 4.0 on MPP). The figures cannot be placed on the measured-S:N axis, so **no like-for-like claim is made**. N5TW's
VARA HF figures at settings 20 and below agree with ours to about 20 % (the N5TW comparison in the stage file).

## 5. Results by modem

### Data2G 0.5.1

Fastest on fading by setting (ARDOP 594 is level with it at 22 dB measured), and level with ARDOP 587 Burst at the same measured S:N. 420 of 420 delivered, all identical, connect 4-5 s. About 4.2-4.4 kbit/s at 23-24 dB on all three
channels, 2.9-3.3 at 17-18 dB, 1.1-1.6 at 10-14 dB, 570-620 at about 5 dB and 270-350 at about 0 dB. It loses the least to fading (10-20 % against white noise at high S:N) and does not mind MPP
at all (at 0 dB it is slightly faster on MPP, 353 against 286 on MPG). It needed `output_volume` -5.0: at -1.0 and -3.0 the IONOS level passed 1,200 mV p-p at MPG, S:N 0, so
the first MPG group was stopped and redone. Relay.

### ARDOP 1.0.3.587, Burst at 2400 Hz (development build)

Second on fading by speed, with **420 of 420 delivered at about 3.4 kbit/s**. All 42 runs completed (180/180 at 50 KB, 240/240 at 5 KB, all identical), none reached the time box
(longest run 36 min), no failed connections. A plateau of about 3.4-3.5 kbit/s at 19-22 dB (the Burst ceiling on white noise was about 5.5 kbit/s at 28.5 dB, so fading costs about a third there), 2.3-2.6 at
15 dB, 0.8 at 6-7 dB, 380-470 at 2 dB and 165-200 at -2.7 dB. **Burst only runs at ARQ bandwidth 2400 Hz**; the 4-5 December legacy (2000 Hz) path was far slower
(about 1.1 kbit/s at 24 dB) and was not tested on fading. Winlink Express sets the drive (80, here): the TNC ini setting did not apply. No relay. Development build 1.0.3.587, not published.

### ARDOP 1.9.0.594, Burst at 2400 Hz (development build)

Phil's development build, run at his request after the 587 fading data, with Winlink Express 1.8.6.6 (its menu names the session type "Ardop HF P2P"). Campaign `fade-ardop594-50k`, 10-11 Dec (about 5.5 hours of runs, UTC): Burst at 2400 Hz, Drive Level 80 in `RMS Express.ini` (unchanged from 587), no relay, channel set over USB on firmware 2.06, one campaign in random order, 60-minute time box. Tone check 10 Dec: MPG 14.4 dB, 0.42 crossings/s; MPM 13.1 dB, 0.74/s; MPP 10.4 dB, 1.74/s.

**180 of 180 delivered, all attachments identical.** All 18 runs completed (longest 1,275 s, no time box, no `dnc`), connect 4-15 s, every run has a measured S:N, IONOS input peaks 580-771 mV p-p. **50 KB only: settings 30, 25 and 20 on each channel, two runs each. There is no 5 KB fading campaign for 594**, because the 50 KB rerun is what Phil asked for, so nothing is known here about 594 below about 15 dB on fading.

| Setting | MPG measured S:N / net bit/s | MPM | MPP |
|---|---|---|---|
| 30 | 22.5 / 4,426 and 21.6 / 4,169 | 22.0 / 4,352 and 21.9 / 4,138 | 22.4 / 4,025 and 22.1 / 4,205 |
| 25 | 19.1 / 4,073 and 18.8 / 3,877 | 18.9 / 3,977 and 19.0 / 3,968 | 18.7 / 4,128 and 19.0 / 3,850 |
| 20 | 15.6 / 2,930 and 15.2 / 2,935 | 15.5 / 2,834 and 15.6 / 2,767 | 15.5 / 2,645 and 15.5 / 2,664 |

Against 587 on the same bench at the same drive: **about 20-25 % faster at about 22 dB** (4,025-4,426 against 3,237-3,510 at 21.4-22.5 dB), 3,850-4,128 against 3,403-3,506 at 19 dB and 2,645-2,935 against 2,259-2,643 at 15 dB. It is level with Data2G at 22 dB and does not mind the channel at 22 and 19 dB (within about 10 %; MPP about 9 % lower at 15 dB).

**WGN floor check (not fading).** A separate white-noise run (`floor-ardop594`: settings 40, 35, 30, two runs each, 50 KB x 10, 60 of 60 delivered, all identical) shows measured S:N flattening near 23.5 dB at drive 80: 23.5 dB at setting 40, 22.4 at 35, 20.3 at 30. Each 5-point step in the setting buys less than 5 dB at the receiver, so this is a bench receive-path floor, not a modem limit. The 6 Dec 587 sweep reached 28.5 dB at setting 40 at a higher effective drive; why the two differ was not tested, and that the signal level at the receiver sets the floor is an inference only. These 60 messages are not counted in the fading totals.

Phil plans to release 594 publicly; the "development build, not published" label here should change when it is released. Until then it applies.

### VARA HF 4.9.1

420 of 420 delivered, all identical, connect 8 s in every run. 1.4-1.8 kbit/s at 23-25 dB, 0.8 at 13 dB, 0.5 at 9 dB, 0.2 at 5 dB, 0.1 at 2 dB.
Speed depends on the **average S:N rather than the channel**, except MPP at high S:N (15-25 % lower at settings 30-20). It loses 45-55 % to fading at 17-25 dB. Compared with N5TW's 2020 VARA HF
figures by setting, ours is within about 20 % at 20 dB and below and about 40-55 % lower at 25-30 dB (not diagnosed: payload size, VARA version and level are candidates; the stage file lists them).
Relay (drops VARA's BUSY reports, which fading made it send every 30 s). Four MPP 5 KB runs (0005-0008, 24 Nov) have no measured S:N; they were repeated (below).

**MPP 5 KB re-run, 13 Dec (`fade-vara-mpp-5k-rerun`), kept apart from the series above.** MPP at settings 15, 5 and 0, two runs each, Text_5KB x 10, 60 of 60 delivered, all identical, all 6 runs completed (connect 8-9 s), relay, Winlink Express 1.8.6.6, channel set over USB on firmware 2.06 (24 Nov: knob, firmware 2.03, Express 1.8.6.0). **Station 2's ALC drive was -5 (24 Nov: -3)**, lowered by the operator after run 0001 of an earlier attempt read 1,357 mV p-p on the IONOS at -3 (limit 1,200); IONOS peaks at -5 were 899-1,049 mV p-p. It supplies the measured S:N the 24 Nov MPP 5 KB runs lack:

| IONOS setting | Re-run measured S:N, run 1 / run 2 | Re-run net bit/s | 24 Nov MPP net bit/s (S:N) |
|---|---|---|---|
| 15 | 11.8 / 11.7 dB | 626 / 657 | 783 / 762 (13.0 dB, one run) |
| 5 | 4.6 / 4.3 | 180 / 181 | 220 / 247 (5.9 dB) |
| 0 | 0.44 / 0.44 | 131 / 134 | 136 / 136 (no measurement) |

**It is not pooled with the 24 Nov runs and is not on the charts**, because it differs in transmit level (2 dB lower), channel-setting path and Express version. Its measured S:N is about 1-1.5 dB lower at 15 and 5 dB and its rates 15-25 % lower; at 0 dB the rates are equal. The likely cause is the 2 dB lower level, but that is an inference: the bench was not run at -3 on this set. The 0.44 dB at setting 0 is the first measured S:N for VARA HF on MPP at that setting; MPG and MPM measured 1.6 to 2.4 dB there at ALC -3, so the 0 dB MPP point on the charts and in the tables stays by setting only.

### ULTRA 0.6.4.5 (development build, bench relay)

The only modem that did not deliver everything on the fading channels: **188 of 420 messages delivered, all identical** (MPG 90 of 140, MPM 84 of 140, MPP 14 of 140). 18 of 42 runs completed, 24 ended `dnc` (the session connected, the first
message or batch started, and the link then dropped, typically 8-20 minutes after the start), no time box reached, no corrupted message. Net speed on MPG 1.9-2.0 kbit/s at 18.4 dB, 1.6 at 16 dB, 1.2 at 12 dB, 445 bit/s at 7.5 dB; on MPM 1.5 at 20 dB, 1.4 at 17 dB, 1.1 at 12.7 dB,
213 at 8.4 dB: faster than VARA HF at 12 dB and Mercury at 12-20 dB, behind Data2G and ARDOP Burst. **MPP delivered nothing at 50 KB** (all six runs, setting 30-20) and only 14 of 80 messages at 5 KB. **Nothing delivered at the 5 and 0 dB settings** (measured -4.9 to 1.3 dB) on any channel; the white-noise floor was 0.7-1.0 to 3.4 dB.
`--tx-drive` 0.22 (IONOS input peaks 694-899 mV p-p); measured S:N is 9-12 dB under the setting at 30. Relay, one-way from VE3XZQ. Development build, not a release; no setting was changed during the campaigns.

### Mercury, development build 19947164

349 of 350 messages reached were delivered, none corrupted; the 50 KB runs are time-box limited (17 of 18 ended `timeboxed` with 6-9 of 10 messages in 60 minutes), so its figures are what 60 minutes delivered. 0.7-0.8 kbit/s at
22-23 dB, 0.4 at 8-9 dB, 0.1-0.2 at 3 dB and 40-55 bit/s at -2 to -3 dB; **its measured S:N is the lowest at every setting** (5-8 dB under the setting from 10 to 30 dB), a result of its lower `tx_gain_db`
(-7.5/-8.0), so its by-setting position flatters it least. MPG is a little faster than MPM and MPP at 19-23 dB (838 against 744); otherwise the three channels agree. One run was recorded `dnc` by a false freeze alert (stage file). Development build; relay logging only.

## 6. Fairness and limitations

- **Five of seven modems.** Aether HF and ARDOP 1.0.2.9 have not run on fading yet. The table above is not the complete field.
- **ARDOP 594 has 50 KB at settings 30-20 only** (18 runs, 180 messages). It has no 5 KB points, so nothing at or below 15 dB setting, and its like-for-like rows stop at 15.5 dB. It is compared with 587, which ran the full 42 runs; its single white-noise point is the floor check, not a sweep.
- **Two runs per point, one path, one direction.** Run-to-run spread is small for most modems (typically within 10 %), but a point is two sessions of 10 messages; differences under about 10 % are noise.
- **Channel set differently.** Three modems ran with the channel set by the knob on firmware 2.03; both ARDOP builds and ULTRA ran on firmware 2.06 with the channel set over USB. The tone checks agree in spread and fading rate, but a modem's results are
  not a pure like for like with the channel's source of fading. A paired white-noise-against-fading check on 2.06 has not been done separately.
- **Drive levels differ per modem** (section 2) and were chosen for the IONOS level limit, not to equalise power; measured S:N is the axis for that reason. The IONOS level was read by eye for three modems and logged for both ARDOP builds and ULTRA.
- **Payload sizes change at 20/15 dB.** 50 KB runs are 4-8 times longer than 5 KB ones, so steps in a curve at that boundary (notably ARDOP's near 15 dB) can be the payload and not the channel.
- **Development builds.** ARDOP 1.0.3.587, ARDOP 1.9.0.594, Mercury 19947164 and ULTRA 0.6.4.5 are not releases and may change. Phil plans to release 594 publicly; the label should change then. ULTRA's MPP failure and its delivery floor are the developer's to look at; this report does not say what causes them.
- **ULTRA's drive differs from its white-noise stage** (0.22, lowered from 0.35 for the IONOS limit), and it ran one-way from station 2 under VE3XZQ. Its two 5 KB runs at setting 15 on MPP and 0 on MPM have no measured S:N.
- **Relay.** VARA HF, Data2G and ULTRA ran through the bench relay, ARDOP and Mercury without a holding relay (section 2). The relay does not change the audio, but it can mask a protocol timeout, and ULTRA's `dnc` runs were not repeated with it off.
- **VARA HF MPP 5 KB runs 0005-0008 have no measured S:N, and the re-run is not a replacement.** The 13 Dec re-run (section 5) has measured S:N but ran at station 2 ALC -5 (24 Nov: -3), on USB-set channels and Express 1.8.6.6, so it is reported beside the original data and not pooled with it. VARA HF's 0 dB MPP point stays by setting only.
- **ARDOP 594's WGN floor check** (23.5 dB near setting 40 at drive 80) is a bench receive-path observation. Its cause was not tested.
- **PACTOR 4** is N5TW's published figures, by IONOS setting (section 4): not measured here, and not on our measured-S:N axis.
- **Fading depth and rate over USB were left at 0** (the IONOS multipath profiles only), as in every earlier run.

## 7. Data and reproducibility

- Results and every incident: [results/7-fading.md](results/7-fading.md). Charts and the table behind them: `docs/charts/fading/` (`points.csv`), built by `scripts/fading_report_charts.py` from the archived campaigns
  (`logs/archive/fade-*`: run sheets, run results, measured S:N). Campaign definitions: `runs/fade-*.toml` and the matrix. ARDOP 1.9.0.594: campaign `fade-ardop594-50k` (`runs/fade-ardop594-50k.toml`) and, for the white-noise floor check, `floor-ardop594` (`runs/floor-ardop594.toml`; not in the fading charts). VARA HF MPP 5 KB re-run: `fade-vara-mpp-5k-rerun` (`runs/fade-vara-mpp-5k-rerun.toml`; not in the charts or `points.csv`). Measured S:N: `scripts/txlog_snr.py`. The IONOS input level log (ARDOP, ULTRA): `levels.jsonl` in the campaign directories.
- The white-noise reference speeds are `docs/charts/wgn/points.csv`; the PACTOR 4 points are N5TW's (WGN in `scripts/wgn_pactor_chart.py`; MPG and MPP from his workbook, section 4).
- Real logs, campaign data and partial files stay private (git-ignored); callsigns VA3ZTF and VE3XZQ appear in the logs.
