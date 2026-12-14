# Test plan (revised 13 Nov 2026, updated 15 Nov 2026)

This revises the staging in [test-protocol.md](test-protocol.md) §6 using what the
ARDOP campaigns of 10–13 Nov taught us (see [results-log.md](results-log.md)). Items
marked **Decision** need the operator's choice before the work that depends on them.

## What the comparison has to answer

1. **Speed in good conditions:** the highest sustained goodput each modem reaches
   at the best S:N the bench can provide (WGN, and the mild fading profile MPG).
2. **Robustness in challenging conditions:** how goodput and reliability fall as
   S:N drops and fading gets harsher. Specifically:
   - the S:N where each modem stops delivering reliably (its *knee*);
   - how it behaves on MPM, MPP and MPD;
   - whether it ever passes bad data or stalls instead of failing cleanly.

## What changes, and why

| Change | Reason (from the ARDOP campaigns) |
|---|---|
| **One-way workload**: 10 messages per run over one fixed path; from 13 Nov, station 2 (Sabrent playback) → station 1 (Syba capture) | Two-way runs mixed two unequal hardware paths. One failure ended the session for both directions. |
| **Automatic recovery on for every campaign** (`--recover`) | Failures are routine near a modem's limit. Without recovery every failure stopped the bench until the operator reset it. Tried and working (oneway28r: 2 unattended recoveries, about 85 s each). |
| **Reliability is measured per message**, not per run | At 9% message failure a 10-message run completes only about 4 times in 10. *Completed runs* hides how much got through. |
| **Goodput from the receiving station's log** | The sender's log adds about 20 s of handover per message, about 10% low. This was found on 13 Nov, after it looked like a 10% difference between directions. |
| **Net throughput** as a headline metric | It includes the cost of failures. ARDOP 16QAM at about 18 dB is 25% faster per message than 8PSK at about 15 dB, but nets about the same. |
| **Delivered-data check** against the original payload | Winlink caught every ARDOP corruption, but that has only been checked through its log. A modem that passes bad data through every check would only show up this way. |
| **The S:N axis is the measured data S:N**, not the IONOS setting | At cal7, data S:N ≈ setting − 7 to −10 dB, and it flattens out near the bench ceiling. |
| **Partials are kept and checked** after every failed message | `scripts/check_partial.py` tells corruption from a stall and locates the bad bytes. |

## Metrics (per run, per message and per test point)

| Metric | Definition |
|---|---|
| **Goodput per message** | Compressed bytes (`FC EM`) × 8 ÷ transfer time from the **receiver's** log ("Receiving" → "received"). Report the median and range per point. |
| **Net throughput** | Compressed bytes delivered × 8 ÷ total session time, failed sessions included, recovery time excluded. Measures speed and robustness together. |
| **Message success rate** | Messages delivered ÷ messages attempted (offered by the sender). Failures are split by type: *corrupted* (checksum or decompress error), *stall* (no progress, ARQ timeout), *link lost*, *timeout* (run time limit). |
| **Knee** | The lowest measured S:N with message success ≥ 90%, and with net throughput still at least 10% of the modem's best. |
| **Data integrity** | SHA-256 of every delivered attachment against the payload file. Any mismatch is reported as a headline finding. |
| **Speed level / mode** | ARDOP: from its debug log. VARA-type modems: from their own logs where available. |
| **Crest factor and IONOS Lvl** | Recorded per modem. The Lvl must never go red. |

Report n, median and range for every point. Use 3 replicates on the coarse pass
and 5 near the knee.

## Run length at low S:N (D3, decided 13 Nov 2026)

At 10 × 42 KB per run, a modem running at 300 bit/s needs about 3 hours per run.
Below about 95 bit/s not even one message fits in an hour. Two rules handle this.
The full wording is in [test-protocol.md](test-protocol.md) §4.

1. **Every run is time-boxed at 60 minutes** (`time_box_minutes = 60`; the 90-minute
   abort rule stays as a safety net). At the box the runner ends the session and
   records outcome **`timeboxed`** with the messages delivered. This is not a failure.
2. **Below 10 dB measured data S:N the small payload set `Text_5KB` is used**
   (10 × 5,120 bytes, the first 5,120 bytes of each Text_50KB file). At each modem's
   10 dB point the run is made with **both** sets, so the curves can be joined.

## Bench

- **Measured ceiling:** data S:N about 22 dB with the current adapters (WGN 40 on the
  2 → 1 path, 14 Nov; first estimated at 18–20 dB from WGN 28). The bench
  floor is 32 dB below the reference, and the 16QAM MER on Sabrent paths is 13–19 dB
  and varies. That's enough for ARDOP's top mode. It probably caps VARA HF below
  its fastest levels, which would understate exactly the "good conditions" answer.
- **D1 (decided 13 Nov): keep the current adapters.** No second adapter is available.
  The ceiling is a stated bench limit: every chart marks the highest data S:N the
  bench reached, and the report says the fastest modes may be capped by it. The
  data direction is station 2 (Sabrent playback) → station 1 (Syba capture) from 13 Nov,
  when the Sabrent's capture was degrading. The
  16QAM path check before each campaign records the Sabrent's state that day.
- Turn off USB selective suspend (still on).
- **Level policy (D5, decided 13 Nov):** set each modem so its **average** power at the IONOS
  matches the reference, which is what the IONOS S:N setting assumes, while keeping
  the Lvl meter out of the red. Record the crest factor. Modems with high peaks then
  get no S:N advantage from a hotter average, and the real-transmitter caveat about
  peak power stays in the report.

## Stages and order

**Stage 0: tooling (before the next campaign)**

1. Per-message results from **both** stations' logs: receiver-side goodput,
   failure type, and net throughput per run.
2. Delivered-attachment SHA-256 check at the receiving station after each run.
3. **Done 13 Nov:** `audio listen-report --runs CAMPAIGN` measures each run's S:N
   over its own window and setting. Transmissions are found from the audio energy
   by default (any modem), with ARDOP's PTT log as a cross-check.
   - **Validation:** on oneway28r, energy keying gave 18.3 dB against 18.4 dB from
     ARDOP's PTT, with burst starts within 0.06 s. In one run, gaps in ARDOP's PTT
     record around midnight made PTT keying read −10.7 dB.
   - **Limit:** synthetic tests hold within 1 dB down to **0 dB**. On the bench,
     energy keying still matched ARDOP's PTT at **−1.8 dB** (sweep-ardop-5k, WGN 2).
     Below about −2 dB, ARDOP uses its PTT log. Other modems use their received
     signal level from the higher-S:N points of the same campaign, minus the
     noise floor measured at the setting (idle periods, always measurable).
   - **The IONOS setting is not linear in noise (found 14 Nov).** The received signal
     level is constant within 1.6 dB across settings, but each 5 dB step down in the
     setting adds only 3.6–4.3 dB of noise, and less below WGN 2 (noise floor at WGN
     2 / −5 / −10: −28.3 / −24.4 / −22.4 dBFS). The offset (setting − measured)
     is therefore not constant (6.6 dB at WGN 22, 3.8 dB at WGN 2), and it can't be
     carried from one setting to another. The bench's lowest data S:N is about −7 dB.
