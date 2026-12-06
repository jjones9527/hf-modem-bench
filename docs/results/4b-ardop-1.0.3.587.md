# Results log — Stage 4b: ARDOP 1.0.3.587 development build, white noise

Part of the [results log](../results-log.md). All times UTC.

> **Correction (5 Dec 2026): these are legacy-path results, not Burst.** Phil's reading of our logs showed all 36
> sessions on 4-5 Dec ran `BURST-SELECTION Legacy` at `SESSION BW = 2000 HZ`, with the old `ofdm` capability offer
> (not `ofdm2400`) and no Burst bulk frame. Build 587 enables Burst only when Express sends `ARQBW 2400MAX`, and
> Express sends it only when its ARDOP bandwidth is 2400. Ours was 2000 (the Winlink Express 1.8.6.0 default we had
> left "unchanged from 1.0.2.9"), and the host's command overrides the TNC's own setting. So the flat top at about
> 1,108 bit/s, the 22-34 % of Data2G above 4 dB and the S:N that differs by frame type are the old 2000 Hz path, not
> Burst. What stands: the old path works (291/291 attachments identical) and its weak-signal floor. What does not:
> any statement about Burst, or about 587's progress at good S:N. Our run checks did not read the log's
> `BURST-SELECTION` line. **Fix:** Phil's Express patch (`Express_13.zip`: patched `RMS Express.exe` plus DLLs),
> then Settings -> ARDOP TNC Settings -> maximum bandwidth 2400 Hz, and Max BW 2400 on the session screen. Re-run
> with 588 or the current build: calibration, then WGN 40, 12, 2 and -2, then the sweeps if Burst shows. Not yet done
> (the bench is busy with the ULTRA 0.6.4.5 sweeps). The numbers below are kept, labelled "2000 Hz legacy path".

## Stage 4b: ARDOP 1.0.3.587 development build on white noise (4-5 Dec 2026)

