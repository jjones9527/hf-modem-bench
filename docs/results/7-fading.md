# Results log — Stage 7: fading (MPG, MPM, MPP)

Part of the [results log](../results-log.md). All times UTC.

## Stage 7: fading (CCIR), first attempt invalid: the IONOS ignores channel commands over USB (20-21 Nov 2026)

**What happened.** VARA HF's CCIR campaign (ccir-vara-50k, profiles MPG/MPM/MPP at IONOS 30 and 20,
started 20 Nov 21:40 UTC) delivered 10/10 at 3.1-4.6 kbit/s per message in every one of 15 runs, on
MPP as on MPG and as fast as in white noise. The operator asked whether this followed an established
protocol. N5TW's IONOS report ("Take Three", Nov 2020) has VARA at 30 dB at about 6.1 kbit/s on WGN,
3.9 on MPG and 2.4 on MPP: fading should have cost it 40-60 %. The chain was stopped at run 16
(marked invalid).

**Diagnosis** (received level per 20-ms block, 3 kHz, at station 1's microphone):
- VARA's data level varied by 2.5 dB (10-90 %) in a WGN run (sweep-vara-50k-0002) and by 2.7 dB in
  the "MPM" and "MPP" runs: no fading.
- A steady 1,500 Hz tone from station 2 (`fadetest.py`), IONOS set over USB to WGN, MPG, MPM, MPP or
  MPD (2 or 4 paths): spread about 1 dB in every mode. `WGN:0` over USB did add noise, but
  `OFFSET:100` didn't move the tone (1,499.8 Hz).
- The operator set MPD with the knob, and the IONOS's own test tone fluctuated on its spectrum display.
  With MPD set by hand and nothing sent over USB, our tone faded: spread 13.7 dB, dips to −22.7 dB.
- With MPD set by hand, every run-sheet command sent over USB kept it fading, including `WGN:40` and
  `MPG:40`. The fading rate stayed at MPD's (about 2.6-3.0 median crossings/s; MPG's 0.1 Hz would be
  about ten times slower). `MPD:0` over USB did raise the noise.

**Finding: on this IONOS (firmware 2.03) a channel-type command over USB (`WGN:`/`MPG:`/`MPM:`/`MPP:`/
`MPD:`) changes the display and the S:N, but not the channel processing**: the processing stays in the
mode last chosen with the knob (WGN from power-up). The frequency offset over USB had no effect either.
- **The white-noise results stand**: the IONOS was in WGN from power-up throughout, the knob was never
  moved, and the S:N was set over USB, which works.
- **The 15 ccir-vara-50k runs were white noise** at those settings. Kept on the bench and in the data,
  marked invalid for fading; not used.
- For others: an IONOS driven over USB should be checked with a tone
  before trusting a fading run (`fadetest.py`).

**Decisions (operator, 21 Nov):**
- **Protocol: N5TW's sweep plus MPM.** MPG, MPM and MPP, 2 paths, IONOS S:N 30, 25, 20, 15, 10, 5, 0:
  50 KB at 30-20, 5 KB at 15-0, 2 runs each (42 runs per modem), the same for every modem. Measured S:N
  is the axis, as before.
- **The channel is set with the knob.** Runs are grouped by channel; at each change the bench pauses,
  the operator turns the knob, and a tone check confirms the fading before the runs go on.

Also seen: the IONOS level meter went red once at about 03:20-03:35 UTC while VARA run 16's session was
still sending after the chain was stopped; it cleared when both VARAs were stopped.

**VARA busy reports (21 Nov, 14:44-14:52 UTC).** On the first real fading runs (MPG) the operator saw VARA's
busy detect on. VARA HF has no switch for it (none in VARA.ini or its menus), and with fading it
reported `BUSY ON` to Winlink for about 1.5 s every 30 s; Winlink holds its call while BUSY is on. The
bench relay now drops the modem's BUSY ON/OFF lines (`vara_relay.py --drop-busy`, the relay's default
from 21 Nov 14:50, `relay-20261121-1450.log`): for Winlink that is busy detection off, as the plan asks.
Only station 2 (the caller) goes through the relay; station 1 answers regardless. Earlier: in VARA's
white-noise runs BUSY was reported about 10-40 times an hour, with connect times steady at 8-9 s;
Data2G's (17 Nov, no switch either) 100-340 an hour, connect 4-5 s. Those results weren't held up
measurably, and they stand.

### VARA HF on fading channels, MPG, MPM and MPP (21-24 Nov 2026)

IONOS channel set with the knob and checked with `ionos_fadetest.py` before each group: MPG spread
6-13 dB, 0.16-0.32 median crossings/s; MPM 11-12 dB, 0.8-0.95/s; MPP 15.8 dB, 1.37/s (MPD for comparison
about 3/s). Relay dropping VARA's BUSY reports. 2 runs per setting, net bit/s (per-message median in
brackets):

| IONOS S:N | MPG (good) | MPM (moderate) | MPP (poor) |
|---|---|---|---|
| 30 (50 KB) | 1,848 / 1,765 (1,876-1,944) | 1,685 / 1,694 (1,783-1,847) | 1,401 / 1,363 (1,426-1,548) |
| 25 (50 KB) | 1,606 / 1,637 (1,692-1,722) | 1,705 / 1,569 (1,675-1,809) | 1,347 / 1,345 (1,362-1,397) |
| 20 (50 KB) | 1,404 / 1,389 (1,442-1,454) | 1,408 / 1,414 (1,482-1,485) | 1,221 / 1,298 (1,280-1,387) |
| 15 (5 KB) | 824 / 768 | 775 / 770 | 783 / 762 |
| 10 (5 KB) | 505 / 450 | 512 / 497 | 593 / 557 |
| 5 (5 KB) | 214 / 205 | 264 / 215 | 220 / 247 |
| 0 (5 KB) | 115 / 111 | 129 / 128 | 136 / 136 |

**420 of 420 delivered, all identical; connect 8 s in every run.** MPG and MPM are within run-to-run
spread of each other at every setting. MPP costs 15-25 % at 20-30 dB; from 15 dB down it is level with
MPG and MPM (at 10 and 0 dB slightly ahead, by more than their run-to-run spread). The IONOS S:N is its
setting, the average over the fading. Measured data S:N per run (`scripts/txlog_snr.py`, transmit log
and station 1's recording; same order as the table above):

| IONOS S:N | MPG | MPM | MPP |
|---|---|---|---|
| 30 | 23.4 / 23.4 dB | 24.1 / 24.4 dB | 24.6 / 24.7 dB |
| 25 | 20.5 / 20.5 | 21.6 / 21.2 | 21.5 / 21.5 |
| 20 | 16.8 / 16.4 | 17.4 / 17.4 | 17.6 / 17.4 |
| 15 | 12.6 / 13.3 | 13.2 / 13.3 | 13.0 / – |
| 10 | 9.0 / 9.0 | 9.2 / 9.0 | 9.0 / 9.2 (first 17 blocks only) |
| 5 | 5.3 / 5.3 | 5.5 / 5.8 | 5.9 / – |
| 0 | 1.7 / 1.6 | 2.3 / 2.6 | – / – |

MPP's last four 5 KB runs (24 Nov 05:20-06:48 UTC) have no measured S:N: the transmit log and the
recorder both stopped at 04:24 UTC and restarted at 11:05, so those runs (all 10/10 delivered) count only
by setting. Measured S:N sits 5-7 dB under the setting at 25-30, about 3 dB under at 20 and 15, on it at
5-10, and 1.6-2.6 dB above it at 0. The three channels sit within about 1 dB of each other at every
setting, so the throughput comparison between them stands as it is. N5TW's 2020 VARA on MPG (about 3.9,
2.6 and 1.6 kbit/s at 30, 25 and 20 dB) is by setting and can't be placed on this axis; at our settings
of 30, 25 and 20 dB VARA measured 23.4, 20.5 and 16.6 dB. One run (fade-vara-mpm-50k-0006)
hit a runner COM error while preparing and was run again after the 5 KB set. MPP was paused 22 Nov 06:40
UTC for other work and run 23-24 Nov (22:52-06:48 UTC), on the same Winlink Express 1.8.6.0.