4. **Done 13 Nov:** recovery and session start are modem-aware. `MODEM_PROFILES` in
   `bench.py` gives each modem's Winlink session type and each station's TNC program.
   The runner picks the profile from the run sheet's `modem`, and
   `--modem/--session-type/--tnc1/--tnc2` override it. **ARDOP and Mercury are
   verified** (Mercury, 15 Nov: session type 'Vara HF P2P', no TNC path, because its
   GUI is started by hand and recovery must leave it running). **The VARA HF and
   Data2G entries are best guesses** (session type 'Vara HF P2P'; TNCs
   `C:\VARA\VARA.exe`, `…\Data2G\data2g-host.exe` and their second installs). They are
   printed as UNVERIFIED until confirmed at bring-up. Bring-up check for each modem: select the session type once by hand
   at both stations, then try `hfbench_ui_do.ps1 … -Do open-session -Arg "<type>"`
   and a full `hfbench recover`.
5. Time-boxed runs (D3).
6. **Done 13 Nov:** `hfbench report CAMPAIGN... -o DIR [--ceiling dB]` writes three
   charts per profile (goodput per message with its range, net throughput, and
   messages delivered, each against measured data S:N) as PNG and SVG, plus
   `points.csv` as the table view.
   - **Inputs:** `hfbench results` (runs.csv, messages.csv) and
     `audio listen-report --runs` (snr.csv).
   - **Encoding:** each modem keeps a fixed colour slot from a palette validated for
     colour-blind separation. Filled markers are Text_50KB, open markers
     Text_5KB. Lines carry direct labels, the bench ceiling is marked, and the legend
     sits below the plot.