**Build.** A development build Phil sent on 3 Dec 2026 (his latest of that day; no commit hash given).
`ARDOP_Win.exe` sha256 `804f8882ef5b411e8430d9397e6650e673f7d1519b598dedc563e9991bd525b2` (bench folder
`hfbench\ardop-20261204`); the TNC's log line reads "ARDOP version 1.0.3.0.587", called **1.0.3.587** here.
**Development build, not published (D4): label every result as such.** Swapped into both Winlink installs by
`scripts/windows/hfbench_ardop_swap.ps1 -Build b587`. `ARDOP_Win TNC.ini` unchanged (DriveLevel 90 / 75), so the
levels are those of 1.0.2.9 and 1.0.3.3. No relay (ARDOP is not VARA-protocol). One-way 2 -> 1, VA3ZTF to
VA3ZTF as for 1.0.3.3, 3 replicates per setting, 60-minute time box. IONOS WGN, 3 kHz, 2 paths as in Stage 1.
Campaign definitions: `runs/smoke-ardop587.toml`, `smoke-ardop587b`, `sweep-ardop587-50k`, `sweep-ardop587-5k`,
`crest-ardop587` (the 5 KB sweep is 1.0.2.9's sweep, knee and low points in one; WGN -10 left out).

Campaigns: `smoke-ardop587` 11:20-11:34, `smoke-ardop587b` 11:54-12:08, `sweep-ardop587-50k` 12:10-20:35 (4 Dec),
`sweep-ardop587-5k` 20:38 (4 Dec) to 09:59 (5 Dec), `crest-ardop587` 10:02-11:32 (5 Dec). Recorders:
`listen-20261204-1118` (60 min), `-1208` (4 x 150 min), `-2036` (6 x 150 min, ended after chunk 6),
`txcrest-20261130-1307.jsonl`. Measured S:N is `scripts/txlog_snr.py` (transmit log, station 1's recording, noise from
the quiet gap after each run); PAPR is `scripts/crest_report.py` (station 2, the data sender, at 0.01 %).
`hfbench results --verify`: **every delivered attachment byte-identical** (smoke 3/3 and 3/3, 50 KB 88/88,
5 KB 178/178, crest 19/19; 291/291 in all). No corrupted message, no integrity failure.

### Smoke (WGN 40, 3 x 50 KB)

| Run | Measured S:N | Delivered | Net bit/s (per message) | Connect | Data average / PAPR |
|---|---|---|---|---|---|
| smoke-ardop587-0001 | 24.3 dB | 3/3, identical | 1,185 (1,372) | 9 s | -16.5 dBFS / 6.8 dB |
| smoke-ardop587b-0001 | 24.3 dB | 3/3, identical | 1,170 (1,442) | 8 s | -16.5 dBFS / 6.9 dB |

The first run is repeated because the operator missed the IONOS Lvl peak while it ran; on the repeat he watched it,
**peak under 1,000 mV p-p**. Data peaks reach -9.7 dBFS digital at this setting.

### sweep-ardop587-50k (WGN 40, 22, 17; 10 x 50 KB per run)

**88/88 attempted messages delivered, all identical.** Two runs hit the 60-minute box at 9 of 10 (0002 at WGN
40, 0008 at WGN 17; 0008 also had one cut message); the other seven completed. Net bit/s is the figure for these
(per-message median in brackets); S:N per run in run order.

| IONOS setting | Measured data S:N | Runs | Delivered | Net bit/s median (range) | Per message median | Connect | PAPR (0.01 %) |
|---|---|---|---|---|---|---|---|
| WGN 40 | 24.3 / 25.1 / 24.3 dB | 0002, 0003, 0005 | 29/29 (0002 time-boxed 9/10) | **1,108** (841-1,159) | 1,244 (1,199-1,321) | 4-12 s | 6.9-9.1 dB |
| WGN 22 | 16.4 / 16.4 / 16.5 | 0001, 0007, 0009 | 30/30 | **1,114** (1,112-1,308) | 1,209 (1,204-1,474) | 4-8 s | 6.9-9.1 |
| WGN 17 | 11.9 / 12.1 / 12.7 | 0004, 0006, 0008 | 29/29 (0008 time-boxed 9/10) | **967** (829-1,077) | 1,156 (1,133-1,196) | 4-7 s | 9.1 |

For 1.0.3.3 the same settings gave 1,110 / 1,107 / 1,041 net (stage 4; its measured S:N was never computed).

### sweep-ardop587-5k (WGN 17 to -5; 10 x 5 KB per run)

**178/178 of the attempted messages delivered, all identical.** Of 21 runs, 15 completed 10/10, 5 hit the box
(0002, 0003, 0006, 0008, 0010: 4-8 of 10; WGN -2 and -5 only) and one was `dnc` (0016, WGN -2: 2 delivered, 2
stalled when the ARQ session failed). None was lost to the bench. S:N per run in run order.

| IONOS setting | Measured data S:N | Runs | Delivered | Net bit/s median (range) | Per message median | Connect | PAPR (0.01 %) |
|---|---|---|---|---|---|---|---|
| WGN 17 | 12.0 / 12.1 / 12.1 dB | 0007, 0011, 0013 | 30/30 | **606** (605-623) | 818 (817-819) | 4-8 s | 8.7 dB |
| WGN 12 | 7.5 / 9.2 / 9.2 | 0009, 0017, 0019 | 30/30 | **474** (446-509) | 615 (571-817) | 4-5 s | 8.7 / 6.3 / 6.3 |
| WGN 7 | 4.5 / 4.5 / 4.5 | 0004, 0018, 0021 | 30/30 | **294** (292-298) | 327 (325-337) | 4-5 s | 5.5 |
| WGN 2 | 0.2 / 0.2 / 0.3 | 0014, 0015, 0020 | 30/30 | **157** (156-158) | 166 (160-167) | 4-5 s | 4.7 |
| WGN 0 | -4.5 / -4.0 / -4.0 | 0001, 0005, 0012 | 30/30 | **123** (123-124) | 137 | 4 s | 6.9 |
| WGN -2 | -2.0 / -5.5 / -5.9 | 0003, 0008, 0016 | 16/18 (0003 8/8 and 0008 6/6 time-boxed; 0016 `dnc`, 2 of 4) | **58** (41-79) | 65 (64-94) | 4 s | 3.1 / 6.3 / 6.9 |
| WGN -5 | -4.9 / -5.0 / -5.1 | 0002, 0006, 0010 | 12/12 (all time-boxed at 4/10) | **39** (39-39) | 45 (44-47) | 4-7 s | 3.2 |

**The measured S:N follows the waveform, as in 1.0.2.9** (Stage 1: "Measured data S:N depends on ARDOP's frame
type"). The same setting gives different S:N when ARDOP picks a different frame type, and the PAPR and average
level in the table show which: at WGN 12 the 7.5 dB run (0009) used the 8.7 dB-PAPR waveform of the WGN 17 runs and
the 9.2 dB runs a 6.3 dB one; at WGN -2, 0003 sent 4FSK (PAPR 3.1, average -9.2 dBFS, -2.0 dB) and 0008 (6.3 dB
PAPR) and 0016 (6.9 dB, the waveform that carried WGN 0 at -4.0 dB) the weaker ones (-5.5, -5.9 dB). Station 2's debug log for
4 Dec shows 16QAM.2000.100 again beside the OFDM.2000.R35 and OFDM.x.R12.G6.S frames of 1.0.3.3, and 4FSK.500.100
and .100S control and fallback frames. Read S:N points as "this waveform at this S:N", not as a clean sweep.

### crest-ardop587 (one 3 x 5 KB run per setting)

Time boxed at 20 minutes, so net bit/s includes the connect and handover and is low; it is here for the PAPR.

| Run | IONOS | Measured S:N | Delivered | Net bit/s (per message) | Connect | PAPR / data average |
|---|---|---|---|---|---|---|
| 0001 | WGN 40 | 24.7 dB | 3/3 | 458 (827) | 4 s | 8.7 dB / -14.8 dBFS |
| 0002 | WGN 22 | 18.6 | 3/3 | 505 (856) | 4 s | 6.3 / -12.4 |
| 0003 | WGN 17 | 14.1 | 3/3 | 454 (615) | 4 s | 6.3 / -12.4 |
| 0004 | WGN 12 | 8.0 | 3/3 | 372 (827) | 8 s | 8.7 / -14.8 |
| 0005 | WGN 7 | 2.9 | 3/3 | 238 (441) | 4 s | 6.9 / -12.9 |
| 0006 | WGN 2 | 0.1 | 3/3 | 145 (156) | 4 s | 4.7 / -10.7 |
| 0007 | WGN -2 | -5.8 | **0 of 2, dnc** | 0 | 4 s | 6.8 / -12.9 |
| 0008 | WGN -5 | -4.9 | 1 of 1, time-boxed (1 cut) | 29 (48) | 4 s | 3.2 / -9.3 |

19/19 delivered attachments identical. The highest peak is about -6 dBFS digital (8.7 dB above -14.8, 9.1 above
-15.2), as 1.0.3.3 (-6.1) and under 1.0.2.9's 16QAM (-5.5); the drive was not changed.

### Incidents

- **Smoke run missed by the operator** (Lvl peak): repeated as smoke-ardop587b, see above.
- **crest-ardop587-0007 `dnc`** at WGN -2 (-5.8 dB): no message delivered, two stalled; the campaign recovered
  and ran 0008 (the campaign's last run ended with a recovery that deleted 3 Outbox messages and quarantined one partial).
- **crest-ardop587-0008** time-boxed after one message, at WGN -5 (-4.9 dB).
- **sweep-ardop587-5k-0016** `dnc` at WGN -2 (-5.9 dB) after 2 messages. No bench fault in the 5 KB sweep.
- Time boxes: 50 KB runs 0002 and 0008 at 9/10; 5 KB runs 0002, 0003, 0006, 0008, 0010 (WGN -2 and -5).
- Recorders: `listen-20261204-1208` finished its 4 chunks by itself; `listen-20261204-2036` and `txcrest` were
  ended with `schtasks /end` after chunk 6 of 2036 had closed (11:36 UTC; nothing open was cut, chunk 7 never
  recorded). A further recorder, `listen-20261205-1000` (setting 0, 4 x 150 min, started 10:00 with the crest
  campaign), was still running when this was written (chunk 1 ends 12:30); the crest S:N here comes from
  `listen-20261204-2036-5/6` instead.

### Comparison with ARDOP 1.0.3.3 and 1.0.2.9 at matching measured S:N

1.0.3.3 ran the 50 KB sweep only and its S:N was not measured, so it is compared by setting (same drive, but a
different waveform changes the S:N at the setting). 1.0.2.9 is Stage 1's measured table.

| Measured data S:N | 1.0.2.9 net bit/s | 1.0.3.587 net bit/s | Note |
|---|---|---|---|
| 21.9 dB vs 24.3-25.1 | 1,259 (50 KB, 30/30, 16QAM.2000) | 1,108 (50 KB) | 587 is 12 % slower at its WGN 40, on 2-3 dB more S:N |
| 15.4 vs 16.4 | 999 (20/22, 2 corrupt) | 1,114 (30/30) | 587 faster, no corruption |
| 10.8 vs 11.9-12.7 (50 KB) | 552 (time-boxed 6/10) | 967 (29/29, 1 box at 9/10) | 1.75 times |
| 10.8 vs 12.1 (5 KB) | 499 | 606 | 21 % more, 1.3 dB more S:N |
| 6.7 vs 7.5-9.2 | 206 | 474 (446-509) | about 2.3 times |
| 3.1 vs 4.5 | 143 | 294 | about 2 times, 1.4 dB more S:N |
| -0.8 / -1.8 vs 0.2 | 79 (4FSK) / 69 | 157 | about 2 times |
| -2.9 vs -4.0 | 69 (21/21) | 123 (30/30) | 1.8 times, at 1.1 dB less S:N |
| -6.0 vs -5.0 | nothing delivered (WGN -5) | 39 (12/12, time-boxed at 4/10) | 587 delivers where 1.0.2.9 does not |

**Lowest S:N delivering: -5.9 dB** (5 KB sweep run 0016, WGN -2, 2 messages before `dnc`); -5.5 dB (run 0008, 6
messages), -5.0 dB (WGN -5, all three runs delivered 4 of 4). 1.0.2.9's cliff lay between -2.9 dB (all delivered)
and -6.0 dB (none); 1.0.3.587 delivers there, about 3 dB lower on S:N at the same setting. The one waveform-dependent
caveat: at the same setting 587's weaker OFDM waveforms measure up to 4 dB under the setting where its 4FSK measures 0 dB.
At the top of the range it is slower than 1.0.2.9's 16QAM at its ceiling (1,108 vs 1,259 net), the only point
where 1.0.2.9 is ahead; by setting it is level with 1.0.3.3 at WGN 40 and 22 (1,108 vs 1,110; 1,114 vs 1,107) and
7 % lower at WGN 17 (967 vs 1,041, which includes a time-boxed run).

Stage 4b result: **1.0.3.587 (dev), ARDOP WGN: smoke 24.3 dB 1,185 bit/s net; 50 KB 967-1,114 net bit/s at 12-16 dB;
5 KB 606 / 474 / 294 / 157 / 123 / 39 bit/s net at 12 / 8 / 4.5 / 0.2 / -4 / -5 dB; 291/291 delivered attachments identical;
lowest S:N delivering -5.9 dB.**

## Stage 4c: ARDOP 1.0.3.587 at 2400 Hz, Burst mode re-run (6 Dec 2026)

Why: the 4-5 Dec runs above were all 2000 Hz legacy mode (see the correction at the top). This stage repeats them with Burst enabled.

**Bench changes (all recorded here and in `docs/test-plan.md`, Decisions):**
- **Express 1.8.6.0 -> 1.8.6.5** in both installs (`C:\RMS Express`, `C:\RMS Express 2`), Phil's patch `Express_13.zip` (patched `RMS Express.exe` plus ten DLLs), applied with `hfbench_express_swap.ps1 apply -Label express-1.8.6.5-phil`; the 1.8.6.0 originals are in each install's `backup-1.8.6.0`, the inis were copied to `RMS Express.ini.before-express13-20261206-*.bak`.
- **`Ardop P2P Channel Bandwidth=2000` -> `2400`** in both `RMS Express.ini` (this is what Express sends as `ARQBW`; the TNC's own `ARQBandwidth=2400MAX` was already set and is overridden by the host). The session window shows Max BW 2400.
- **Station 2 `Callsign=VA3ZTF`** again (as in all earlier ARDOP stages); the ULTRA setting VE3XZQ is kept as `RMS Express.ini.ultra-ve3xzq-20261206.bak`.
- **ARDOP `DriveLevel` 90 -> 86**, both stations (`ARDOP_Win TNC.ini`). Reason: at 90 the IONOS Lvl peaked just over 1,000 and reached about 1,100 mV p-p (limit 1,200, D5), so Burst frames peak higher than the legacy ones (legacy data peaks -9.7 dBFS digital, Lvl under 1,000). At 75 the peaks were under 500 mV p-p (digital -13.5 dBFS, 7.5 dB lower than at 90: DriveLevel is not linear); at 86 the operator read about 850 mV p-p. **Caveat:** the transmit log's digital peaks at 86 equal those at 90 (about -6.0 dBFS on the connect frames, data-frame mean about -13.3 dBFS at station 2), so the 86 vs 90 difference in Lvl is not explained by the log; the sweeps' own transmit log (txcrest) records the peaks for every run.
- IONOS firmware 2.06 (flashed earlier the same day, see Decisions); `hfbench` IONOS client updated for 2.06's reply format (debug lines before the `OK`, an `ACK ... OK|ERROR` line after it).
- An edit of `DriveLevel` in the ini is lost if the TNC is running (it rewrites the file on exit): set it with Winlink and both TNCs closed, or in the TNC's settings window.

**Burst confirmed.** TNC log, both stations, smoke runs: `BURST-SELECTION Armed` then `Burst <id>`, `BURST-STREAM-*` frames; the connection line still reads `SESSION BW = 2000 HZ` and Burst is selected after probing. The 4-5 Dec sessions read `BURST-SELECTION Legacy` and had no Burst frame.

**Smoke runs** (WGN 40, 3 x 50 KB, one-way 2 -> 1, per-message rate from the receiving Winlink; all 3 of 3 delivered):

| Campaign | DriveLevel | Per-message rate (bit/s) | Note |
|---|---|---|---|
| smoke-ardop587-bw2400 | 90 | not run | aborted: two attempts imported its message IDs before Winlink was up; station 1 then rejected the 3 messages as duplicates, so every session connected, exchanged proposals and closed |
| smoke-ardop587-bw2400b | 90 | 6,745 / 8,432 / 8,439 | operator missed the Lvl peak |
| smoke-ardop587-bw2400c | 90 | 6,132 / 7,666 / 7,671 | Lvl peaks about 1,100 mV p-p |
| smoke-ardop587-bw2400d | 90 -> 75 | 7,331 / 4,819 / 6,889 | drive changed by hand mid-session |
| smoke-ardop587-bw2400e | 75 | 5,529 / 6,883 / 6,889 | Lvl peaks under 500 mV p-p |
| smoke-ardop587-bw2400f | 86 | 6,745 / 8,432 / 8,439 | Lvl peaks about 850 mV p-p |

For scale: the legacy 587 smoke runs gave 1,185 / 1,170 bit/s net (1,372 / 1,442 per message). A new campaign name is needed to repeat a run (fresh message IDs).

**Sweeps** (started 6 Dec, `ardopwatch-587bw.sh`): `sweep-ardop587-50k-bw2400` (WGN 40, 22, 17; 3 x 10 x 50 KB), `sweep-ardop587-5k-bw2400` (WGN 17, 12, 7, 2, 0, -2, -5; 3 x 10 x 5 KB), `crest-ardop587-bw2400` (8 settings, 3 x 5 KB), same order seeds and 60-minute time box as 4b. Results to follow.

### Results (campaigns finished 23:04 UTC, 6 Dec 2026)

Setup as above: Express 1.8.6.5, Ardop P2P bandwidth 2400, ARDOP 1.0.3.587, DriveLevel 86, no relay, one-way 2 -> 1,
60-minute time box (no run reached it), IONOS firmware 2.06 (knob still the channel authority). Campaigns: `sweep-ardop587-50k-bw2400`
(started 15:01 UTC), `sweep-ardop587-5k-bw2400` (17:21), `crest-ardop587-bw2400` (22:15). `hfbench results --verify`
on the bench machine, S:N from `scripts/txlog_snr.py` (transmit log `txcrest-20261206-1404` plus listen recordings
`listen-20261206-1459` and `-1720`), PAPR from `scripts/crest_report.py`.

**Burst confirmed.** The TNC debug logs of both stations hold 38 sessions in the three campaigns (9 + 21 + 8), each with
`BURST-SELECTION Armed` (station 1) / `Probing` (station 2) followed by `Burst <id>` (38/38) and `BURST-STREAM-*` frames;
no `Legacy`. The connect line still reads `SESSION BW = 2000 HZ`, as in the smoke runs.

**Delivery: 324/324 attempted messages delivered, all 324 attachments byte-identical** (90/90, 210/210, 24/24; no
corrupted, stalled, cut or incomplete message; all 38 runs `completed`, none time-boxed, no `dnc`).

#### sweep-ardop587-50k-bw2400 (WGN 40, 22, 17; 10 x 50 KB per run)

| IONOS setting | Measured data S:N | Runs | Delivered | Net bit/s median (range) | Per message median (range) | Connect | PAPR (0.01 %) / data average |
|---|---|---|---|---|---|---|---|
| WGN 40 | 28.5 / 28.5 / 28.5 dB | 0002, 0003, 0005 | 30/30 | **5,494** (5,198-5,776) | 6,367 (5,968-6,487) | 5-8 s | 7.9 dB / -14.2 dBFS |
| WGN 22 | 19.2 / 19.2 / 19.2 | 0001, 0007, 0009 | 30/30 | **4,932** (4,738-4,946) | 5,530 (5,527-5,533) | 4-12 s | 7.9 / -14.2 |
| WGN 17 | 15.7 / 15.7 / 15.7 | 0004, 0006, 0008 | 30/30 | **3,838** (3,699-3,855) | 4,162 (4,117-4,163) | 4-9 s | 6.8 / -13.0 |

For the legacy 2000 Hz path of the same build (Stage 4b above): 1,108 / 1,114 / 967 bit/s net at 24.3 / 16.4 / 11.9 dB.
Burst is about 5.0x, 4.4x and 4.0x of that at these settings. The measured S:N at the same IONOS setting is higher than in
4b (WGN 40: 28.5 vs 24.3 dB; WGN 17: 15.7 vs 12.0 dB): the waveform differs (Burst data frames, DriveLevel 86 instead of
90, mean level -14.2 / -13.0 dBFS), and measured S:N depends on the waveform (Stage 1), so compare at equal measured S:N, not by setting.

#### sweep-ardop587-5k-bw2400 (WGN 17 to -5; 10 x 5 KB per run)

| IONOS setting | Measured data S:N | Runs | Delivered | Net bit/s median (range) | Per message median (range) | Connect | PAPR (0.01 %) / data average |
|---|---|---|---|---|---|---|---|
| WGN 17 | 15.8 / 15.8 / 15.8 dB | 0007, 0011, 0013 | 30/30 | **2,505** (2,488-2,523) | 3,440 (3,435-3,606) | 4 s | 6.6-6.7 dB / -12.9 dBFS |
| WGN 12 | 12.0 / 11.9 / 12.0 | 0009, 0017, 0019 | 30/30 | **1,804** (1,795-1,919) | 2,483 (2,401-2,485) | 4 s | 5.6 / -11.9 |
| WGN 7 | 7.5 / 7.7 / 7.5 | 0004, 0018, 0021 | 30/30 | **1,244** (1,138-1,415) | 1,716 (1,676-1,901) | 4-5 s | 5.1-5.4 / -11.3 to -11.6 |
| WGN 2 | 2.9 / 2.8 / 2.8 | 0014, 0015, 0020 | 30/30 | **729** (614-750) | 801 (794-1,001) | 4-8 s | 5.0 / -11.2 |
| WGN 0 | 1.0 / 0.9 / 1.0 | 0001, 0005, 0012 | 30/30 | **618** (617-643) | 729 (723-783) | 4-8 s | 4.8 / -10.9 |
| WGN -2 | -0.9 / -0.9 / -0.9 | 0003, 0008, 0016 | 30/30 | **315** (285-350) | 385 (382-402) | 4 s | 4.7 / -10.9 |
| WGN -5 | -3.9 / -3.9 / -3.8 | 0002, 0006, 0010 | 30/30 | **233** (229-241) | 286 (270-289) | 4-8 s | 4.7 / -10.9 |

Compared at about the same measured S:N, legacy 4b gave 606 bit/s at 12.0 dB, 294 at 4.5, 157 at 0.2, 123 at -4.0;
here 1,804 at 12.0 dB, 729 at 2.9, 618 at 1.0 and 233 at -3.9 dB. Every run, even at WGN -5, delivered 10/10 inside the
time box (4b: 4-8 of 10 at WGN -2 and -5, with one `dnc` at -2). Station 2's mean level steps down with S:N
(-14.2 to -10.9 dBFS) as ARDOP moves to lower-order frames. The lowest settings (WGN -2, -5) read -0.9 and -3.9 dB: the 4b
legacy runs at the same settings read -2 to -5.9 dB, but with different waveforms.

#### crest-ardop587-bw2400 (one 3 x 5 KB run per setting)

Time boxed at 20 minutes; the net bit/s includes the connect and handover and is lower than the sweeps'.

| Run | IONOS | Measured S:N | Delivered | Net bit/s (per message) | Connect | PAPR / data average |
|---|---|---|---|---|---|---|
| 0001 | WGN 40 | 29.4 dB | 3/3 | 2,350 (4,236) | 8 s | 7.0 dB / -13.2 dBFS |
| 0002 | WGN 22 | 20.4 | 3/3 | 2,040 (3,791) | 12 s | 6.7 / -12.9 |
| 0003 | WGN 17 | 16.5 | 3/3 | 1,897 (3,430) | 8 s | 5.9 / -12.2 |
| 0004 | WGN 12 | 11.7 | 3/3 | 1,545 (2,770) | 8 s | 5.6 / -11.9 |
| 0005 | WGN 7 | pending | 3/3 | 1,011 (1,715) | 12 s | 5.1 / -11.3 |
| 0006 | WGN 2 | pending | 3/3 | 520 (960) | 4 s | 4.9 / -11.0 |
| 0007 | WGN -2 | pending | 3/3 | 330 (437) | 4 s | 4.8 / -10.9 |
| 0008 | WGN -5 | pending | 3/3 | 187 (243) | 8 s | 4.7 / -10.9 |

24/24 delivered attachments identical. S:N for 0001-0004 is from the tail of `listen-20261206-1459-3` (4-5 blocks per run: indicative, +/- 1 dB;
the sweeps' S:N at the same setting is 0.9-1.7 dB lower for WGN 40, 22 and 17). Runs 0005-0008 fall inside recordings that
were still open when this was written (`listen-20261206-1459-4`, `-1720-3`, `-2213-1`, each of 150 minutes, ending
00:43-01:00 UTC 7 Dec): **S:N for 0005-0008 pending** (run `scripts/txlog_snr.py` on the campaign when they close, then update this table).

#### Transmit peaks (D5 limit 1,200 mV p-p on the IONOS Lvl)

The IONOS Lvl is read by eye and is not logged, so no Lvl reading exists for these runs; the operator's check at DriveLevel 86
was about 850 mV p-p (smoke f). What the transmit log gives is the digital peak at the sound-card output: the highest
sample in each run is **-5.4 to -6.1 dBFS at both stations, every run** (50 KB sweep -5.85 to -6.02; 5 KB sweep -5.43 to
-6.06, the highest at WGN -5 and -2; crest -5.56 to -6.13). That is the same peak as the connect frames at DriveLevel
86 and 90 in the smoke logs (about -6.0 dBFS): the peak level does not change with the data waveform, only its mean does (so the PAPR
falls from 7.9 dB at WGN 40 to 4.7 dB at WGN -5 at nearly constant peak). The highest peak (-5.4 dBFS) is 0.6 dB above the -6.0 dBFS of the smoke runs; if Lvl follows the digital peak linearly
that is about 910 mV p-p against 850. No run is near 1,200 mV p-p, but this is inferred from the log, not read.

#### Incidents

- No `recover` call, no duplicate-message reset, no stall, no cut, no corrupted or incomplete message. 38/38 runs `completed`.
- The routine `(ui call returned COMError)` lines in each console (9, 21 and 8, one per run) and one `prepare attempt 1 failed ... retrying in 30 s` in each of the two sweeps' consoles; no run was lost.
- Recorders: the three listen recordings (`1459`, `1720`, `2213`, 150-minute chunks) and `txcrest-20261206-1404` were
  still running when this was written (23:10 UTC); none was ended, so no open chunk was cut.