### Data2G 0.5.1 on fading channels, MPG (26-27 Nov 2026)

**Level first.** The first MPG group ran at `output_volume=-1.0` (the WGN setting). At S:N 0 the operator
saw the IONOS Lvl stay above 1,200 mV p-p, over the protocol's limit: fading peaks are largest at low S:N.
That group was stopped (`fade-data2g-mpg-5k-0005` ended invalid) and both campaigns marked superseded;
the runs they completed (50 KB 1-6, 5 KB 1-4) are not results, because the level at the time is not known
to have been clean. Level checks at MPG S:N 0, one 5 KB run each, operator watching the meter:
`lvl-data2g-mpg-v3`/`-v3b` at -3.0 still reached about 1,300 mV p-p; `lvl-data2g-mpg-v5` at -5.0 stayed
under 1,000 (10/10 delivered, 257 bit/s net). Both stations now run at -5.0, set in
`hfbench\data2g\station{1,2}.conf` (`scripts/windows/hfbench_d2gvol.ps1`) so a restart keeps it. Every
Data2G fading campaign uses -5.0. Measured S:N is the axis, so the lower drive shows up there rather than
skewing the comparison.

**MPG redo** (`fade-data2g-mpg-50k-v2`, `fade-data2g-mpg-5k-v2`; same seeds and order), 26 Nov 23:47 to
27 Nov 03:28 UTC, tone check before the group. Measured S:N from the transmit log and station 1's
recording (`scripts/txlog_snr.py`), per run; net bit/s (per-message median in brackets):

| IONOS S:N | Payload | Measured S:N | Net bit/s |
|---|---|---|---|
| 30 | 50 KB | 22.9 / 24.0 dB | 4,254 (4,890) / 4,309 (4,890) |
| 25 | 50 KB | 20.7 / 20.3 dB | 3,778 (4,442) / 4,155 (4,719) |
| 20 | 50 KB | 17.7 / 17.3 dB | 3,031 (3,374) / 2,859 (3,136) |
| 15 | 5 KB | 13.5 / 13.1 dB | 1,417 (1,763) / 1,105 (1,167) |
| 10 | 5 KB | 9.8 / 10.0 dB | 1,066 (1,392) / 1,091 (1,477) |
| 5 | 5 KB | 4.2 / 4.8 dB | 589 (670) / 549 (628) |
| 0 | 5 KB | -0.7 / -0.6 dB | 274 (290) / 297 (309) |