**Stage 1: ARDOP 1.0.2.9 (the release from winlink.org), WGN sweep** (unattended, about 18 h)
- One-way, recovery on, time-boxed. IONOS settings chosen to give data S:N of
  about 20, 15, 10, 5, 0 and −5 dB (exact settings from the listen check), or until
  nothing is delivered. **Run 13–14 Nov:** WGN 40, 22, 17 (Text_50KB) and 17, 12, 7, 2
  (Text_5KB) gave 21.9, 15.4, 10.8, 6.7, 3.1 and −1.8 dB. ARDOP still delivered 100% at
  −1.8 dB, so `sweep-ardop-5k-low` adds WGN −5 and −10 (about −5 and −7 dB, the
  bench's floor). **Result (14 Nov):** 0/6 at −6.0 dB (connects, then drops), no
  connection at WGN −10. Reliability cliff between −1.8 and −6 dB. The knee by the
  definition above is 3.1 dB; it is still 100% reliable at −1.8 dB. Summary in
  results-log.md, "Stage 1 summary". 3 replicates, then 5 at the two points around the knee.
  **Knee runs (15 Nov):** WGN 0 (−0.8 dB) 24/24 and WGN −2 (−2.9 dB) 21/21, both
  4FSK.500; cliff between −2.9 and −6.0 dB. Measured data S:N depends on the frame
  type ARDOP chooses (PSK frames 2.7–6.2 dB weaker than 4FSK at the same drive), so
  each point's frame mix is reported with it.
- WGN 22 and 28 are already done at cal7: 77 messages. They are re-run one-way
  only if Stage 0 changes the metrics.

**Stage 2: Mercury 1.9.23, then Data2G 0.4.2** (need neither a licence nor a new
adapter)
- Bring-up for each: both installs configured with their own TNC ports (8300/8301
  for station 1, 8310/8311 for station 2; the ARDOP session windows closed); station
  2's Winlink on the relay (8320, D6); a UI survey of the session window; the drive
  level set to the reference (D5); busy detection off; a smoke test at about 18 dB.
- Then the same WGN sweep as ARDOP, on the same IONOS settings.
- **Mercury (15 Nov):** brought up (results-log.md, "Stage 2: Mercury 1.9.23
  bring-up"). Levels +3.5 / +3.0 dB `tx_gain_db`. The smoke test found Winlink
  Express's 5-min P2P timer (D6); with the relay, smoke-mercury-r delivered 9/9 in one
  session at 18.2 dB, 947 bit/s. **WGN sweep running** from 15 Nov 19:07 UTC:
  `sweep-mercury-50k` (WGN 40, 22, 17) then `sweep-mercury-5k` (WGN 17, 12, 7, 2, −2,
  −5, −10), 3 replicates each.
- **Reported upstream (16 Nov, with the operator's approval):** the receiving-station
  freeze as Rhizomatica/mercury#579, and the Winlink 5-min P2P timer with the relay
  traces as a comment on #392. Mercury 1.9.24 (13 Nov) is out; the sweep stays on
  1.9.23, and key points may be repeated on 1.9.24 afterwards.
- **Mercury 1.9.24 and PR #581 (requested by the developers, 16 Nov).** On #579 they
  asked for a re-test on 1.9.24; on #392 they opened draft PR #581, an opt-in
  `[tnc] absorb_idle_disconnect_s` that answers Winlink's timer DISCONNECT with OK, and
  asked for it to be tried without the relay: (1) does Winlink carry on after an
  absorbed DISCONNECT, (2) on a message over 10 minutes, does Winlink send DISCONNECT
  again, (3) does a normal end still close. Order, after the 5 KB sweep:
  1. Operator: install 1.9.24 on both stations (installer for station 1, the release
     zip over `MercuryHF 2`), keep both `mercury.ini`; re-check the levels against the
     tone reference (D5).
  2. PR #581 on station 2 (the sender), with `absorb_idle_disconnect_s = 240` and the
     relay only logging (`hfbench_start_relay.ps1 -Restart -Extra '""'`). The Windows
     GUI has the engine built in, so the branch runs either as a `mercury-ui.exe` built
     from it or as its standalone `mercury.exe`
     (`hfbench_start_mercury_engine.ps1 -Station 2`). Then `pr581-short` (Q3: 5 KB at
     WGN 40, no timer), `pr581-50k` (Q1: one timer DISCONNECT per 6–7-min message) and
     `pr581-100k` (Q2: `Text_100KB`, ~14 min a message, two per message).
  3. `retest-mercury-1924` (operator, 16 Nov: after the PR questions are answered):
     3 sessions at WGN 22, 50 KB, relay holding (D6), where 1.9.23 froze in 5 of 7.
     Answers #579. If 1.9.24 runs clean there, repeat the other settings where 1.9.23
     froze (WGN 40). **Done 16-17 Nov: 1.9.24 froze too**, in 2 of 3 sessions
     (WGN 40 and 22), the second 7 min after a restart; stopped there by the operator
     (results log). Reported on #579.
  4. Relay logs (both ports), Winlink logs and Mercury logs to the developers on #581
     and #579; then back to the relay-holding setup for everything else. **Done** (#581 comment 16 Nov, #579 17 Nov,
     release data-20261117). Next: Data2G bring-up.
  What the existing relay logs already show (results log, 16 Nov) goes to them first, as
  it predicts that the PR as written ends most long sessions.
- **Data2G:** done 17 Nov (sweeps, cliff search at WGN -5, crest runs). Brought up 17 Nov on 0.5.1 (operator chose the update from 0.4.2): headless
  host per station with its own `--config`, `output_volume -1.0` (D5), smoke 10/10 at WGN 18,
  4,291 bit/s net (results log). Sweeps `sweep-data2g-50k` then `sweep-data2g-5k` running.

**Stage 3: VARA HF 4.09**
- **D2 (decided 13 Nov): settle registration at the start of the VARA stage.** First
  check whether one callsign's key registered on both instances gives full speed.
  **Checked 15 Nov by the operator: the same licence can't be used on both
  stations.** So the next step is a key for the second callsign or a bench licence
  from the VARA author. Unregistered VARA is speed-limited, so no VARA result is
  published until both ends are confirmed registered.
- Found in the 15 Nov relay test: both VARA installs are on the right ports (8300,
  8310) and sound cards, ALC drive −5; **VARA's busy detector is on** (it sends BUSY
  ON/OFF): turn it off, and set its level to the reference (D5), at bring-up.

**Stage 3b: Modem73** (added 14 Nov at the operator's request; not downloaded yet)
- The operator downloads it when this stage comes up. Nothing about it is assumed
  until then: version, licence, how it attaches to Winlink Express (session type,
  TNC program and ports), and whether two instances can run on one PC.
- Bring-up as for Stage 2: a profile in `MODEM_PROFILES` (unverified until tried),
  its own TNC ports for each station, a UI survey, the drive level set to the
  reference (D5), busy detection off if it has any, and a smoke test at about 18 dB.
- Then the same WGN sweep as ARDOP. Its chart colour is fixed slot 6 (`#008300`).

**Stage 3c: Aether HF** (added 14 Nov at the operator's request; not downloaded yet)
- github.com/KK4ODA/aether-hf, MIT or Apache-2.0. On 14 Nov the latest release was
  0.2.0-beta.159, with a Windows installer (`x64-setup.exe`, not Authenticode-signed)
  and a headless `aetherd` zip. OFDM plus a 16-FSK floor, 2300 Hz or 500 Hz wide,
  36 bit/s to about 5.5 kbit/s (author's figures, not measured here).
- Its README says it attaches to Winlink Express as a VARA HF session with automatic
  launch off (host ports 8300/8301). Not verified here, and not yet known whether two
  instances run on one PC with separate ports.
- Releases come several times a day and both ends must run the same link protocol:
  pin one release for the whole stage and record it in every result.
- Bring-up and the WGN sweep as for Stage 3b. Chart colour fixed slot 7 (`#6250d6`).

**Stage 3d: ULTRA (ProjectUltra)** (added 14 Nov at the operator's request; not downloaded yet)
- github.com/secup/ProjectUltra, MIT. On 14 Nov the latest release was
  v0.6.2-pre-alpha, with `projectultra-windows.zip`. OFDM/OTFS and multi-carrier
  DPSK, 2.8 kHz, 2.4 kHz or 500 Hz wide (author's figures, not measured here).
- It offers TCP ports 8300/8301, but its README doesn't name VARA, ARDOP or Winlink
  Express, so whether Winlink Express can drive it is the first thing to establish.
- Pre-alpha: the on-air protocol can change between versions. Pin one release and
  label every result with it. Tested after the more mature modems.
- Bring-up and the WGN sweep as for Stage 3b. Chart colour fixed slot 8 (`#e34948`).

**Quick Silver**: requested 14 Nov, not found (no modem by that name turned up).
Waiting for a link or author from the operator.

**Stage 4: fading profiles** (all modems)
- MPG, MPM, MPP, MPD at three S:N points per modem: near its best, mid-range, and
  about 5 dB above its WGN knee. 3 replicates each, because the IONOS has no seed
  control.

**Stage 5: impairments (WGN only)**
- Frequency offset ±50 Hz, slow drift, flat fading, and an S:N step mid-run
  (adaptation speed).

**Stage 6 (last): Phil Sherrod's updated ARDOP (1.0.3.x development build).** D4,
decided 13 Nov. ARDOP 1.0.2.9 as shipped by winlink.org is the release under test.
The updated build verifies RS parity as well as the CRC, which should remove the
16QAM corruption. It is tested at the end, on the same points as 1.0.2.9, and
labelled as a development build in every chart and table.

**Stage 8 (draft, 27 Nov 2026): FM modems, VARA FM and Loki FM.** After the Data2G fading. WGN only, IONOS 3 kHz (narrow) and 6 kHz (wide), plus a drive sweep; Loki FM through its own runner until it has a Winlink interface. Plan and open questions: [fm-test-plan.md](fm-test-plan.md). Not adopted until recorded in the Decisions table.

## Time budget (unattended running)

A 10-message run takes about 45–60 min at good S:N, and the 60-min time box limits
low-S:N runs.

| Stage | Runs per modem | Hours per modem |
|---|---|---|
| WGN sweep | about 22 | about 20 |
| Fading (4 profiles × 3 S:N × 3) | 36 | about 35 |
| Impairments | about 10 | about 9 |

That's about 65 h per modem, about 455 h for seven (ARDOP 1.0.2.9, Data2G, Mercury, VARA HF, Modem73, Aether HF, ULTRA), plus Phil's ARDOP build on ARDOP's points. Fading is the largest part. With
recovery working it can run overnight and across days. A second Windows machine
or IONOS isn't needed. If time is short, use 2 replicates on the fading coarse
pass and add replicates only where results are close.

## Decisions (13–15 Nov 2026)

| # | Decision | Outcome |
|---|---|---|
| D1 | Replace the Sabrent | **No:** no second adapter. Keep the current adapters, report the ceiling, data direction 2 → 1 from 13 Nov. |
| D2 | VARA HF registration at both ends | **At the VARA stage:** first test one key on both instances; else ask the author. No VARA results published until both ends are confirmed registered. |
| D3 | Low-S:N run length | **60-min time box on every run**, plus **Text_5KB below 10 dB**, with an overlap point. Documented in test-protocol §4. |
| D4 | ARDOP versions | **1.0.2.9 (release) now; Phil's updated build (1.0.3.x, development) last**, labelled as such. |
| D5 | Level policy | **Equal average power** at the IONOS reference; Lvl never red; record the crest factor. |
| D5 exception (18 Nov) | VARA HF level | At the reference (ALC drive 0) VARA's data peaks put the IONOS Lvl meter over 1,200 mV p-p, into the red (data PAPR 11.7 dB, the highest measured). **Never red comes first:** VARA runs at ALC drive −3 on both stations (peaks about 900 mV p-p, no red, operator 18 Nov), its average about 3 dB under the reference. The axis is VARA's own measured S:N and the equal-peak view uses its measured PAPR, so the comparison stays fair. sweep-vara-50k-0001 (at drive 0) is `invalid`. |
| D6 (15 Nov) | Winlink Express's 5-min P2P inactivity timer | In P2P sessions Winlink sends DISCONNECT after 5 min without writing to the modem's data port, even mid-message; VARA HF and Mercury then end the link and the receipt is lost (ARDOP isn't affected). **The operator wants long sessions, as with ARDOP: the bench relay (`vara_relay.py --hold-timeout-disconnect`) holds that DISCONNECT for every VARA-protocol modem**, and every such result is labelled with it. The timer itself is reported as a finding. |
| D7 | Reporting (17 Nov) | **Headline: net throughput** (delivered bytes / connect-to-disconnect time: what an operator sees), stated with its workload (5 KB = everyday email, 50 KB = attachments). Beside it: the **transfer rate per proposal batch** (receiver's `FS` to the batch's last message; replaces the older "Receiving" window, which overstated modems with long bursts) and the **time to connect**. Every comparison in two views: **equal average power** (as tested, D5) and **equal peak power** (x = measured S:N − (transmitted PAPR at 0.01 % − 3 dB)), which is closer to a peak-limited transmitter. Results are white-noise results until the fading stage. |
| D2 update (17 Nov) | VARA HF without a second licence | **Test VARA HF 4.09 now, unregistered at one end** (the licence covers one station). Every VARA result is labelled speed-limited; its full-speed potential is inferred from the measured S:N and VARA's own speed levels, and stated as an inference. Then an interim report (ARDOP, Mercury, Data2G, VARA HF); Modem73, Aether HF, ULTRA and ARDOP 1.0.3 are not planned before it. |
| D2 resolved (18 Nov) | VARA HF registered at both ends | VARA's licence covers "the callsign and his 15 suffixes" and "several computers" (VARA HF 4.7 Quick Guide). The operator added VA3ZTF as a second callsign in station 2's Winlink (`C:\RMS Express 2`, VE3XZQ kept); with it active, station 2's VARA answers `REGISTERED VA3ZTF`. P2P VA3ZTF -> VA3ZTF works on the bench (no transmitter). vara-reg-check2 (WGN 40, 3 x 50 KB): connected at 2750 Hz, speed levels 14-16 (4,848-7,074 bit/s raw), 3/3 identical at 4,063 bit/s per message, 3,030 net. **VARA HF 4.9.1 is tested registered, full speed; no inference needed.** (Winlink's `Callsign Suffix` field gives a portable `/-1`, not an SSID: not used.) The automation now tells the installs apart by folder, not window title. |
| Order (18 Nov) | After the interim report | **Aether HF and Modem73 next** (both installed by the operator, two copies each: Aether HF in `%LOCALAPPDATA%\Aether HF` and `Aether HF 2`; Modem73 2.5.0 in two desktop folders with README and CONTROL_PORT.md). ULTRA and ARDOP 1.0.3.x after them. |
| Mercury re-test (18 Nov) | Fixes merged, not released | The receiver freeze (#579: a deadlock between the ARQ thread and the data-port drain, fix PR #595), the timer `DISCONNECT` (#392: absorb on idle time, as often as needed, PR #581) and the installer overwriting `mercury.ini` (PR #594) are merged into `mercuryv2` (18 Nov). **Operator: wait for the next release, then re-test** (the freeze at WGN 22 / 17.5 dB, and the PR #581 campaigns without the relay holding). The interim report shows Mercury as tested on 1.9.23 / 1.9.24, with the fixes noted as pending. |
| ARDOP dev build (18 Nov) | Phil's updated ARDOP | **Before Aether HF and Modem73**, if it builds: ARSFI/ARDOP `main` at 48f2ae5 (Rev 1.0.3.3, private repository: Phil's code only), built on the bench into `hfbench\ardop-dev`, labelled "ARDOP 1.0.3.3 development build (48f2ae5)". The binary and source are not published; results name the commit. Same sweeps and crest runs as 1.0.2.9. |
| VARA HF done (19 Nov) | Stage 3 complete | Registered at both ends, ALC drive −3: sweeps 270/270 and crest runs 24/24 identical, cliff at WGN −5 to −12.4 dB measured (nothing delivered there; last delivering −9.4 dB). Results log, Stage 3. **Next: the interim report (ARDOP, Mercury, Data2G, VARA HF), then ARDOP 1.0.3.3, Aether HF, Modem73, ULTRA.** |
| ULTRA (18 Nov) | ProjectUltra (secup) | **v0.6.2-pre-alpha** (10 Nov 2026), `projectultra-windows.zip` sha256 1225a638…e36e, downloaded to `hfbench\ultra-0.6.2` (not installed). `ultra_tnc` is headless and speaks the VARA-style TCP interface (8300/8301: MYCALL, LISTEN, CONNECT, DISCONNECT, ABORT, BW500/BW2300), so Winlink drives it as "Vara HF P2P" like Mercury and Data2G. Both stations must run the same build (0.6.2 is not compatible over the air with 0.6.1). Order: after Modem73. Labelled pre-alpha. |
| Aether HF done (20 Nov) | Stage 3c complete | 0.2.0-beta.159, `tx_level` 0.35 (received about 0.9 dB under the reference), busy reporting and project upload off: sweeps 270/270, crest 24/24, cliff 36 delivered, all identical; cliff at −13.9 dB measured (nothing delivered; last delivering −11.3 dB). Results log, Stage 6. **ULTRA 0.6.2 paused** (answers its own signal on this bench; issue secup/ProjectUltra#38). **ARDOP 1.0.3.3 stopped** after its 50 KB sweep (newer build coming). **Next: Modem73.** |
| Modem73 (20 Nov) | Skipped (operator) | 2.5.0 (RFnexus Windows port, latest) is a KISS packet modem with fixed modes: no ARQ, no Winlink host interface. The only Winlink-capable fork (cgrant417/modem73fm, VARA interface + ARQ) targets FM 9600 ports, Linux only. Noted for the final report; re-test if an ARQ/Winlink interface reaches an HF release. **WGN stage complete** for ARDOP 1.0.2.9, Mercury 1.9.23, Data2G, VARA HF, Aether HF. **Next: fading (CCIR).** |
| Fading protocol (21 Nov) | IONOS channel type is knob-only | First CCIR attempt invalid: over USB the IONOS (fw 2.03) changes display and S:N but not the channel processing (results log, Stage 7). **N5TW's sweep plus MPM**: MPG, MPM, MPP, 2 paths, S:N 30-0 in 5 dB steps; 50 KB at 30-20, 5 KB at 15-0; 2 runs each (42 per modem). Runs grouped by channel; operator turns the knob at each change; tone check before each group. Order: VARA HF, Data2G, Mercury (dev build 855f3614), ARDOP, Aether HF. |
| VARA HF fading (21-24 Nov) | Done | MPG, MPM, MPP: 42 runs, 420 of 420 delivered and identical (results log, VARA HF on fading channels). Next: Data2G, from MPG. |
| Data2G fading (26-27 Nov) | Done | MPG (redo at `output_volume` −5.0), MPP, MPM: 42 runs, 420 of 420 delivered and identical (results log, Data2G on fading channels). HF paused 27-29 Nov for FM work. |
| HF resumed (30 Nov) | Measured S:N done for VARA HF and Data2G fading | Every fading run has measured data S:N except VARA HF's last four MPP 5 KB runs (24 Nov 05:20-06:48 UTC: transmit log and recorder were stopped). Channels agree within about 1 dB per setting. VARA FM bandwidth dropped (operator). Next modem on fading to be confirmed: Mercury (1.9.26 released 26 Nov, replaces the dev build), ARDOP 1.0.2.9, ARDOP 1.0.3.x (Phil), Aether HF (lower priority). |
| Mercury dev build on WGN (30 Nov) | mercuryv2 head 19947164, both stations, engine only | The developers asked (PR #581, 18 Nov) for the branch head with `absorb_idle_disconnect_s = 240` on the sender, so that, not release 1.9.26, is under test. Built here (`make windows`, MinGW GCC 16.2, `mercury.exe` sha256 8c325f4e…), run as `mercury-19947164.exe` beside the 1.9.26 GUI (zip install, `mercury.ini` kept). Relay logging only. **Level:** from 1.9.25 every mode peaks 4 dB higher and is clipped harder; at `tx_gain_db` −0.5 / −1.0 (the 1.9.24 peak) the IONOS Lvl went over 1,400 mV p-p in the connect phase (operator) and the run was stopped; now **−7.5 (station 1) / −8.0 (station 2)**, Lvl peaks under 700 (operator). `cal-mercuryv2b` (WGN 40, 3/3 identical, net 1,188 bit/s): data 2 -> 1 measured 22.7 dB, about 2.8 dB under 1.9.23/1.9.24 at their calibrated level (about 25.5 dB). **Operator: keep this level** (D5 exception, like VARA HF: peak-limited on the IONOS meter); measured S:N places it. ULTRA first by choice, but blocked: its Windows bundles since 0.6.3 lack `libz.dll` (secup/ProjectUltra#39). |
| Mercury dev-build WGN sweep (30 Nov) | sweep-mercuryv2-5k then -50k, unattended | Same settings, seeds and time box as the other modems (5 KB: WGN 17, 12, 7, 2, −2, −5; 50 KB: 40, 22, 17; 3 each). Mercury's own timer-DISCONNECT absorb (240 s, station 2), relay logging only: label these results so (the other VARA-protocol modems ran with the relay holding). Level check `lvl-mercuryv2` at WGN −5: IONOS Lvl peaks under 500 mV p-p (operator); 1/3 in the 30-min time box (38 bit/s). freeze re-test 60/60 identical, posted on #579 and #581 (user approved). |
| Mercury after the WGN sweep (1 Dec) | Absorb at both stations; level kept | sweep-mercuryv2: 218/219 identical, no freeze; the one dnc was the receiving Winlink's 5-min timer (station 1 had no absorb). **Operator: `absorb_idle_disconnect_s = 240` on station 1 as well** (from 1 Dec 18:52 UTC) and tell the developers (#581, draft for approval). **Level kept at −7.5 / −8.0** for fading so WGN and fading are comparable for this build (fast modes about 5 dB, robust modes 7.5-10 dB under the tone reference; measured S:N places every point). Next: Mercury fading (MPG, MPM, MPP), with VARA HF's four unrecorded MPP 5 KB runs re-run in the MPP group. |
| Mercury dev-build fading, MPG (1-2 Dec) | `fade-mercuryv2-mpg-50k`, `-5k`; level check `lvl-mercuryv2-mpg-b` | Level kept at `tx_gain_db` -7.5 / -8.0, absorb 240 s at both stations, relay logging only, one-way 2 -> 1, 60-minute time box. Level check at S:N 0: IONOS Lvl peaks under 500 mV p-p (operator). 50 KB 51/52 reached messages delivered (6 runs, 5 timeboxed; run 0005 `dnc` at 8 of 9: the first freeze watcher wrongly stopped the runner during the time-box wrap-up, a false alarm; the runner resumed it); 5 KB 68/68; all identical. Parser `SLACK` widened 30 -> 90 s (`mpg-5k-0006`: station 2 connected 45 s before the logged start). |
| Mercury dev-build fading, MPP (2 Dec) | `fade-mercuryv2-mpp-50k`, `-5k`; `lvl-mercuryv2-mpp` | Tone check MPP:40: spread 16.2 dB, 1.58 crossings/s. Level check at S:N 0: Lvl peaks under 1,000 mV p-p; 2 of 10 messages in the 30-minute box. 50 KB 43/43 (all 6 timeboxed at 6-8 of 10), 5 KB 72/72; all identical. |
| Mercury dev-build fading, MPM (3-4 Dec) | `fade-mercuryv2-mpm-50k`, `-5k`; `lvl-mercuryv2-mpm` | Tone check MPM:40: spread 15.3 dB, 0.63 crossings/s. Level check at S:N 0: Lvl peaks under 500 mV p-p; 2 of 10 messages in the box. 50 KB 45/45 (all 6 timeboxed at 6-8 of 10), 5 KB 70/70; all identical. |
| Mercury fading done (4 Dec) | Measured S:N done | 349 of 350 reached messages delivered and identical; measured S:N 5-8 dB under the setting from 10 to 30 dB. 50 KB runs are time-box limited (net bit/s is the figure, 38-840 bit/s over the sweep). Results log, Mercury development build on fading channels. **Still to run on HF: ARDOP, Aether HF; VARA HF MPP 5 KB runs 0005-0008 (`fade-vara-mpp-5k`, no measured S:N) to re-run.** |
| ARDOP 1.0.3.587 WGN done (5 Dec) | Phil's dev build, D4 (development, not published) | Build sent 3 Dec (no commit hash), `ARDOP_Win.exe` sha256 `804f8882…525b2`, swapped in with `hfbench_ardop_swap.ps1 -Build b587`; TNC.ini levels unchanged, no relay. `smoke-ardop587` and `-b`, `sweep-ardop587-50k` (88/88) and `-5k` (178/178), `crest-ardop587` (19/21): 291 delivered attachments, all identical. Measured S:N 24.3 dB at WGN 40 (1.0.2.9: 21.9); net bit/s 1,108 / 1,114 / 967 (50 KB at 24 / 16 / 12 dB) and 606 / 474 / 294 / 157 / 123 / 39 (5 KB at 12 / 8 / 4.5 / 0.2 / -4 / -5 dB); lowest S:N delivering -5.9 dB (1.0.2.9: none at -6.0). Results log, Stage 4b. **ARDOP fading still to run on HF.** |
| ULTRA 0.6.4.5 calibration (5 Dec) | `cal-ultra645`; dev build, D4 | `projectultra-windows.zip` sha256 `5650e388…c3557` installed beside 0.6.4.2 (`C:\ProjectUltra-0.6.4.2`). **Drive 0.35** (default 0.50 peaked near 1,200 mV p-p on the IONOS: per-burst crest clipping gives 4-6 dB more average power); Lvl under 1,000 mV at both stations; measured 23.8 dB at WGN 40 (about 4-5 dB under the reference, D5 exception as VARA HF). Station 2's Winlink active callsign set to **VE3XZQ** (ULTRA rejects its own callsign; backup `RMS Express.ini.bak-20261205`). Mercury engines stopped for the sound cards. Cal run 3/3 identical, 2,543 bit/s net, no mic-mute workaround. Results log, Stage 5b. |
| ARDOP 587 WGN results are legacy-path (5 Dec) | Burst never ran | Phil's log reading: all 36 sessions `BURST-SELECTION Legacy`, 2000 Hz, because Winlink Express sent `2000MAX`; 587 enables Burst only at 2400. The 4 and 5 Dec results stand as the 2000 Hz legacy path only; no Burst claim, no progress claim at good S:N. Fix: Phil's Express patch (`Express_13.zip`), ARDOP bandwidth 2400 in the TNC settings and on the session screen, build 588 or current. **Re-run after the ULTRA 0.6.4.5 sweeps**: calibration (confirm Burst in the TNC log), WGN 40/12/2/-2, then sweeps. New protocol step: read the TNC's mode line before every calibration (`test-protocol.md` section 7). |
| IONOS firmware 2.05/2.06 exists (5 Dec) | Stay on 2.03 until the ULTRA 0.6.4.5 chain is done; update planned after | Source and release notes: `github.com/ARSFI/HFSimulator` (`PR Release notes/Release Notes.md`). **2.05 fixes USB channel select**: on 2.03 `WGN:`/`MPG:`/... over serial answered OK but never applied the profile (only S:N and the display changed), which is why channel type is knob-only here; 2.05 applies the profile before acknowledging and STATUS reports the live mode, S:N, fade, levels and a build ID. 2.06 fixes flat-fade gains (fade depth > 0, which we do not use) and makes serial `INPUT_MVPP` match the front-panel Lvl (`INPUT_MVPP_MAXHOLD` keeps the old max-hold). Later commits: no periodic RMS report with DEBUG off (it could stall the audio loop up to about 120 ms when the host is not reading), TONE ACK fix, serial TEST3K/TEST6K. **Existing results stand** (channel set by the knob, fade depth/rate 0). Build per Phil's note: Arduino IDE 2.3.10, sketchbook = the firmware folder, Teensy board URL, Teensy 4.1 (Proto sketch) or 4.0; button press on the Teensy to flash; the unit boots to WGN. **Before relaxing the knob-only rule:** flash, confirm with `STATUS` that each profile is live, re-check tone and levels, and run a paired WGN-versus-MPG measurement. Record the build ID. Not to be done mid-stage. |
| IONOS firmware flashed 2.03 -> 2.06 (6 Dec) | Flashed after the ULTRA 0.6.4.5 sweeps, before the ARDOP Burst re-run | Unit is a **Teensy 4.1** (USB `REV_0280`), serial 19281010, COM3 on the bench machine. Built `src/HFSim_BFD_2_06/HFSim_BFD_2_06.ino` from ARSFI/HFSimulator `7af739e` (6 Nov 2026) with arduino-cli 1.5.1, Teensy core 1.62.0, FQBN `teensy:avr:teensy41:usb=serial,speed=600,opt=o2std,keys=en-us`, Audio from `src/libraries`, the other libraries from the sketch folder. Not the repo's reproducible recipe (Teensy 4.0 only), so **not byte-attested**; HEX sha256 `B06232162AD8427129306ED27AF2DD99DAC35FF68F6ADE4B236F9CA2E8CF2C5E`, `BUILD=7af739e-bench@20261206T022909Z` (STATUS). Flashed with `arduino-cli upload` through an interactive task, no button press needed. Rollback: the 2.03 hex for the Teensy 4.1 is in the repo under `src/HFSim_BFD_2_06/HFSim_BFD_2_03_Teensy 4.1-BIN`. After the flash: `STATUS` shows REV=2.06; gains unchanged (CH1 IN 50, CH2 IN 2, outs 1); **USB profile selection now works**: MPG, MPM, MPP, MPD and WGN each acknowledged with a rising GEN and STATUS showed the live mode; unit returned to WGN:40, depth/rate 0, 3000 Hz. **Still to do before relaxing the knob-only rule:** tone check and levels (Lvl vs earlier, INPUT_MVPP now equals the front-panel Lvl), a measured paired WGN-vs-fade check, and one full run with the channel set over USB. Until then the knob stays the authority. All earlier results used 2.03 with the knob and stand. |
| ARDOP 587 Burst re-run set up (6 Dec) | Express 1.8.6.5, ARDOP bandwidth 2400, DriveLevel 86 | Phil's Express patch (1.8.6.5) in both installs, `Ardop P2P Channel Bandwidth` 2000 -> 2400 in both inis, station 2 callsign VA3ZTF again. Burst confirmed in the TNC log (`BURST-SELECTION Armed` -> `Burst`). Smoke runs 3/3 at 6,100-8,400 bit/s per message (legacy: 1,400). **ARDOP `DriveLevel` 90 -> 86 at both stations** (D5: Lvl never red): at 90 the IONOS Lvl peaked about 1,100 mV p-p, at 75 under 500, at 86 about 850; the log's digital peaks at 86 equal those at 90, so the sweeps' transmit log records every run's peaks. Sweeps `sweep-ardop587-50k-bw2400`, `-5k-bw2400`, `crest-ardop587-bw2400` started 6 Dec. Details in `results/4b-ardop-1.0.3.587.md`, Stage 4c. |
| ULTRA 0.6.4.5 WGN sweeps done (6 Dec) | `sweep-ultra645-50k`, `-5k`, `crest-ultra645`; dev build, D4; relay; drive 0.35 unchanged | 189/189 delivered attachments identical. 50 KB: 2,710 / 2,793 / 2,143 bit/s net at 23.8 / 15.9 / 12.0 dB measured (30/30 each, no box). 5 KB: 866 / 845 / 353 bit/s at 12.8 / 8.0 / 3.4 dB; **floor between 0.7-1.0 dB (WGN 2: 0/30) and 3.4 dB (WGN 7: 24/30, run 0014 dnc at 4/10)**; WGN -2 and -5 0/30. Crest 5/8 delivered (WGN 40 to 7). No bench fault, no setting changed. Recorders `listen-20261206-0003`, `listen-20261205-2008` and `txcrest` ended after their chunks closed. Results log, Stage 5c. |
| ARDOP 587 Burst WGN sweeps done (6 Dec) | `sweep-ardop587-50k-bw2400`, `-5k-bw2400`, `crest-ardop587-bw2400`; Express 1.8.6.5, bandwidth 2400, DriveLevel 86, no relay; levels unchanged | 324/324 delivered attachments identical, all 38 runs completed (no time box, no `dnc`, no recover); Burst in all 38 sessions (`Armed`/`Probing` -> `Burst`). 50 KB: 5,494 / 4,932 / 3,838 bit/s net at 28.5 / 19.2 / 15.7 dB measured (legacy 4b: 1,108 / 1,114 / 967 at 24.3 / 16.4 / 11.9). 5 KB: 2,505 / 1,804 / 1,244 / 729 / 618 / 315 / 233 bit/s at 15.8 / 12.0 / 7.5 / 2.9 / 1.0 / -0.9 / -3.9 dB. Digital peaks -5.4 to -6.1 dBFS every run (Lvl not logged; about 850 mV p-p read at 86). Crest S:N for runs 0005-0008 pending (listen recordings still open). Details in `results/4b-ardop-1.0.3.587.md`, Stage 4c. |
| Fading resumes on firmware 2.06 (6 Dec) | Channel set over USB; order by WGN speed: ARDOP 1.0.3.587 Burst, then ULTRA, Aether HF, ARDOP 1.0.2.9; VARA HF MPP 5 KB runs 0005-0008 re-run | **Tone check on 2.06 (knob on WGN, channel sent over USB, `ionos_fadetest.py`): `WGN:40` spread 0.0 dB; `MPG:40` 12.4 dB, 0.21 crossings/s; `MPP:40` 10.9 dB, 1.47/s; `MPM:40` 12.7 dB, 0.74/s**, matching the knob tone checks of 2 and 3 Dec (MPP 1.58/s, MPM 0.63/s). So 2.06 applies the channel over USB and the knob-only rule is lifted for new campaigns; each campaign starts with a tone check, and the first (`fade-ardop587-*`) is checked against the earlier modems' fading levels. MPG, MPM and MPP now run in one campaign per payload in random order (`fade-ardop587-50k`: 18 runs; `-5k`: 24 runs), 60-minute time box, no operator at the knob. Level check first: `lvl-ardop587-fade` (S:N 0, MPG/MPM/MPP, operator on the Lvl). Done already (not repeated): VARA HF (420/420), Data2G (420/420), Mercury dev build (349/350). Earlier fading results were all knob-set and stand. |
| ARDOP drive level is set by Winlink Express, not the TNC ini; fading at drive 80; IONOS level logged over USB (7 Dec) | ARDOP 1.0.3.587 fading sweeps run at **Drive Level 80** (was 90); `hfbench run` now logs the IONOS input level every second | Express writes `Drive Level=` from `RMS Express.ini` (two lines per file, `[Ardop TNC]` and `[RadioProfile...Modem.Ardop%20TNC]`) to the TNC at connect, so editing `ARDOP_Win TNC.ini` alone does not hold (found when level checks at "86", "80" and "75" all still peaked over 1,200 mV p-p at 90). Edit it with Winlink and both TNCs closed. **The 6 Dec ARDOP Burst WGN sweeps therefore ran at drive 90, not the 86 recorded** (the report for Phil needs a correction; nothing sent). At drive 80 on the level check (`lvl-ardop587-fade-d`) MPM and MPP peaked under 1,000 mV p-p (operator, by eye). Level logging: firmware 2.06 `STATUS` carries `INPUT_MVPP` (equals the front-panel Lvl) and a decaying `INPUT_MVPP_MAXHOLD`; the runner polls it at 1 Hz into `runs/<campaign>/levels.jsonl`, prints the per-run peak, and warns at 1,100 mV p-p (limit 1,200). It shares the runner's COM3 handle, because Windows allows one opener. Tone check 7 Dec: WGN:40 0.0 dB spread, MPG 11.4, MPM 13.8, MPP 13.4 dB. Fading sweeps started 7 Dec 12:19 UTC: `fade-ardop587-50k`, then `-5k`. |
| ARDOP 1.0.3.587 Burst fading done (8 Dec) | `fade-ardop587-50k`, `fade-ardop587-5k`; Drive Level 80 (Express ini), channel set over USB (firmware 2.06), no relay; levels unchanged | **420/420 delivered attachments identical**, all 42 runs completed (no time box, no `dnc`). 50 KB: 3.2-3.5 kbit/s net at 22 dB measured, 2.3-2.6 at 15 dB; 5 KB: 1.1-1.4 kbit/s at 11 dB, 750-820 bit/s at 6 dB, 355-477 at 2 dB, 165-201 at -2.6 dB. IONOS input peaks under 870 mV p-p (limit 1,200), none warned. Run 5 of the 5 KB campaign has 9 receive-side rates (one 0 s window), all 10 delivered. | Results in [7-fading.md](results/7-fading.md). Still to run on HF: ULTRA 0.6.4.5 (needs VE3XZQ at station 2 and the relay), Aether HF, ARDOP 1.0.2.9, VARA HF MPP 5 KB runs 0005-0008 re-run. |
| ARDOP 1.0.3.587 Burst added to the public WGN report (8 Dec) | Owner agreed to publication; `docs/wgn-report.md` and PDF regenerated with the 6 Dec Burst sweeps (pooled net speeds from `points.csv`, as for the other modems) | Charts and `points.csv` rebuilt from the same campaigns plus `sweep-ardop587-50k-bw2400` and `-5k-bw2400` (Mercury and 587 relabelled by version in a scratch copy of their run sheets; the 69 existing points reproduced exactly). Legend margin in `report.py` now grows with the number of rows. The report states the drive as 90 in effect (86 recorded) and the 4-5 Dec legacy-path run as not used. 587 campaign data is not yet in `data/` (the export needs `redact.local`). The report for Phil still says drive 86 and is unchanged. | Fading for 587 stays in the unpublished fading report. |
| ULTRA 0.6.4.5 fading set up (9 Dec) | `fade-ultra645-50k` (18 runs), `fade-ultra645-5k` (24 runs); dev build, D4; relay; channel set over USB (firmware 2.06) | **`--tx-drive` lowered 0.35 -> 0.22 (4 dB) for fading only** (WGN stays 0.35). Level check `lvl-ultra645-fade` at 0.35 peaked 1,343 mV p-p on MPM (over the 1,200 limit); `lvl-ultra645-fade-b` at 0.22 peaked 855 mV p-p on MPP. Station 2's Winlink callsign is VE3XZQ (ULTRA rejects a call from its own callsign); `RMS Express.ini` backed up as `.before-ultra-fade-20261208.bak`. Tone check: MPG 16.1 dB, 0.16/s; MPM 14.4 dB, 0.58/s; MPP 15.3 dB, 1.58/s. 50 KB: MPG and MPM delivered 10/10 at 30/25/20 dB (1.3-3.7 kbit/s per message); every MPP run so far (20, 25 dB) ended `dnc` 0/10: ULTRA connects but delivers nothing on MPP. 5 KB started 12:51 UTC. |
| ULTRA 0.6.4.5 fading done (9 Dec) | `fade-ultra645-50k`, `fade-ultra645-5k`; dev build, D4; relay; `--tx-drive` 0.22; channel set over USB (firmware 2.06); levels unchanged | **188 of 420 messages delivered, all 188 attachments identical** (MPG 90/140, MPM 84/140, **MPP 14/140**); 18 of 42 runs completed, 24 `dnc`, no time box. 50 KB: MPG 1.9-2.0 kbit/s at 18.4 dB measured, MPM 1.5 at 20 dB, 1.1-1.2 at 12-13 dB; **MPP 0/6 at 30, 25, 20 (12.9-21.1 dB measured)**. 5 KB: MPG 440-450 bit/s at 7-8 dB, MPM 177-249 at 8.4 dB, MPP 119 at 15 setting; **nothing delivered at setting 5 or 0 on any channel** (-4.9 to 1.3 dB measured). IONOS input peaks 694-899 mV p-p (limit 1,200), none warned. Two runs (5 KB 0023, 0024) have no measured S:N (recorder chunk ended 21:35 UTC). | Results in [7-fading.md](results/7-fading.md); added to `docs/fading-report.md`. Still to run on HF: Aether HF, ARDOP 1.0.2.9, VARA HF MPP 5 KB runs 0005-0008 re-run. |
| ARDOP 1.0.2.9 50 KB fading run without recorders (10 Dec) | `fade-ardop1029-50k` (18 runs, 0020 UTC to about 18:40), drive 80, 2000 Hz, Express 1.8.6.5, channel over USB | **Not usable as a result: the transmit-level log and the S:N recordings were not started, so there is no measured S:N.** 14 runs time-boxed (1-5 of 10 delivered), 4 `dnc`; 170-590 bit/s; IONOS input peaked only 360-380 mV p-p (528 once), about half of ARDOP 587 at the same drive. To be re-run later with the recorders (and probably a level check at drive 90 first). The 5 KB campaign was not started. Tomls `fade-ardop1029-*` and `lvl-ardop1029-fade` committed (the level check was never run). | Lesson: start `hfbench_start_txcrest.ps1` and `hfbench_start_listen.ps1` before every campaign. |
| ARDOP 1.9.0.594 and Winlink Express 1.8.6.6 installed (10 Dec) | Phil's reply to the 587 fading data (his email of 10 Dec): rerun the 50 KB fading campaign (30/25/20) with ARDOP 1.9.0.594 and Express 1.8.6.6; floor check at settings 35 and 40; send the ARDOP debug logs | `ARDOP_Win.exe` 1.9.0.594 sha256 `ed4836cd…69d6948` (`hfbench_ardop_swap.ps1 -Build b594`), `RMS Express.exe` 1.8.6.6 sha256 `465e91b3…1b1753` (`hfbench_express_swap.ps1 apply`, 11 files, backup `backup-1.8.6.5`); both installs; bandwidth 2400 (was 2000 for 1.0.2.9), **Drive Level 80 unchanged**, station 2 callsign VA3ZTF, no relay, channel over USB (firmware 2.06). Tone check 10 Dec: WGN 0.0 dB; MPG 14.4 dB at 0.42/s, MPM 13.1 at 0.74/s, MPP 10.4 at 1.74/s. Express 1.8.6.6 names the session type "Ardop HF P2P" in its menu: `winlink_ui.py` now accepts either label (the ini keys and Winlink log tags are unchanged so far). Series: `lvl-ardop594-fade` (3 runs, S:N 0), then `fade-ardop594-50k` (18 runs), then the floor check. **Recorders for the whole series** (`txcrest-20261210-1851.jsonl`, `listen-20261210-1851-*.json`, 30 h) and the ARDOP debug and Winlink logs are kept for Phil. | Level check started 18:54 UTC. |
| ARDOP 1.9.0.594 fading and floor check done (12 Dec) | `fade-ardop594-50k` (18 runs), `floor-ardop594` (6 runs, WGN 40/35/30), level check `lvl-ardop594-fade`; Burst 2400 Hz, drive 80, Express 1.8.6.6, no relay, channel over USB (firmware 2.06); recorders 10 Dec 18:51 to 12 Dec 00:51 UTC | **Fading 180/180 delivered, all identical** (all 18 runs completed, no time box): MPG, MPM and MPP 4,025-4,426 bit/s net at 21.6-22.5 dB measured, 3,850-4,128 at 18.7-19.1, 2,645-2,935 at 15.2-15.6; about 20-25 % faster than 587 at about 22 dB and inside Phil's projected 4.1-4.3 kbit/s. **Floor check 60/60 delivered, all identical**: measured S:N 20.3 dB at setting 30, 22.4 at 35, 23.4-23.5 at 40; 5,875-6,510 bit/s net. Receiver noise -50.5, -52.6, -53.5 dBFS at 30, 35, 40 with the signal near -30 dBFS: a bench receive-path floor of about 23.5 dB at drive 80, which confirms Phil's 23-24 dB. The 6 Dec 587 sweep reached 28.5 dB at setting 40 at effective drive 90; the 5 dB gap is more than the drive difference and the cause was not tested (inference: signal level at the receiver sets the floor). IONOS peaks 580-906 mV p-p (limit 1,200). | Phil's rerun request is complete. The floor run sheet said 5 KB x 3 but the templates carried 50 KB, so each run sent 10 x Text_50KB (toml corrected); run 0006 has no measured S:N (recorders stopped 00:51 UTC); station 2's callsign was set back to VA3ZTF. Results in [7-fading.md](results/7-fading.md). The bundle and reply to Phil (debug logs, tables) are pending the owner. Still to run on HF: Aether HF, ARDOP 1.0.2.9 50 KB with recorders, VARA HF MPP 5 KB runs 0005-0008. |
| VARA HF MPP 5 KB re-run done at station 2 ALC -5 (14 Dec) | `fade-vara-mpp-5k-rerun` (6 runs: MPP at 15/5/0 dB, 2 each, Text_5KB x 10); VARA HF 4.9.1, relay, Express 1.8.6.6, channel over USB (firmware 2.06), **station 2 VARA ALC Drive Level -3 -> -5 (level change in the stage, recorded here; station 1 stays -3)** | **60/60 delivered, all identical**, all 6 runs completed, connect 8-9 s. Measured S:N 11.83 / 11.69, 4.64 / 4.32 and 0.44 / 0.44 dB at 15 / 5 / 0; net bit/s 626 / 657, 180 / 181, 131 / 134. About 1-2 dB lower measured S:N than 24 Nov and 15-20 % lower rates at 15 and 5 dB (inference: the 2 dB lower level; not tested at -3); the 24 Nov rates stand as the original data. **Attempts:** 12 Dec 16:06 to 13 Dec 07:50 all 6 `dnc` (operator error: a PowerShell regex edit of station 1's `RMS Express.ini` merged lines and lost `Vara P2P Center Frequency`, fixed 13 Dec 12:50; kept as `-failed-20261212`); 13 Dec 12:50 run 0001 max-hold 1,357 mV p-p at ALC -3 (over 1,200), so ALC lowered to -5 by the operator's choice (`VARA.ini` backup `.before-alc-5-20261213`; kept as `-aborted-20261213`); max-hold 1,071 at -5; run peaks 899-1,049 mV p-p. | Results in [7-fading.md](results/7-fading.md). **Aether HF fading is next, level check first** (`lvl-aether-fade`): tx_level 0.35 may be too hot on fading (ULTRA peaked 1,343 mV p-p on MPM at 0.35). Then ARDOP 1.0.2.9 50 KB rerun with recorders. |
| WGN and fading reports updated for ARDOP 1.9.0.594 and the VARA HF MPP 5 KB re-run (14 Dec) | `docs/fading-report.md` (commit 6ae3b28): 594 added to all charts and tables (50 KB only, 180/180), VARA re-run shown as a separate labelled table, not pooled with the 24 Nov runs. `docs/wgn-report.md` (commit 617f0e7): 594 added at the three floor-check settings only (IONOS 40/35/30, 50 KB, 60/60), 587 Burst data kept for the rest of the range (owner's decision). PDFs and chart data regenerated | Reason: Phil plans to release 594 publicly, so both reports should carry the newest data. The 594 WGN points are not like for like with the 587 sweeps: drive 80 vs an effective 90, Express 1.8.6.6 vs 1.8.6.5, three settings only; the 5 dB gap at setting 40 (23.5 vs 28.5 dB measured) is untested and stated as inference. No 594 WGN sweep, 5 KB or crest runs exist. Both reports keep the "development build, not published" label until Phil releases; change it then. `data/` export of the 594 and floor campaigns still pending (needs `redact.local`). **Testing on hold (14 Dec, operator): next is Rick Muething's requested testing.** Aether HF fading (`lvl-aether-fade` and the two campaigns, tomls written, uncommitted) and the ARDOP 1.0.2.9 50 KB rerun with recorders wait. Bench left idle: Aether daemons at `tx_level` 0.35, station 2 Winlink callsign VE3XZQ, recorders running (started 14 Dec 11:33, 30 h). |
