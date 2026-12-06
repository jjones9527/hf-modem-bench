# Results log — Stage 5: ULTRA 0.6.2 (paused)

Part of the [results log](../results-log.md). All times UTC.

## Stage 5: ULTRA (ProjectUltra) 0.6.2-pre-alpha, bring-up, paused (19 Nov 2026)

**Install.** `projectultra-windows.zip` (sha256 1225a638…4e36e) unpacked to `C:\ProjectUltra`;
`ultra_tnc` 0.6.2, commit a18a6b84 (`dirty=true`, built 10 Nov), sha256 eb3eff9d…b0daa9. One
install, two TNCs started by `scripts/windows/hfbench_start_ultra.ps1`: station 1 VA3ZTF, C-Media
(Syba), port 8300; station 2 VE3XZQ, "3- USB Audio Device" (Sabrent), port 8310 through the relay.
`ultra_tnc` speaks VARA's TCP command set (`PUBLIC ON`, `CWID ON`, `COMPRESSION ON`, `BW2750`,
`MYCALL`, `LISTEN ON` all answered OK), so Winlink drives it as a Vara HF P2P session; runner
profile `ULTRA`. Drive: ULTRA's default `--tx-drive 0.50` (each burst normalised to a −6.0 dBFS peak).

**One good run.** `cal-ultra` (WGN 40, 3 × 50 KB, 22:12-22:25 UTC): **3/3 delivered, identical**,
3,550-3,833 bit/s per message (ULTRA's receive side), **1,410 bit/s net**, connect 14 s. Transmit
log (station 2, 259 s of data bursts of 7-18 s): mean −18.7 dBFS, PAPR 11.2 dB at 0.01 %, peak
−6.0 dBFS; short control bursts −12.9 dBFS, PAPR 6.1 dB. With the peak pinned, ULTRA's data runs
about 7 dB under the reference level (about −11.7 dBFS mean on station 2's card), and its maximum
drive (0.70) would still leave about 4 dB; its peaks at 0.50 are about VARA's (−5.4 dBFS), which never
reddened the IONOS. Kept at 0.50 (D5 exception, as VARA); measured S:N would place it.

**Why it was paused: it answers its own signal.** One IONOS in half-duplex mode mixes both
stations onto both outputs, so each station hears itself at the other's level (tone check 1 -> 1
−22.7, 2 -> 1 −22.8 dBFS). ARDOP, VARA HF, Mercury and Data2G ignore their own signal; ULTRA
doesn't. Station 1's debug log: PING heard at 25.3 s -> PONG sent 25.35-27.19 s -> a chirp found
at 28.2 s *inside its own PONG* (SNR 19.7 dB) taken for a new PING -> another PONG, every 3 s
until the process was stopped (the 450 mV p-p the operator saw on the IONOS at 23:15). Earlier the
same mechanism gave `Simultaneous CONNECT with identical callsign VA3ZTF, rejecting` (station 2
hearing its own CONNECT) when both ends ran as VA3ZTF.
- **Workaround tried:** `scripts/windows/ultra_rxmute.py` (pycaw, installed on the bench) mutes each
  station's Windows microphone from ULTRA's `PTT ON` until 0.15 s after `PTT OFF`, as a
  transceiver mutes its receiver. Checked: a muted microphone records digital silence (−240 dBFS)
  and unmutes at once. Measured with only station 1 calling: its own signal reaches its microphone
  0.14-0.30 s after `PTT ON` and ends about 0.1 s before `PTT OFF` is reported, so the 0.15-s tail
  can't clip a reply (the other side's turnaround is ≥ 0.3 s plus 0.14 s of path). (A first 0.6-s
  tail would have clipped about 80 ms of a fast reply: replaced.) With it, a direct connect at WGN 17
  completed in about 11 s; at WGN 7 none in 10 attempts.
- **Other faults, no workaround:** after a failed or abandoned call a TNC stays in CONNECTED or
  CONNECTING and refuses the next `CONNECT` until restarted (retries went on after the host had
  closed its connection); a `DISCONNECT` during the handshake got `WRONG`; one `PTT ON` (station 2,
  192.8 s) had no `PTT OFF`. Recovery now restarts both TNCs (profile `restart`), which works, but a
  sweep can't run unattended on that.