**140 of 140 delivered, all identical; connect 4-5 s (one 20 s).** Net 3,632 bit/s over the 50 KB sessions,
571 over the 5 KB. Measured S:N is 6-7 dB under the setting at 25-30 and within 1.5 dB of it from 15 down
(at the top the modem's own signal level, now lower, limits it). Against VARA HF on the same preset
(above), net, by IONOS setting, Data2G is about 2.1-2.5 x faster at
20-30 dB, 1.6 x at 15, 2.3 x at 10, 2.7 x at 5 and 2.5 x at 0 dB. MPP and MPM follow at -5.0.

### Data2G 0.5.1 on fading channels, MPP and MPM (27 Nov 2026)

Same set-up as MPG: `output_volume=-5.0` at both stations, relay, 2 runs per setting, same seeds and order.
MPP: `lvl-data2g-mpp-v5` level check at S:N 0 with the operator watching (IONOS Lvl peaks under
1,000 mV p-p), then `fade-data2g-mpp-50k` 11:23-13:11 and `fade-data2g-mpp-5k` 13:12-14:48 UTC. MPM (peaks
about 1,000-1,100 mV p-p at S:N 0, under the 1,200 limit): `fade-data2g-mpm-5k` 17:33-19:17, then
`fade-data2g-mpm-50k` 19:18-21:02 UTC. Measured data S:N per run (`scripts/txlog_snr.py`) and net bit/s
(per-message median in brackets):

| IONOS S:N | Payload | MPP measured S:N | MPP net bit/s | MPM measured S:N | MPM net bit/s |
|---|---|---|---|---|---|
| 30 | 50 KB | 23.6 / 23.8 dB | 4,228 (4,755) / 4,244 (4,815) | 24.2 / 24.5 dB | 4,336 (4,889) / 4,358 (5,039) |
| 25 | 50 KB | 20.8 / 20.8 | 3,891 (4,556) / 3,860 (4,410) | 20.6 / 20.5 | 4,342 (4,889) / 4,227 (4,889) |
| 20 | 50 KB | 17.8 / 17.9 | 3,216 (3,606) / 3,225 (3,551) | 17.6 / 17.5 | 3,234 (3,498) / 3,266 (3,517) |
| 15 | 5 KB | 14.0 / 14.6 | 1,556 (2,064) / 1,577 (1,950) | 13.7 / 13.8 | 1,416 (2,063) / 1,416 (1,898) |
| 10 | 5 KB | 10.1 / 10.3 | 1,136 (1,474) / 1,161 (1,473) | 10.4 / 10.1 | 1,056 (1,418) / 1,062 (1,473) |
| 5 | 5 KB | 5.3 / 5.4 | 611 (709) / 622 (736) | 5.8 / 5.4 | 601 (693) / 544 (596) |
| 0 | 5 KB | 0.5 / 0.1 | 360 (390) / 347 (382) | 0.3 / -0.7 | 349 (377) / 274 (301) |

**280 of 280 delivered, all identical (receiver-side check on every message); connect 4-5 s.** With MPG
(above), Data2G fading is complete: 420 of 420, all identical.

- **Data2G hardly notices the channel.** At 30 dB all three channels give 4.2-4.4 kbit/s; at 25 dB MPP is
  about 9 % under MPG and MPM; from 20 dB down MPP and MPM equal or beat MPG (at 0 dB 347-360 bit/s on MPP
  against 274-297 on MPG). VARA HF, by contrast, loses 15-25 % on MPP at 20-30 dB.
- **Measured S:N agrees across channels** within about 1 dB at each setting, and sits 6-7 dB under the
  setting at 25-30, 2-3 dB under at 20, and within about 1.3 dB of it from 15 down.
- **Against VARA HF at the same measured S:N:** at 20-30 dB both modems measured within about 1 dB of each
  other, so the 2.1-3.0 x lead holds on the measured axis. At the 0 dB setting VARA measured 1.6-2.6 dB and
  Data2G -0.7-0.5 dB, so the by-setting ratio (about 2.5-2.7 x) understates Data2G's lead there: Data2G
  delivered 2.1-2.8 x VARA's net with about 2 dB less S:N.

### Mercury development build (19947164) on fading channels, MPG, MPP and MPM (1-4 Dec 2026)

**Set-up.** The mercuryv2 branch head (build 19947164, `mercury-19947164.exe`, engine only) at both stations,
`tx_gain_db` -7.5 (station 1) / -8.0 (station 2), `absorb_idle_disconnect_s` 240 at both stations (the
second since 1 Dec 18:52 UTC), relay logging only (the relay does not hold the Winlink timer for this
campaign, so a dnc from that timer is possible and is not a modem result). One-way, station 2 -> 1. Same
sweep as the other modems (N5TW: MPG, MPM, MPP, 2 paths; 50 KB at IONOS 30-20, 5 KB at 15-0; 2 runs per
setting, same seeds and order) with a **60-minute time box** per run, 10 messages queued. The IONOS channel is knob-set;
the operator turned it at each change and a tone check came before each group (MPP:40 spread 16.2 dB,
1.58 median crossings/s on 2 Dec; MPM:40 spread 15.3 dB, 0.63/s on 3 Dec; MPG, 1 Dec 19:20 UTC: spread 8.0 dB with 0.63 crossings/s the first time, then 8.4 dB with 0.16/s and
12.4 dB with 0.05/s in the two steps of the second check; each step is one 20 s measurement of a slow fade). Level checks at S:N 0, one campaign each with the
operator watching the IONOS meter, 30-minute time box: `lvl-mercuryv2-mpg-b` (peaks under 500 mV p-p),
`lvl-mercuryv2-mpp` (under 1,000), `lvl-mercuryv2-mpm` (under 500); MPP and MPM delivered 2 of 10 messages
in the box (queued 10, not 3). Levels were left at -7.5 / -8.0 for all three channels.

Campaigns (UTC): `fade-mercuryv2-mpg-50k` 1 Dec 20:05 to 2 Dec 02:33, `-mpg-5k` 2 Dec 02:38-08:43,
`-mpp-50k` 2 Dec 12:08-18:33, `-mpp-5k` 2 Dec 18:37 to 3 Dec 00:33, `-mpm-50k` 3 Dec 16:57-23:25, `-mpm-5k`
3 Dec 23:29 to 4 Dec 05:39. Measured data S:N per run (`scripts/txlog_snr.py` with
`txcrest-20261130-1307` and the `listen-*.json` recordings) and net bit/s (per-message median transfer
rate in brackets), run 1 / run 2 at each setting:

| IONOS S:N | Payload | MPG measured S:N | MPG net bit/s | MPP measured S:N | MPP net bit/s | MPM measured S:N | MPM net bit/s |
|---|---|---|---|---|---|---|---|
| 30 | 50 KB | 22.5 / 22.7 dB | 838 (986) / 838 (897) | 22.6 / 22.4 | 744 (874) / 744 (801) | 22.7 / 22.6 | 745 (894) / 701 (858) |
| 25 | 50 KB | 19.1 / 19.1 | 838 (929) / 745 (877) | 19.5 / 19.4 | 652 (770) / 745 (772) | 19.5 / 19.5 | 744 (824) / 745 (816) |
| 20 | 50 KB | 14.6 / 15.0 | 745 (853) / 701 (860) | 13.6 / 15.3 | 558 (610) / 558 (646) | 15.1 / 15.2 | 561 (678) / 652 (765) |
| 15 | 5 KB | 8.1 / 7.7 | 401 (519) / 374 (527) | 8.6 / 8.3 | 436 (570) / 304 (457) | 8.7 / 8.7 | 388 (420) / 334 (400) |
| 10 | 5 KB | 3.1 / 3.7 | 164 (193) / 201 (229) | 3.1 / 3.5 | 152 (164) / 182 (210) | 3.2 / 3.0 | 174 (182) / 144 (158) |
| 5 | 5 KB | 0.4 / -0.5 | 118 (124) / 90 (105) | 1.1 / 1.2 | 123 (148) / 132 (150) | 0.3 / 0.9 | 108 (136) / 121 (150) |
| 0 | 5 KB | -2.4 / -2.9 | 47 (57) / 38 (61) | -2.0 / -2.2 | 56 (68) / 56 (67) | -2.3 / -2.8 * | 56 (64) / 38 (53) |

\* `fade-mercuryv2-mpm-5k-0008`: the recorder's last file was still open when this was measured, so the
run's last 12 of 64 minutes and its after-run gap are not recorded. S:N is from the recorded 52 minutes
(121 bursts) with the noise taken from run 0005 at the same setting (-27.0 dBFS, as at every other 0 dB run). Archived `snr.csv` for that campaign therefore has no row for run 0008.

**Delivered, per message reached (all attachments identical, receiver-side check):** MPG 50 KB 51/52,
5 KB 68/68; MPP 43/43 and 72/72; MPM 45/45 and 70/70; **349 of 350 reached messages delivered, none corrupted**.
Connect 7-8 s on nearly every run (30 s on `mpp-5k-0003` and `mpm-5k-0005`).

**The 50 KB runs are time-box limited, so net bit/s is the figure, not completion.** Of the 18 50 KB runs
17 ended `timeboxed` (6 to 9 of the 10 messages delivered; MPG 8-9, MPP 6-8, MPM 6-8) and one `dnc` (below).
Net bit/s there is delivered bytes over the session, so it steps by about 93 bit/s per message
(one more or fewer message in the 60 minutes); read differences of one message as noise. Among the 5 KB
runs, all six at S:N 0 ended timeboxed with 4-6 of 10 (MPG 5 and 4, MPP 6 and 6, MPM 6 and 4), as did
MPG at S:N 5 run 2 (9 of 10); every other 5 KB run completed all 10.

- **Measured S:N sits below the IONOS setting by 5-8 dB from 10 to 30 dB, and 2-5 dB at 5 and 0**, and the
  three channels agree within about 1 dB at each setting (except MPP 50 KB at 20, 13.6 and 15.3). This is
  the lower drive of `tx_gain_db` -7.5 / -8.0 (see the level decision of 30 Nov); measured S:N is the axis.
- **Speed in this sweep runs from about 840 bit/s at 22.5 dB (MPG, 50 KB) to about 40-56 bit/s at -2 to -3 dB.**
  MPG is the fastest at 22-23 dB (838 against 744-745 on MPP and MPM) and at 19 dB; at 15 dB measured
  (setting 20) MPG, MPP and MPM are within a message or two of each other (560-745). At 5 KB the three channels are
  close at 15, 10 and 0 dB (in no consistent order); at 5 dB MPG is lower (118 and 90 against 108-132). Each figure is one pair of runs.
- For scale only: Data2G on the same channels measured 4.2-4.4 kbit/s at 23-24 dB (above).

**Incidents.**
- **False freeze alert and dnc, `fade-mercuryv2-mpg-50k-0005`** (2 Dec 00:24-01:28 UTC): the first freeze
  watcher wrongly stopped the runner during the run's time-box wrap-up at 01:28 UTC. It was a false alarm;
  the runner resumed it and recorded `dnc` (8 of 9 reached, not `timeboxed`). The run is kept as the
  campaign's final attempt (701 bit/s; it is the only dnc in the group, and the other S:N 20 run gave 745).
- **Parser fix.** `fade-mercuryv2-mpg-5k-0006` had station 2 connect 45 s before the logged start, so its
  10 delivered messages read as `not_reached`. `SLACK` in `src/hfbench/results.py` was widened from 30 to
  90 s (runs are at least 2 minutes apart); all six campaigns were re-parsed with `--verify`.
- **Receiver-side rate outliers (not explained).** Four 5 KB messages show a receive-side rate far above
  the others: `mpm-5k-0004` C09HOLMP67YF 12,043 bit/s (3 s), `mpp-5k-0004` N5MAJZG2ZLJJ 9,042 (4 s),
  `mpp-5k-0007` 58F7APM0H86I 9,050 (4 s) and `mpg-5k-0002` 43UMK8HTDV1Q 4,020 (9 s). Each is a roughly 4.5 KB
  message whose Winlink receive window is 3-9 s, while the same messages' transfer rates over
  the air (from the sender's log) are 162-532 bit/s. They do not enter the table: net bit/s is bytes over session, and the
  brackets use the transfer rate, not the receive window.
- `mpm-50k-0004` ran 3,848 s (the time box is 3,600 s) and `mpg-5k-0005`/`-0008`, `mpp-5k-0005`/`-0008` and `mpm-5k-0005`/`-0008` 3,842-3,850 s: the box ends after the message in progress.

### Comparison with N5TW's 2020 IONOS study, VARA HF and PACTOR 4 (4 Dec 2026)

Sources: N5TW, *A comparison of Winlink digital mode performance… Take Three* (2 Nov 2020), and the
earlier *Take Two* (5 Jul 2020). Take Two's results are superseded: Take Three says the simulator was
revised again and PACTOR 4 "improved significantly" (VARA on MPG at 20 dB is about 3.4 kbit/s in Take Two
and 1.6 in Take Three). Neither paper has a table. The VARA HF figures below were read off the charts
(±10 %), converted at 1 byte/min = 0.133 bit/s. The PACTOR 4 table was replaced on 9 Dec 2026 with the numbers from N5TW's workbook
(`devices simulation/Simulated performance October 24 2020 version 09_82.xlsx` in ARSFI/HFSimulator, sheet "HF Wide"); it
agrees with the chart reading except at 0 dB (the chart reading of 0.13 kbit/s on WGN was wrong; the workbook has 0.22). The workbook's VARA HF 4.0 numbers
agree with the chart readings below to within 6 % (checked at settings 30 to 5 on WGN, MPG and MPP). I did not see the QEX article (2022).

**Method, side by side**

| | N5TW (2020) | This bench |
|---|---|---|
| Setup | Two Winlink Express P2P sessions through one IONOS, audio only, 3 kHz | Same |
| Hardware | SCS DR-7800 TNCs (PACTOR), two Masters DRA-30 sound cards, isolation transformers | Windows bench machine, two sound devices |
| S:N axis | IONOS setting; no measured S:N | Measured S:N of each modem's own data frames; IONOS setting shown too |
| Levels | About 450 mV p-p per mode from the IONOS loop test, Windows and modem levels in the "green zones", set on low-S:N multipath; IONOS in/out gain left at 2 V | Equal average power at the IONOS reference (D5); Lvl never red (1,200 mV p-p); exceptions recorded |
| Payload | 120 KB for fast VARA and PACTOR, 32 KB for slower cases, 4-10 KB for ARDOP and WINMOR | 50 KB at IONOS 30-20, 5 KB at 15-0 (fading); 50 KB then 5 KB on WGN |
| Runs per point | Apparently one (not stated) | 3 on WGN, 2 on fading |
| Metric | Net bytes/min after FEC, repeats and mode shifts | Net bit/s: message bytes × 8 over the whole session, connect to disconnect |
| Channels | WGN, MPG, MPP, all 2-path; 30 to 0 dB in 5 dB steps (Take Two went 20 to −5) | WGN; MPG, MPM, MPP 2-path, same steps |
| Fading check | None described | `ionos_fadetest.py` before each group (the knob selects the channel) |
| Low-S:N repeats | ARDOP and WINMOR "often required multiple runs" on MPP | Time box and re-queue, recorded |

**VARA HF.** N5TW at the IONOS setting against ours (net bit/s, mean of two runs on fading). N5TW's WGN
curve is interpolated to our settings, which were 22, 17, 12, 7 and 2 dB.

| IONOS setting | WGN: N5TW | WGN: ours | MPG: N5TW | MPG: ours | MPP: N5TW | MPP: ours |
|---|---|---|---|---|---|---|
| 30 | 6.2 kbit/s | not run | 3.9 | 1.8 (measured 23.4 dB) | 2.4 | 1.4 (24.6 dB) |
| 25 | 5.0 | not run | 2.6 | 1.6 (20.5 dB) | 2.4 | 1.35 (21.5 dB) |
| 20 (WGN: 22) | 3.1 (3.9 at 22) | 2.8 (17.9 dB) | 1.6 | 1.4 | 1.45 | 1.26 |
| 15 (WGN: 17) | 1.5 (2.2 at 17) | 1.9 (50 KB) or 1.3 (5 KB) (13.4 dB) | 0.87 | 0.80 | 0.96 | 0.77 |
| 10 (WGN: 12) | 0.73 (1.05 at 12) | 0.96 (9.1 dB) | 0.41 | 0.48 | 0.49 | 0.58 |
| 5 (WGN: 7) | 0.31 (0.48 at 7) | 0.58 (5.4 dB) | 0.21 | 0.21 | 0.20 | 0.23 |

- **Agreement at the low and middle end.** On MPG and MPP from 20 dB down, ours is within about 20 % of
  N5TW's (87-92 % at 20 and 15 dB, 100-118 % at 10 and 5 dB). On WGN from setting 17 down it is
  within about 20 % as well. At 5 dB on MPG and MPP the two agree at 0.2 kbit/s.
- **Gap at the top.** At IONOS 25-30 dB ours is lower: MPG 47 % of N5TW's at 30 and 63 % at 25, MPP 57-58 %,
  and WGN 72 % at setting 22. Not diagnosed. Candidates, in the order I would check them:
  1. *Payload size.* Ours at WGN setting 17 is 1,898 bit/s on 50 KB and 1,274 on 5 KB at the same measured S:N, so
     size matters by 50 %; N5TW's 120 KB would give VARA's fast modes still longer to run.
  2. *VARA version.* Theirs was 2020's; ours is 4.9.1.
  3. *Level and PAPR.* Our VARA ran at ALC drive −3 (5.4 dB under equal power), and its measured S:N is 5-7 dB under the
     setting at 25-30 dB, so by measured S:N the comparison would be more favourable at the top.
- **Fading shape agrees.** N5TW's VARA loses about 60 % on MPP against WGN at 30 dB (6.2 to 2.4) and little below 15 dB. Ours is limited by
  the average S:N rather than by the channel type, with MPG, MPM and MPP within run-to-run spread below 20 dB, and MPP costing
  15-25 % at 20-30 dB.

**PACTOR 4 (Take Three, SCS DR-7800).** Hardware PACTOR is outside our scope, so these are for placing the
software modems only.

| IONOS setting | WGN | MPG | MPP |
|---|---|---|---|
| 30 | 5.4 kbit/s | 5.0 | 4.6 |
| 25 | 5.4 | 3.8 | 3.2 |
| 20 | 5.4 | 2.9 | 2.9 |
| 15 | 3.2 | 2.1 | 2.0 |
| 10 | 2.1 | 1.0 | 1.4 |
| 5 | 0.5 | 0.3 | 0.4 |
| 0 | 0.22 | 0.18 | 0.15 |

- **Ceiling.** A plateau at about 5.4 kbit/s on WGN from 20 to 30 dB. Our Data2G measured 5,233 bit/s on WGN at 29.4 dB, level with it.
- **Fading cost.** It keeps about 85 % of its WGN speed on MPP at 30 dB, where VARA keeps about 40 %. N5TW has VARA ahead only on WGN above about 27 dB and "above 17 dB" on MPG; PACTOR 4 leads everywhere on MPP.
- **No measured S:N or run-to-run spread** in the paper, so a PACTOR 4 curve can't be put on our measured axis. We have not compared Data2G, Mercury, Aether HF or ARDOP with it on fading.

**ARDOP 2000** (not compared on this axis): N5TW has about 1.4 kbit/s on WGN at 30 dB, 0.3 at 15 and about 0.1 at 5; ours (1.0.2.9) measured 1,259 bit/s at 21.9 dB measured. Plausible, not checked in detail.

### ARDOP 1.0.3.587 Burst on fading channels, MPG, MPM and MPP (7-8 Dec 2026)

**Set-up.** ARDOP 1.0.3.587 development build, Winlink Express 1.8.6.5, ARDOP Burst at 2400 Hz bandwidth, no
relay (ARDOP is not a VARA-protocol modem). **Drive Level 80, set in `RMS Express.ini`** at both stations
(Express writes it to the TNC at connect; see the Decisions row of 7 Dec). The 6 Dec WGN sweeps ran at 90,
so the drive differs from the white-noise stage; measured S:N is the axis. One-way, station 2 to 1, 10 messages
per run, 60-minute time box, 2 runs per setting. **The channel was set over USB** (IONOS firmware 2.06, knob
left on WGN); the three profiles are in one campaign per payload, in random order.
Tone check 7 Dec before the campaigns (`ionos_fadetest.py`): `WGN:40` spread 0.0 dB; MPG 11.4 dB, 0.32
crossings/s; MPM 13.8 dB, 0.74/s; MPP 13.4 dB, 1.74/s. The IONOS input level was logged at 1 Hz
(`levels.jsonl`).

Campaigns (UTC): `fade-ardop587-50k` (18 runs, Text_50KB, S:N 30/25/20) 7 Dec 12:19 to 18:57,
`fade-ardop587-5k` (24 runs, Text_5KB, S:N 15/10/5/0) 7 Dec 18:58 to 8 Dec 02:22. Measured data S:N per run
(`scripts/txlog_snr.py` with `txcrest-20261207-1219.jsonl` and the 20 hourly `listen-20261207-1219-*.json`
recordings, which cover every run and its after-run gap) and net bit/s (per-message median transfer rate in
brackets), run 1 / run 2 at each setting:

| IONOS S:N | Payload | MPG measured S:N | MPG net bit/s | MPM measured S:N | MPM net bit/s | MPP measured S:N | MPP net bit/s |
|---|---|---|---|---|---|---|---|
| 30 | 50 KB | 21.4 / 22.3 dB | 3,491 (3,856) / 3,417 (3,497) | 22.5 / 22.4 | 3,510 (3,922) / 3,237 (3,481) | 22.2 / 22.2 | 3,495 (3,991) / 3,396 (3,833) |
| 25 | 50 KB | 18.6 / 18.8 | 3,407 (3,571) / 3,403 (3,689) | 18.8 / 19.1 | 3,470 (3,769) / 3,459 (3,706) | 19.1 / 19.0 | 3,434 (3,729) / 3,506 (3,811) |
| 20 | 50 KB | 15.2 / 15.2 | 2,643 (2,823) / 2,378 (2,528) | 15.4 / 15.4 | 2,435 (2,614) / 2,375 (2,634) | 15.4 / 15.5 | 2,259 (2,289) / 2,323 (2,401) |
| 15 | 5 KB | 11.6 / 10.7 | 1,060 (1,600) / 1,170 (1,639) | 11.0 / 11.8 | 1,277 (1,895) / 1,354 (1,639) | 11.1 / 10.8 | 1,413 (1,714) / 1,305 (1,712) |
| 10 | 5 KB | 6.1 / 6.1 | 815 (936) / 776 (828) | 6.7 / 6.6 | 801 (1,110) / 819 (1,000) | 6.7 / 6.7 | 778 (913) / 754 (986) |
| 5 | 5 KB | 2.0 / 1.6 | 402 (538) / 357 (518) | 1.9 / 2.5 | 418 (564) / 355 (450) | 2.3 / 2.0 | 466 (644) / 477 (626) |
| 0 | 5 KB | -2.7 / -2.7 | 177 (236) / 165 (224) | -2.7 / -2.5 | 201 (280) / 174 (196) | -2.5 / -2.6 | 183 (217) / 195 (229) |

**Delivered: 420 of 420 messages, all attachments identical** (50 KB 180/180, net 3,001 bit/s over 337 min of
sessions; 5 KB 240/240, net 399 bit/s over 361 min). All 42 runs `completed` with 10 of 10 delivered, no time
box reached (longest run 2,178 s), no `dnc`, no re-run. Connect 4-12 s on the 50 KB runs and 4-33 s on the
5 KB runs. Every run has a measured S:N; the recorder had no gap.

**Input level (IONOS `INPUT_MVPP`, per-run peak from `levels.jsonl`; limit 1,200 mV p-p, warning at 1,100).**
No run warned or went over. 50 KB: MPG 650-805 mV p-p, MPM 683-758, MPP 701-748. 5 KB: MPG 687-867, MPM 714-833,
MPP 707-811. Highest at S:N 0 on MPG (867 and 864) and MPM (833 and 761); MPP at 0 794 and 791. Peaks grow as S:N falls
(5 KB MPG 15: 769-830, 10: 687-787, 5: 792-840, 0: 864-867). Drive 80 therefore leaves 330 mV p-p or more of headroom.

- **Measured S:N is 2.5-8 dB under the setting**: about 8 dB at 30, 6 at 25, 5 at 20, 4 at 15, 3.5 at 10, 3 at 5
  and 2.6 at 0. The three channels agree within about 1 dB at each setting (the widest: MPG 21.4 against 22.5
  at 30, and 11.6 against 10.7 at 15).
- **The channel hardly matters at 25 dB and 30 dB**: net is 3,237-3,510 bit/s on all three, within 8 % of each
  other with no consistent order. At setting 20 MPP is 2,259 and 2,323 against MPG 2,643 and 2,378 and MPM 2,435 and 2,375, a
  difference of 2-14 % (one pair of runs each). At 5 KB the three channels are within run-to-run spread with no
  consistent order (MPP 1,305-1,413 against MPG 1,060-1,170 at setting 15 is the largest gap).
- **Speed runs from about 3.5 kbit/s at 22 dB to 165-201 bit/s at -2.5 to -2.7 dB** measured.
  The 5 KB figures carry a fixed cost (session setup and 10 messages in 5 KB) and the per-message median
  runs 10-50 % above net.

**Against VARA HF, Data2G and Mercury at matching measured S:N** (net bit/s, the figures above in this file; the
drive differs for each modem: VARA ALC -3, Data2G output volume -5.0, Mercury `tx_gain_db` -7.5 / -8.0, ARDOP drive
80, so use measured S:N and not the setting; the three channels are pooled, ranges are runs; each is one pair of
runs, so read it as order of magnitude):

| About (measured dB) | ARDOP 587 Burst | VARA HF | Data2G | Mercury |
|---|---|---|---|---|
| 22-24 | 3,237-3,510 at 21.4-22.5 | 1,363-1,848 at 23.4-24.7 | 4,228-4,358 at 22.9-24.5 | 701-838 at 22.4-22.7 |
| 15-17 | 2,259-2,643 at 15.2-15.5 | 1,221-1,414 at 16.4-17.6 | 2,859-3,266 at 17.3-17.9 | 558-745 at 13.6-15.3 |
| 9-14 | 1,060-1,413 at 10.7-11.8 | 762-824 at 12.6-13.3 | 1,105-1,577 at 13.1-14.6 | 304-436 at 8.1-8.7 |
| 6-10 | 754-819 at 6.1-6.7 | 450-593 at 9.0-9.2 | 1,056-1,161 at 9.8-10.4 | 144-201 at 3.0-3.7 |
| 2-5 | 355-477 at 1.6-2.5 | 205-264 at 5.3-5.8 | 544-622 at 4.2-5.8 | 90-132 at 0.3-1.2 |
| about 0 | 165-201 at -2.7 to -2.5 | 111-136 at 1.6-2.6 | 274-360 at -0.7 to 0.5 | 38-56 at -2.0 to -2.9 |

Rows in the table above sit at different measured S:N for each modem (Data2G's are 2-4 dB higher at the same setting, because
its drive is lower), so comparing them row against row favours the modem with the higher S:N. The like-for-like comparison
puts every modem at the same measured S:N: ARDOP's net bit/s over each other modem's, interpolated log-linearly between that
modem's own measured points at ARDOP's measured S:N (the method of the WGN report; no extrapolation; range over MPG, MPM and MPP,
`docs/charts/fading/points.csv`):

| ARDOP measured S:N (about) | ARDOP / Data2G | ARDOP / VARA HF | ARDOP / Mercury |
|---|---|---|---|
| 22 dB | 0.78-0.85 | 2.0-2.5 | 4.2-4.7 |
| 19 dB | 0.94-1.03 | 2.3-2.7 | 4.3-5.1 |
| 15 dB | 1.16-1.37 | 2.3 | 3.5-3.9 |
| 11 dB | 0.98-1.12 | 1.8-2.1 | 2.1-3.1 |
| 6.5 dB | 1.04-1.23 | 2.6-3.2 | 2.7-3.0 |
| 2 dB | 0.95-1.09 | 3.3 (MPG only) | 2.7-3.3 |

ARDOP Burst is about 2-3 times VARA HF and 2.5-5 times Mercury at every matched S:N. Against Data2G it is **level, within about
10 %, from 2 to 19 dB, ahead by 15-35 % near 15 dB, and behind by 15-20 % only near 22 dB**, where Data2G's net speed is still rising
and ARDOP's has levelled at about 3.4-3.5 kbit/s. Below -2.5 dB no other modem was measured, so ARDOP's 165-201 bit/s at -2.7 dB has
no comparison. Drive and gain differ per modem (VARA ALC -3, Data2G -5.0, Mercury -7.5/-8.0, ARDOP drive 80), which is why
measured S:N, not the IONOS setting, is the axis.

**Incidents.**
- **Run 5 of `fade-ardop587-5k` listed 9 per-message receive rates, not 10.** All 10 messages were delivered and identical;
  `MKMD0J5NUGP5` has a receive window of 0 s (start and end both 20:43:32), so it has no receive-side rate.
  Net bit/s is bytes over session and is not affected.
- **`(ui call returned COMError)` at every run start** (42 of 42): the known UI timeout when the runner
  prepares Winlink Express. Harmless, the run proceeded and queued its 10 messages each time.
- No dnc, stall, cut, corrupted or `not_reached`. Raw data in `logs/archive/fade-ardop587-50k` and `-5k`
  (run sheets, manifests, `snr.csv`, `levels.jsonl`, console), the recordings in `logs/archive/listen` and `logs/archive/peaks`, and both stations' logs in `logs/archive/winlink`.

### ULTRA 0.6.4.5 (development build) on fading channels, MPG, MPM and MPP (9 Dec 2026)

**Set-up.** ProjectUltra `ultra_tnc` 0.6.4.5-pre-alpha, **development build, labelled as such (D4)**, `ultra_tnc.exe` sha256 `db30fb2f…a869`
(`restarts.log`), Winlink Express 1.8.6.5 as "Vara HF P2P" **through the bench relay** (`-Relay`; it holds Express's 5-minute P2P timer
DISCONNECT and drops BUSY; ULTRA is a VARA-protocol modem here, so label every result). One-way, **station 2 (VE3XZQ) to station 1 (VA3ZTF)**: ULTRA rejects a call from
its own callsign, so station 2's Winlink callsign is VE3XZQ. 10 messages per run, 60-minute time box, 2 runs per setting, three channels in one
campaign per payload in random order. **The channel was set over USB** (IONOS firmware 2.06, knob on WGN).
**`--tx-drive` 0.22 (the WGN stage used 0.35)**, changed for fading only, recorded in the Decisions table: the level check
`lvl-ultra645-fade` at 0.35 peaked **1,343 mV p-p on MPM at S:N 0** (limit 1,200; the run also warned at 1,178), and `lvl-ultra645-fade-b` at 0.22 peaked **855 mV p-p on MPP at S:N 0**.
Both level checks were three-message runs that ended `dnc` 0/3 (nothing is expected to deliver at 0 dB on MPM or MPP); the second run of each stopped before starting because
station 2's Outbox still held that run's three unsent messages ("Outbox has 3 message(s) not from this run's import", the console shows no recovery step in the level-check campaigns). The same
guard stopped the first start of `fade-ultra645-50k` at 01:35 UTC (the leftover messages of `lvl-ultra645-fade-b-0001`); the Outbox was cleared and the campaign started again at 02:06 UTC. Nothing was sent in the aborted start.
**Tone check 9 Dec before the campaigns (`ionos_fadetest.py`): MPG 16.1 dB spread, 0.16 crossings/s; MPM 14.4 dB, 0.58/s; MPP 15.3 dB, 1.58/s.**
The IONOS input level was logged at 1 Hz (`levels.jsonl`).

Campaigns (UTC): `fade-ultra645-50k` (18 runs, Text_50KB, S:N 30/25/20) 9 Dec 02:08 to 12:46, `fade-ultra645-5k` (24 runs, Text_5KB, S:N 15/10/5/0)
9 Dec 12:53 to 22:44. Measured data S:N per run (`scripts/txlog_snr.py` with `txcrest-20261209-0135.jsonl` / `-1251.jsonl` and the eight 150-minute
`listen-20261209-0135-*.json` recordings), net bit/s (per-message median transfer rate in brackets), run 1 / run 2 at each setting
(`n/r` = not recorded; `dnc 4/10` = 4 of 10 delivered, then the session ended):

| IONOS S:N | Payload | MPG measured S:N | MPG net bit/s | MPM measured S:N | MPM net bit/s | MPP measured S:N | MPP net bit/s |
|---|---|---|---|---|---|---|---|
| 30 | 50 KB | 18.4 / 18.4 dB | 1,984 (2,264) / 1,857 (2,093) | 20.3 / 20.1 | 1,493 (1,621) / 1,493 (1,688) | 21.1 / 20.5 | dnc 0/10 / dnc 0/10 |
| 25 | 50 KB | 16.1 / 15.7 | 1,593 (1,781) / 1,547 (1,726) | 17.1 / 16.9 | 1,399 (1,544) / 1,419 (1,585) | 17.1 / 17.3 | dnc 0/10 / dnc 0/10 |
| 20 | 50 KB | 12.1 / 12.4 | 1,222 (1,319) / 1,175 (1,280) | 12.6 / 12.7 | 1,064 (1,166) / 1,137 (1,264) | 12.9 / 13.0 | dnc 0/10 / dnc 0/10 |
| 15 | 5 KB | 7.0 / 8.0 | 450 (616) / 440 (591) | 8.4 / 8.4 | 249 (463) / 177 (402) | n/r / 9.0 | 119 (158) / dnc 4/10, 63 (114) |
| 10 | 5 KB | 3.3 / 6.2 | 148 (189) / dnc 0/10 | 4.1 / 4.7 | dnc 4/10, 52 (124) / dnc 0/10 | 5.6 / 5.3 | dnc 0/10 / dnc 0/10 |
| 5 | 5 KB | 0.6 / -0.1 | dnc 0/10 / dnc 0/10 | 1.3 / 0.9 | dnc 0/10 / dnc 0/10 | 0.8 / 0.9 | dnc 0/10 / dnc 0/10 |
| 0 | 5 KB | -3.6 / -4.9 | dnc 0/10 / dnc 0/10 | n/r / -4.0 | dnc 0/10 / dnc 0/10 | -4.2 / -4.0 | dnc 0/10 / dnc 0/10 |

**Delivered, per channel (10 messages per run, 14 runs a channel): MPG 90 of 140, MPM 84 of 140, MPP 14 of 140; 188 of 420 in all, every delivered attachment identical**
(50 KB 120/120, 5 KB 68/68 checked against `payloads/`). 50 KB: MPG 6/6 runs and MPM 6/6 completed (60/60 messages each), **MPP 0/6, nothing delivered at S:N 30, 25 or 20**
(measured 12.9-21.1 dB). 5 KB: MPG 3 of 8 runs completed (both at 15, one of two at 10), MPM 2 of 8 (both at 15) plus one partial (4/10 at 10), MPP 1 of 8 (one of two at 15)
plus one partial (4/10 at 15). **Nothing delivered at S:N 5 or 0 on any channel** (measured -4.9 to 1.3 dB). In all 18 runs completed and 24 ended `dnc`
(6 of 18 at 50 KB, 18 of 24 at 5 KB; 2 partial). No time box was reached (longest run 3,170 s), no corrupted message, no re-run. Connect 16-44 s at 50 KB, 18-185 s at 5 KB.
Sessions 571 min (50 KB) and 483 min (5 KB); net over all sessions 1,183 and 85 bit/s.

**Input level (IONOS `INPUT_MVPP`, per-run peak from `levels.jsonl`; limit 1,200 mV p-p, warning at 1,100).** No run warned or went over. 50 KB: MPG 813-847, MPM 713-845, MPP 749-894 mV p-p.
5 KB: MPG 717-859, MPM 763-899, MPP 694-830. Drive 0.22 leaves 300 mV p-p or more of headroom.

- **Measured S:N is 9-12 dB under the setting at 30** (18.4-21.1 dB), 8-9 dB at 25, 7-8 at 20, 6-8 at 15, 4-7 at 10, 4-5 at 5 and 4-5 at 0 (measured -3.6 to -4.9 dB): ULTRA's drive 0.22 is the lowest of the modems tested, so measured S:N, not the setting, is the axis. The channels agree within about 3 dB at a setting (MPG is the lowest at 50 KB: 18.4 against 20.3 and 21.1 at 30).
- **MPP never worked at 50 KB.** All six runs connected (16-19 s), the first message started sending, and the link dropped 14-17 minutes after the start (checked in the Winlink log for run 0009) with the Winlink log showing "Vara TNC reported disconnection" and no message delivered.
  Measured 12.9-21.1 dB on a channel where every other modem delivered 100 %. MPP delivered at 5 KB only at setting 15 (9 dB), and not on the second run.
- **MPG is faster than MPM at the same measured S:N**, about 30 % at 50 KB (1,920 bit/s median at 18.4 dB on MPG against about 1,450 interpolated on MPM) and about twofold at 5 KB, 15 dB setting (445 against 213 at 7.5-8.4 dB).
- **Floor.** On MPG, delivery down to a measured 7 dB (both runs) and one of two at 3.3 dB (the other, at 6.2 dB, `dnc`); on MPM down to 8.4 dB (both), partial at 4.1 dB, nothing at 4.7 dB and below. The WGN floor was 0.7-1.0 dB to 3.4 dB.
- **Speed**: 1.9-2.0 kbit/s (MPG) and 1.5 (MPM) at 18-20 dB measured, 1.2 and 1.1 at 12.5 dB, 440-450 bit/s at 7 dB on MPG. The 5 KB figures carry a fixed cost (session setup, 10 messages in 5 KB; the per-message median runs 30-130 % above net) and the net figures at 5 KB are low.

**Against the other modems at the same measured S:N** (ULTRA's net over the other modem's, the other interpolated log-linearly between its own median points on the same channel, no extrapolation;
50 KB and 5 KB points together, `docs/charts/fading/points.csv`):

| ULTRA measured S:N (channel) | ULTRA net bit/s | ULTRA / Data2G | ULTRA / ARDOP 587 | ULTRA / VARA HF | ULTRA / Mercury |
|---|---|---|---|---|---|
| 18.4 dB (MPG) | 1,920 | 0.59 | 0.58 | 1.28 | 2.46 |
| 12.2 dB (MPG) | 1,198 | 1.00 | 0.86 | 1.65 | 2.09 |
| 7.5 dB (MPG, 5 KB) | 445 | 0.55 | 0.51 | 1.31 | 1.23 |
| 20.2 dB (MPM) | 1,493 | 0.36 | 0.44 | 0.95 | 2.02 |
| 12.7 dB (MPM) | 1,101 | 0.85 | 0.69 | 1.51 | 2.22 |
| 8.4 dB (MPM, 5 KB) | 213 | 0.26 | 0.22 | 0.49 | 0.62 |

At 12-20 dB (50 KB) ULTRA is about 0.4-1.0 times Data2G, 0.4-0.9 times ARDOP Burst, 0.95-1.65 times VARA HF and about 2-2.5 times Mercury; at 8.4 dB on MPM (5 KB) it is **slower than all four**.

**Incidents.**
- **`lvl-ultra645-fade-0001` / `-b-0001` left their three messages in station 2's Outbox**, which refused run 0002 of each level check ("not from this run's import"); the first start of `fade-ultra645-50k` (01:35 UTC) was refused for the same reason and restarted at 02:06 (see Set-up). `--recover` ran in both fading campaigns (24 recoveries, all `ok`, each clearing both Outboxes, quarantining 0 or 1 partial message and restarting Winlink Express; both ULTRA TNCs were restarted about 25 times, `restarts.log`).
- **24 `dnc` runs**, each with 0 or 4 messages delivered. Typical 5 KB pattern (run 1, MPM 5): connect at 12:53:23, the first batch of two messages starts sending at 12:55:07, the TNC reports a disconnection at 13:05:41 (12.3 minutes), nothing delivered.
- **Two runs have no measured S:N**: `fade-ultra645-5k-0023` (MPM 0, run 1) and `-0024` (MPP 15, run 1, **completed**, 119 bit/s) ran after the last `listen` chunk closed at 21:35 UTC. Run 0024's speed is on the table without an S:N; run 0021 at the same setting and channel measured 9.0 dB.
- **`(ui call returned COMError)` at every run start** (known UI timeout, harmless). The campaign TOML headers still say `--tx-drive 0.35`; the TNC ran 0.22 in both (`restarts.log`, `drive.txt`).
- No corrupted, stalled or cut message that was delivered. Raw data in `logs/archive/fade-ultra645-50k` and `-5k` (run sheets, manifests, `snr.csv`, `levels.jsonl`, console, relay state), `logs/archive/lvl-ultra645-fade*`, the recordings in `logs/archive/listen` and `logs/archive/peaks`, the relay log in `logs/archive/relay`, ULTRA's TNC logs in `logs/archive/ultra`, and both stations' logs in `logs/archive/winlink`.

### ARDOP 1.9.0.594 on fading channels, 50 KB, and WGN floor check (10-12 Dec 2026)

Phil's dev build 1.9.0.594 (sent 10 Dec), run at his request after the 587 fading data: the 50 KB fading campaign
again, and a floor check on white noise. Install details are in the Decisions row of 10 Dec in `docs/test-plan.md`.

**Set-up.** ARDOP_Win 1.9.0.594, Winlink Express 1.8.6.6 (session label "Ardop HF P2P"), ARDOP Burst at 2400 Hz,
**Drive Level 80 in `RMS Express.ini`** (unchanged from 587), no relay, one-way station 2 to 1, 10 messages per run,
60-minute time box. IONOS firmware 2.06, **channel set over USB**, knob left on WGN, 3 kHz, 2 paths; the three profiles in
one campaign in random order. Tone check 10 Dec: WGN 0.0 dB; MPG 14.4 dB, 0.42 crossings/s; MPM 13.1 dB, 0.74/s; MPP 10.4 dB,
1.74/s. IONOS input level logged at 1 Hz (`levels.jsonl`). Recorders for the whole series (`txcrest-20261210-1851.jsonl` and 30
hourly `listen-20261210-1851-*.json`) ran 10 Dec 18:51 to 12 Dec 00:51 UTC; measured S:N is from `scripts/txlog_snr.py`.

**Level check** `lvl-ardop594-fade` (10 Dec from 18:54, 3 runs, S:N 0 setting): 3 of 3 messages each; IONOS peaks 770, 906 and
757 mV p-p (limit 1,200).

#### Fading, `fade-ardop594-50k` (10 Dec 19:54 to 11 Dec about 01:20 UTC)

18 runs, Text_50KB, IONOS settings 30/25/20 on MPG, MPM and MPP, 2 runs each. Measured data S:N per run and net bit/s (per-message
median transfer rate in brackets), run 1 / run 2 at each setting:

| IONOS S:N | Payload | MPG measured S:N | MPG net bit/s | MPM measured S:N | MPM net bit/s | MPP measured S:N | MPP net bit/s |
|---|---|---|---|---|---|---|---|
| 30 | 50 KB | 22.5 / 21.6 dB | 4,426 (4,564) / 4,169 (4,305) | 22.0 / 21.9 | 4,352 (4,509) / 4,138 (4,275) | 22.4 / 22.1 | 4,025 (4,169) / 4,205 (4,365) |
| 25 | 50 KB | 19.1 / 18.8 | 4,073 (4,180) / 3,877 (3,996) | 18.9 / 19.0 | 3,977 (4,109) / 3,968 (4,079) | 18.7 / 19.0 | 4,128 (4,248) / 3,850 (3,994) |
| 20 | 50 KB | 15.6 / 15.2 | 2,930 (3,007) / 2,935 (2,997) | 15.5 / 15.6 | 2,834 (2,910) / 2,767 (2,834) | 15.5 / 15.5 | 2,645 (2,703) / 2,664 (2,718) |

**Delivered: 180 of 180 messages, all attachments byte-identical** (net 3,542 bit/s over 286 min of sessions). All 18 runs
`completed` with 10 of 10 delivered, no time box reached (longest run 1,275 s), no `dnc`. Connect 4-15 s. Every run has a
measured S:N.

**Input level (per-run peak from `levels.jsonl`; limit 1,200 mV p-p).** 580-771 mV p-p over the 18 runs, no warning.

- **Against 587 Burst on the same bench at drive 80** (the 587 table above): 587 gave 3,237-3,510 bit/s at 21.4-22.5 dB; 594 gives
  4,025-4,426 at 21.6-22.5 dB, about 20-25 % faster. At 19 dB it is 3,850-4,128 against 3,403-3,506, and at 15 dB 2,645-2,935 against
  2,259-2,643. Phil's email projected 4.1-4.3 kbit/s at about 22 dB for 594; the measured 4,025-4,426 is inside that.
- **The channel again hardly matters at 22 and 19 dB**: all three profiles are within about 10 % of each other with no consistent
  order. At 15 dB MPP is the lowest (2,645 and 2,664) against MPG 2,930 and 2,935, about 9 % (one pair of runs each).
- Measured S:N sits 7.5-8.5 dB under the setting at 30, 6 at 25 and 4.5-5 at 20, as with 587.

#### WGN floor check, `floor-ardop594` (11 Dec 23:39 to 12 Dec about 00:53 UTC)

Phil asked whether measured S:N keeps rising at the top settings or stays near 23-24 dB. White noise, IONOS settings 40/35/30,
2 runs each (6 runs), same drive, bandwidth and recorders as above. No tone check (WGN only). The run sheet (`runs/floor-ardop594.toml`)
said 5 KB x 3 messages, but the message templates were copied from the 50 KB campaign, so **each run sent 10 x Text_50KB**; the
templates governed and the toml was corrected to match what ran.

| IONOS setting | Measured S:N, run 1 / run 2 | Net bit/s (per-message median) |
|---|---|---|
| 40 | 23.49 / 23.41 dB | 6,066 (6,339) / 6,510 (6,836) |
| 35 | 22.44 / 22.44 | 5,990 (6,247) / 6,315 (6,666) |
| 30 | 20.26 / no measurement (run 0006) | 5,875 (6,159) / 6,055 (6,351) |

**Delivered: 60 of 60 messages, all attachments identical** (verified against Text_50KB; net 6,128 bit/s over 55 min of sessions);
all 6 runs `completed`, longest 574 s, connect 4-8 s. IONOS input peaks 607-810 mV p-p.

- **Measured S:N flattens near 23.5 dB at drive 80.** The noise at the receiver was -50.5 dBFS at setting 30, -52.6 at 35 and
  -53.5 at 40, while the signal stayed near -30 dBFS, so each 5-point step in the setting buys less than 5 dB at the receiver
  (measured S:N rises 2.2 dB from 30 to 35 and 1.0 dB from 35 to 40). This is a bench receive-path floor of about
  23.5 dB, and it confirms Phil's 23-24 dB.
- **Caveat.** The 6 Dec 587 Burst WGN sweep reached 28.5 dB at setting 40, but that ran at an effective drive of 90 (see the Decisions
  row about drive). The 5 dB difference is more than the nominal drive difference. The cause was not tested; our inference is that the
  signal level at the receiver sets where the floor sits, and that is an inference, not a measurement.
- Net speed on WGN is 5,875-6,510 bit/s at 20-23.5 dB, against 4.0-4.4 kbit/s on the fading channels at 22 dB.

**Incidents.**
- **Express 1.8.6.6 names the session type "Ardop HF P2P"** in its menu; `winlink_ui.py` needed an alias for it (commit 127905a).
- **Station 2's Winlink callsign had been VE3XZQ** (set for the ULTRA runs, which reject a call from their own callsign) and was set
  back to VA3ZTF before this series.
- **Floor run 0006 has no measured S:N**: the recorders stopped at 00:51 UTC, mid-run.
- **Floor templates carried 50 KB, not 5 KB** (see above); the toml now says what ran.
- No dnc, stall, cut, corrupted or `not_reached` in either campaign. Raw data in `runs/fade-ardop594-50k`, `runs/floor-ardop594` and
  `runs/lvl-ardop594-fade` (run sheets, manifests, `snr.csv`, `levels.jsonl`, console), git-ignored. The ARDOP debug and Winlink logs
  for Phil are kept with the recordings.

### VARA HF 4.9.1 MPP 5 KB re-run, measured S:N (12-13 Dec 2026)

`fade-vara-mpp-5k-rerun`. The 24 Nov MPP 5 KB runs 0005-0008 (`fade-vara-mpp-5k`) have no measured S:N (the transmit log and
recorder were stopped), so the whole MPP 5 KB set was run again at 15, 5 and 0 dB to get measured S:N. The 24 Nov rates stand as
the original data and are not replaced; this section adds the missing measured S:N and a second set of rates.

**Set-up.** VARA HF 4.9.1 (4.09.0001 files), registered at both ends, both stations VA3ZTF, one-way station 2 to 1 through the
relay (drops BUSY, holds the 5-minute timer; label every such result). Winlink Express 1.8.6.6 (24 Nov: 1.8.6.0). MPP at IONOS
settings 15, 5 and 0 dB, 2 runs each (6 runs), Text_5KB x 10 messages, 60-minute time box. IONOS firmware 2.06, **channel set over
USB**, knob on WGN (24 Nov: knob, firmware 2.03). Tone check 12 Dec (`tone-fade-20261212.txt`): WGN 0.0 dB spread; MPP:40 13.6 dB,
1.32 crossings/s. **Station 2's VARA ALC Drive Level is -5 (24 Nov: -3); station 1 stays at -3** (see Incidents). Recorders:
`txcrest-20261213-1255.jsonl` and 9 hourly `listen-20261213-1249-*.json` (kept in `logs/archive/vara-rerun-recordings/`). Runs
13 Dec 15:25 to about 20:35 UTC.

| IONOS S:N | Measured S:N, run 1 / run 2 | Net bit/s (per-message median) | 24 Nov net bit/s (knob, ALC -3) |
|---|---|---|---|
| 15 | 11.83 / 11.69 dB | 626 (760) / 657 (760) | 783 / 762 |
| 5 | 4.64 / 4.32 | 180 (181) / 181 (184) | 220 / 247 |
| 0 | 0.44 / 0.44 | 131 (138) / 134 (138) | 136 / 136 |

**Delivered: 60 of 60 messages, all attachments identical; all 6 runs `completed`, connect 8-9 s.** IONOS input peaks (runner's
per-run peak, runs 0001-0006): 899, 1,035, 1,049, 1,036, 1,012 and 1,049 mV p-p (limit 1,200), none warned.

- **Against the 24 Nov MPP 5 KB runs:** measured S:N is about 1-1.5 dB lower at 15 and 5 dB (11.7-11.8 against 13.0 for the one
  measured 24 Nov MPP run at 15, and 4.3-4.6 against 5.9 at 5) and about 1.5-2 dB lower at 0 dB (0.44 against 1.6-2.6 for MPG and
  MPM; the 24 Nov MPP runs at 0 have no measurement, and the three channels sat within about 1 dB of each other at every other
  setting). Rates are about 15-20 % lower at 15 and 5 dB and equal at 0 dB.
- **Likely cause, inference only:** the transmit level is 2 dB lower (ALC -5 against -3), which would lower the signal at the
  receiver and so the measured S:N, and with it the rate. The bench was not run at -3 on this set to test it, and the channel
  setting path (USB on 2.06 against the knob on 2.03) and Express version also differ.
- Measured S:N still sits under the setting at 15 and 5 dB and just above it at 0 dB.

**Incidents.**
1. **First attempt, 12 Dec 16:06 to 13 Dec about 07:50 UTC: all 6 runs `dnc`** (no connection after 3 calls; IONOS peaks only
   45-80 mV p-p). Operator error: when station 1's Winlink `Vara P2P Remote Callsign` was changed from VE3XZQ (ULTRA leftover) to
   VA3ZTF with a PowerShell regex edit of both `RMS Express.ini` files, the edit swallowed the carriage return and merged the line
   with the next, so `Vara P2P Center Frequency` (7100 / 7100.000) was lost and read 0.000. Winlink then showed "Invalid frequency.
   Enter center frequency in KHz" on every call. Fixed 13 Dec about 12:50 UTC by restoring the frequencies with a line-ending-safe
   edit. Kept on the bench as `fade-vara-mpp-5k-rerun-failed-20261212` (not results). Lesson: edit Winlink inis only with a
   CR-safe regex and check the diff against the backup.
2. **Second attempt, 13 Dec 12:50 UTC: run 0001 connected but the IONOS max-hold read 1,357 mV p-p** (limit 1,200; the 1 Hz
   readings peaked 1,013) at VARA ALC -3. Operator's decision: **station 2's VARA ALC Drive Level lowered from -3 to -5** (only
   station 2 transmits data; `C:\VARA 2\VARA.ini`, backup `VARA.ini.before-alc-5-20261213`), VARA 2 and the relay restarted, run
   sheet re-created. Aborted attempt kept as `fade-vara-mpp-5k-rerun-aborted-20261213`. Max-hold at -5 was 1,071 mV p-p on run
   0001. All results above are at ALC -5 on station 2, so this re-run differs from 24 Nov in level, channel-setting path and Express
   version.
3. Third attempt is the one reported. No stall, cut, corrupted or `not_reached`. Raw data in `runs/fade-vara-mpp-5k-rerun`,
   git-ignored.