**Bench faults during bring-up (not ULTRA results; folders kept):** `cal-ultra-samecall` (both ends
VA3ZTF); `cal-ultra-stale` (station 1's TNC stuck from the previous attempt, 0 calls answered); one
`sweep-ultra-50k` run dnc (WGN 17, the self-PONG loop). Fixed in the runner along the way:
recovery starts the relay first for relay campaigns; `open_session` clicks again after 20 s;
recovery presses OK on Winlink message boxes (an "Unable to open Vara command port" box had
disabled station 1's windows); `folder_mids` checks the grid's row count against the folder's own
count. **Without that check, recovery would have deleted station 1's Inbox:** with its window
disabled, the Outbox click did nothing and the 1,328 Inbox rows were read as the Outbox. Nothing was
deleted (stopped by hand; Winlink log and message files checked).

**Reported** to the developer, 19 Nov: https://github.com/secup/ProjectUltra/issues/38. ULTRA is
paused until a build addresses the self-echo and the stuck states; next is Aether HF (operator).


## Stage 5b: ULTRA 0.6.4.5-pre-alpha re-test, calibration (5 Dec 2026)

**Build.** ProjectUltra v0.6.4.5-pre-alpha (`ultra_tnc` commit 7c80eba9, `dirty=true`, built 2 Dec 2026),
`projectultra-windows.zip` sha256 `5650e38878f318fc7c0f52455c52bc0ce3d57982c3967c96d5c184490ebc3557` (matches
GitHub's published digest; includes `libz.dll`, which 0.6.4.2 lacked in its first bundles, #39).
Installed in `C:\ProjectUltra`; the 0.6.4.2 install is kept as `C:\ProjectUltra-0.6.4.2`. Same TNC start script
(`hfbench_start_ultra.ps1`), same relay (8320 -> 8310) and `-Relay` campaign. Both ends must run the same build
(0.6.4.3 and earlier don't connect to 0.6.4.4/5). **Development build, labelled as such; the maintainer's
re-test request is on secup/ProjectUltra#38.**

**Calibration run `cal-ultra645-0001`** (WGN 40, 3 x Text_50KB, one-way station 2 -> 1, 15:13-15:20 UTC):
**3/3 delivered, identical**, 2,933 bit/s per message (median), **2,543 bit/s net**, connect 16 s, with **no
mic-mute workaround and no restart** (`ultra_rxmute.py` not running). Measured data S:N **23.8 dB** (41 bursts),
control frames 23.3 dB (`hfbench audio listen-report --energy 2`, recorder `listen-20261205-1447`). 0.6.2 at drive
0.50 gave 1,410 bit/s net on the same setting.
- **Level: drive 0.35, not the default 0.50.** At `--tx-drive 0.50` the first attempt peaked close to 1,200 mV p-p on
  the IONOS Lvl (operator): in 0.6.3 and later each burst is clipped to a per-mode crest factor, so the same peak
  carries 4-6 dB more average power than in 0.6.2/0.6.4.2. The run was stopped at once and the drive set to **0.35**
  (about 3 dB lower, saved in `hfbench\ultra\drive.txt`): **Lvl peaks under 1,000 mV p-p at both stations.** Measured
  S:N 23.8 dB at WGN 40 puts ULTRA about 4-5 dB under the reference level (the reference is about 28-29 dB at
  WGN 40, where Data2G measured 29.4 and VARA HF 25.8 at ALC drive -3). Peak-limited like VARA HF (D5 exception,
  Lvl never red); measured S:N is the axis.
- **Only one connect was exercised.** The 0.6.3 fixes (self-echo, recovery after a failed session, stuck PTT) are
  not yet shown to hold over a sweep. After the run the TNC logs show idle `ChirpSync` rejections (CFO beyond
  +-100 Hz) and one `searchForSync: CURSOR AHEAD OF LIVE` at station 2; none affected a session.

**Bench changes made for this run (recorded, D-rule):**
- Winlink Express 2's **active callsign changed from VA3ZTF to VE3XZQ** (`RMS Express.ini` `[Properties] Callsign=`;
  backup `RMS Express.ini.bak-20261205`). With both ends VA3ZTF, ULTRA rejects the call (own-callsign collision, as in
  Stage 5); VARA-protocol runs of other modems used VA3ZTF at both. Anything that needs VA3ZTF at station 2 must set it
  back.
- Both Winlink installs were still on **Ardop P2P** from the ARDOP stage: killing `ARDOP_Win.exe` made Winlink restart it
  (it held ports 8300/8301 and the sound cards, so ULTRA station 1 could not start). Fixed with `hfbench recover
  --modem ULTRA` (sets the session type and remote callsigns, restarts both TNCs, reopens the sessions).
- **Mercury engines stopped** (both stations) so ULTRA has the sound cards; start them again
  (`hfbench_start_mercury_engine.ps1`) and reopen each Winlink P2P session before any Mercury work.
- The runner's prepare step hit a UIA `COMError` on the first attempt each time and retried on its own (30 s).

## Stage 5c: ULTRA 0.6.4.5-pre-alpha sweeps on white noise (5-6 Dec 2026)

**Build and setup as 5b: ProjectUltra v0.6.4.5-pre-alpha, a development build (D4: label every result as such).**
`ultra_tnc` `--tx-drive 0.35` (Lvl under 1,000 mV p-p at both stations), station 2 callsign VE3XZQ, one-way station 2
-> 1 through the bench relay (`-Relay`; relay label applies to every result here), IONOS WGN, 3 kHz, 2 paths, same
blocked-random order seeds and 60-minute time box as VARA HF, ARDOP, Mercury and Data2G. Nothing changed on the bench
between 5b and these runs. Campaign definitions: `runs/sweep-ultra645-50k.toml`, `sweep-ultra645-5k.toml`,
`crest-ultra645.toml`.

Campaigns: `sweep-ultra645-50k` 16:18-20:07 (5 Dec; WGN 40, 22, 17, 3 replicates, 10 x 50 KB),
`sweep-ultra645-5k` 20:11 (5 Dec) to 23:59 (WGN 17, 12, 7, 2, -2, -5, 3 replicates, 10 x 5 KB),
`crest-ultra645` 00:04-01:11 (6 Dec; 8 settings, one 3 x 5 KB run each, 20-minute box). Recorders:
`listen-20261205-1616` (4 x 150 min), `-2008` (chunks 1-2 used), `-20261206-0003` (chunk 1 used), transmit log
`txcrest-20261205-1616.jsonl`. Measured S:N is `scripts/txlog_snr.py` (the sender's bursts from the transmit log, station
1's recording, noise from the quiet gap after each run); PAPR is `scripts/crest_report.py` (station 2, the data sender,
at 0.01 %). Net bit/s is the message bytes x 8 over the whole session (`hfbench results`); per-message rate is ULTRA's
receive rate for one message. `hfbench results --verify`: **every delivered attachment byte-identical: 90/90 (50 KB),
84/84 (5 KB), 15/15 (crest); 189/189 in all.** No corrupted message, no integrity failure.

### sweep-ultra645-50k (WGN 40, 22, 17; 10 x 50 KB per run)

**90/90 delivered, identical; all nine runs completed 10/10, none time-boxed.** Runs took 20-26 minutes.

| IONOS setting | Measured data S:N | Runs | Delivered | Net bit/s median (range) | Per message median (range) | Connect | PAPR (0.01 %) / data average |
|---|---|---|---|---|---|---|---|
| WGN 40 | 23.8 / 23.8 / 23.8 dB | 0006, 0007, 0008 | 30/30 | **2,710** (2,692-2,835) | 3,408 (2,809-3,748) | 15-16 s | 7.8 dB / -17.0 dBFS |
| WGN 22 | 15.9 / 15.9 / 15.9 | 0002, 0003, 0004 | 30/30 | **2,793** (2,747-2,811) | 3,478 (2,830-3,551) | 16 s | 7.8 / -16.9 |
| WGN 17 | 12.0 / 12.0 / 11.9 | 0001, 0005, 0009 | 30/30 | **2,143** (2,112-2,186) | 2,537 (2,427-2,811) | 19 s | 7.2 / -16.4 |

- The 0.6.4.5 net rate at WGN 40 is 2,710 bit/s (23.8 dB), against 1,410 for 0.6.2 (Stage 5, drive 0.50, one run).
  Calibration (5b) gave 2,543.
- **WGN 40 and WGN 22 are one plateau:** net 2,710 against 2,793 on 7.9 dB more S:N, so ULTRA's top mode is reached by 16
  dB. The setting-to-S:N step is 18 dB on the IONOS dial and 7.9 dB measured: the noise floor at WGN 40 (-52 dBFS) is
  the bench's, not the setting's (the reference level is about 28-29 dB at WGN 40; ULTRA is about 4-5 dB under it).
- **The 40 dB runs vary most from message to message:** per-message rate 2,809-3,748 (standard deviation 262 bit/s) at WGN
  40, 2,830-3,551 (206) at WGN 22, 2,427-2,811 (111) at WGN 17. The sixth message of five of the six runs at WGN 22
  and 40 is the slowest (2,830-2,878), which suggests a message-content effect (not checked) more than a noise one;
  the mode choice at the top of the ladder moves with small changes. The three WGN 40 runs' net (2,692 / 2,835 / 2,710)
  is as spread as the two settings are apart.
- 12 dB measured costs 20-23 % of the net rate (2,143 against 2,710-2,793).

### sweep-ultra645-5k (WGN 17 to -5; 10 x 5 KB per run)

**84 of 180 queued messages delivered, 84/84 identical.** Of 18 runs, 8 completed 10/10, 1 delivered 4 of 10 (0014, `dnc`)
and 9 delivered nothing (`dnc`, 0/10). None was lost to the bench; the campaign recovered after each `dnc`
(Outboxes cleared, both TNCs restarted).

| IONOS setting | Measured data S:N | Runs | Delivered | Net bit/s median (range) | Per message median | Connect | PAPR (0.01 %) / data average |
|---|---|---|---|---|---|---|---|
| WGN 17 | 12.9 / 12.8 / 12.8 dB | 0001, 0004, 0015 | 30/30 | **866** (865-868) | 1,186 (1,181-1,205) | 17 s | 6.2 dB / -15.3 dBFS |
| WGN 12 | 8.0 / 8.1 / 8.0 | 0003, 0006, 0011 | 30/30 | **845** (828-861) | 1,203 (1,030-1,223) | 19-21 s | 6.1 / -15.3 |
| WGN 7 | 3.4 / 3.4 / 3.4 | 0010, 0014, 0016 | 24/30 (0010, 0016 10/10; 0014 4/10 `dnc`) | **353** (170-362) | 431 (382-463) | 18-19 s | 6.0 / -15.2 |
| WGN 2 | 1.0 / 0.7 / 0.7 | 0012, 0013, 0017 | **0/30** (all `dnc`) | 0 | none | 19-40 s | 3.1 / -12.2 |
| WGN -2 | -3.0 / -3.2 / -3.2 | 0002, 0008, 0018 | **0/30** (all `dnc`) | 0 | none | 39-40 s | 3.1 / -12.2 |
| WGN -5 | -5.8 / -6.1 / -6.1 | 0005, 0007, 0009 | **0/30** (all `dnc`) | 0 | none | 39-41 s | 3.1 / -12.2 |

- **Floor: between 0.7-1.0 dB (nothing delivered, 0/3 runs at WGN 2) and 3.4 dB (delivered at WGN 7, 2 runs complete, one
  partial).** The edge is at WGN 7 itself: run 0014 delivered 4 of 10 (462-474 bit/s per message, faster than the
  other two runs' 382-463) and the ARQ session then failed at 14 minutes with two messages stalled; 0010 and 0016
  completed 10/10 in 16.6 and 17.1 minutes. So 3.4 dB measured is a marginal point, not a clean one (2 of 3 runs).
- **The failed runs' data bursts are low-PAPR (3.1 dB, -12.2 dBFS mean):** at WGN 2 and below station 2 sends 20-29 bursts of
  its most robust, constant-envelope-like waveform in 210-280 s (the 6 dB PAPR waveform of WGN 7 and up never appears),
  so the "data S:N" in those rows is that waveform's S:N. At WGN -2 and -5 the TNC still connected (connect step 39-41
  s) and no data message got through. The measured S:N is from the sender's bursts of 2 s and longer, which here
  includes handshake and retries.
- Above the floor the rate ladder is flat then steps down: 1,186 / 1,203 per message at 12.8 and 8.0 dB, 431 at 3.4 dB
  (a 2.8 times drop in 4.6 dB).
- Net bit/s here includes connect (17-21 s) and handover, so it is below the per-message rate (866 against 1,186).

### crest-ultra645 (one 3 x 5 KB run per setting)

Time boxed at 20 minutes, so net bit/s includes the connect and handover and is low; it is here for the PAPR.

| Run | IONOS | Measured S:N | Delivered | Net bit/s (per message) | Connect | Sender PAPR / data average | Replies PAPR / average |
|---|---|---|---|---|---|---|---|
| 0001 | WGN 40 | 25.3 dB | 3/3 | 622 (1,015) | 16 s | 6.3 dB / -15.4 dBFS | 5.2 / -14.4 |
| 0002 | WGN 22 | 17.4 | 3/3 | 618 (1,015) | 16 s | 6.3 / -15.4 | 5.2 / -14.4 |
| 0003 | WGN 17 | 12.8 | 3/3 | 685 (1,182) | 19 s | 6.3 / -15.5 | 5.2 / -14.4 |
| 0004 | WGN 12 | 8.0 | 3/3 | 636 (1,015) | 19 s | 6.0 / -15.2 | 6.1 / -15.3 |
| 0005 | WGN 7 | 3.4 | 3/3 | 338 (400) | 21 s | 6.0 / -15.2 | 6.1 / -15.3 |
| 0006 | WGN 2 | 0.8 | **0 of 2, dnc** | 0 | 21 s | 3.1 / -12.2 | 6.1 / -15.2 |
| 0007 | WGN -2 | -3.1 | **0 of 2, dnc** | 0 | 40 s | 3.1 / -12.2 | 6.1 / -15.2 |
| 0008 | WGN -5 | -5.7 | **0 of 0, dnc** (never started a message) | 0 | 39 s | 3.0 / -12.2 | 3.2 / -12.3 |

15/15 delivered attachments identical. The transmit peak is about 6-7 dB above the mean in every mode ULTRA used, so
the equal-peak picture is: data at -17.0 to -15.2 dBFS mean for the 6-8 dB PAPR waveforms, -12.2 dBFS for the 3.1 dB
one. The 5 KB sweep and crest runs give 1.5 dB more S:N than the 50 KB runs at the same setting (WGN 40: 25.3 dB against
23.8; WGN 22: 17.4 against 15.9; WGN 17: 12.8 against 12.0), because the 5 KB payload is sent with a 6.3 dB PAPR
waveform at -15.4 dBFS where the 50 KB one uses 7.8 dB at -17.0.
Only the waveform differs, not the drive (0.35 throughout).

### Incidents

- **No bench fault.** No run was invalid; no Winlink or relay failure; the runner's per-run `COMError` on the IONOS set
  call (a UIA message from the Winlink prepare step) was logged on every run of the 5 KB sweep and retried on its own as in 5b.
- **`sweep-ultra645-5k-0014` (WGN 7, 3.4 dB): `dnc` at 4 of 10** after 14 minutes, the only partial run; the other two
  WGN 7 runs completed. See the floor discussion above. Recovery deleted 6 Outbox messages; both TNCs restarted.
- **Nine 5 KB and three crest runs `dnc`** at WGN 2, -2 and -5 (0/10 and 0/3 or 0/2); each recovery cleared the
  Outboxes and restarted the TNCs (`restarts.log`; the last, after crest run 0008, at 01:11-01:12 UTC on 6 Dec) and the
  next run started normally.
- **Recorders:** `listen-20261205-1616` ran its four chunks and ended by itself. `listen-20261206-0003` (setting 0, 4 x 150
  min, started with the crest campaign) was ended with `schtasks /end` at 02:33:42 UTC, 35 s after chunk 1 closed (its
  chunk 2 was 34 s old and empty). `listen-20261205-2008` (12 x 150 min) was ended the same way at 03:39:08 UTC, 15 s after
  chunk 3 closed (chunk 4 empty), and `txcrest` (idle since 01:10:52) with it; `hfbench_relay` and the ULTRA TNC tasks were left running.
- The measured S:N for the crest runs at WGN 40-17 comes from `listen-20261205-2008-2` (22:38-01:08) and `listen-20261206-0003-1`.
