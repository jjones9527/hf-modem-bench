# Test protocol

Status: **in use** (reviewed 15 Nov 2026). The current staging, metrics and decisions are in [test-plan.md](test-plan.md), which takes precedence where the two differ; results are in [results-log.md](results-log.md).

Simulator references are to the *Teensy IONOS HF/VHF-UHF Channel Simulator* manual, rev 2.03 (KN6KB, 25 Nov 2020), and to N5TW's *A comparison of Winlink digital mode performance… Take Three* (Nov 2020). Both are available from winlink.org/content/ionos_simulator.

## 1. Purpose and scope

The aim is to compare software HF modems used with Winlink Express on a repeatable bench. Two Winlink Express instances run peer-to-peer sessions through one IONOS simulator. Between runs only two things change: the modem and the simulator settings. This is the method N5TW used, which makes his published curves a useful sanity check.

**Modems in scope:** ARDOP 1.0.2.9 (and later a 1.0.3.x development build), Mercury 1.9.23, Data2G 0.4.2, VARA HF 4.09, and on the operator's request Modem73, Aether HF and ULTRA. Data2G, Mercury and VARA connect through the VARA host interface. Versions are recorded per run. Pactor is out of scope because it needs dedicated hardware and can't be tested with sound cards.

### Limitations (state these in every report)

- **Audio only.** The bench passes audio between sound devices. It doesn't exercise a transmitter's ALC, PA linearity, IMD or thermal limits, or a receiver's AGC. Dense constellations such as 64- and 256-QAM are the most sensitive to these effects, so on-air results for high-rate modes can fall short of bench results. The IONOS display shows the signal's crest factor (PEP ÷ average power). Record it per modem, because a low crest factor at full PEP can exceed a real transmitter's thermal or linearity limits.
- **A simulated channel isn't the real ionosphere.** IONOS is a Watterson model with fixed presets:
  - It has no Flutter profile.
  - It has no CW interferer or impulsive-noise (QRN) source.
  - Frequency offset and drift can't be combined with multipath.
- **Symmetric channel.** One simulator in half-duplex mode applies the same channel model in both directions (manual §4, Fig. 7). An asymmetric channel would need two units.
- **One payload.** The workload is a single incompressible payload, so results don't show the effect of B2F compression on typical text traffic.

## 2. Bench setup

- **Wiring and levels:** follow [bench-setup.md](bench-setup.md). Use one IONOS in a half-duplex, symmetric setup, one station per channel (current mapping in [test-environment.md](test-environment.md)). Fit isolation transformers if any hum or ground-loop noise appears; N5TW used them on every connection. Use 3 kHz bandwidth for all HF testing.
- **Record the bench state with every campaign:** the tone check (`levels-tonecheck.json`) and 16QAM path check (`qam-precheck.json`) are copied into the campaign folder before it starts, and [test-environment.md](test-environment.md) and the results log record devices, levels, IONOS gains and software versions.
- **Clocks:** Winlink and ARDOP log in **UTC** to the second, and `hfbench` stamps in UTC. The runner now runs on the Windows bench machine itself (Python 3.12), so its stamps share the logs' clock. The Windows Time service is stopped, so that clock can drift from true UTC (about 0.5 s on 10 Nov), which doesn't affect matching.
- **Two Winlink instances:** both run on one Windows machine from separate installs, `C:\RMS Express` and `C:\RMS Express 2`. Each install has its own callsign and its own logs, so every session is logged from **both ends**. Because both instances share one clock, the two logs line up to within a few seconds. See [log-formats.md](log-formats.md).

## 3. Levels and SNR calibration

### SNR reference bandwidth

IONOS sets S:N from −40 to +40 dB in 1 dB steps, measured in its **3000 Hz** operating bandwidth (manual §3.2, §3.5). This toolchain uses 3000 Hz as the reference and records the bandwidth on every run.

Two conversions are needed when comparing results:

- **To the 2500 Hz convention:** SNR₂₅₀₀ = SNR₃₀₀₀ + 10·log₁₀(3000/2500) = SNR₃₀₀₀ + 0.79 dB.
- **To a modem's own bandwidth:** SNR in the modem's bandwidth = SNR₃₀₀₀ + 10·log₁₀(3000/BW). This is +1.2 dB for 2300 Hz and +7.8 dB for 500 Hz. When modes of different bandwidths share a plot, label which reference the axis uses (manual §3.5).

### Self-test

Run the IONOS self-test at the start of every campaign:

1. Connect a stereo patch cord from output to input.
2. Turn the Mode knob 17 clicks clockwise from power-on to reach TEST3K.
3. Confirm that every reading is green, which means within ±1 dB.

Record the result. This replaces an external level-meter check of the simulator itself.

### Levels (manual §3.4 and §4.1)

- The simulator's internal level (`Lvl=`, mV p-p) must stay between 200 and 1200 mV p-p and must **never exceed 1200 mV**. A red level warning means clipping. N5TW set each modem's output to about 450 mV p-p.
- Set levels on the **worst multipath preset at low S:N**, because that's where the peaks are largest. Then save the gains to EEPROM.
- Match the two modems' input levels to each other. With one simulator, unequal Ch1 and Ch2 levels make the channel effectively asymmetric.
- Recheck levels at every modem change, because each modem drives the sound device differently. Record the `Lvl=` and crest-factor readings in the run notes.
- If a run shows a red level, mark it `invalid`.

### Per-direction S:N check (ARDOP)

ARDOP logs the S:N it measured on received leaders, in a 3 kHz noise bandwidth, which is the IONOS reference. Its session statistics give one value per station, so each direction is measured separately. With one IONOS unit in symmetric mode, both directions should read close to the IONOS setting.

**Measure the true S:N with `hfbench audio listen`, not with the modem's own estimate.** ARDOP's `Full` estimate is meaningless (1–2 dB). Its `Early` estimate reads several dB low and scatters. On 11 Nov at WGN 20, ARDOP's 2000 Hz data frames measured 14 dB, about 6 dB under the setting, while its control frames measured about 19 dB.

- In the pilot, at those points, compare the measured S:N for each direction with the setting.
- If the two directions differ by more than about 2 dB, treat it as a level fault and mark the run `invalid`.

The first logs (10 Nov 2026, back to back without IONOS) show why this check matters:

- One direction's S:N stepped down from at least 20 dB to about 13 dB between sessions.
- In that direction the link stayed at 4PSK.2000, while the other direction ran at 16QAM.2000.
- Transfers in the weak direction took about twice as long, roughly 720 bit/s against 1,500 bit/s.

The Winlink log alone would have reported this as "the modem is slow one way". [bench-setup.md](bench-setup.md) gives the level-matching procedure.

### Path-quality check (before every campaign)

The tone check and the S:N measurement can both look fine on a bench that still
damages multi-carrier QAM. See the results log for 11–12 Nov: a loose plug,
an IONOS stuck in a multipath-like state, and an adapter with an input timing
fault. So before every campaign, and after any change at the bench:

1. **Reboot the IONOS if its front panel was used.** Its serial reset commands
   don't undo every menu change.
2. Check that every 3.5 mm plug is fully seated.
3. If Windows re-detected a USB audio device (it shows a new name such as
   "3- USB Audio Device"), set its levels, balance, AGC (off), enhancements (off)
   and format (48 kHz, 16-bit) again. `scripts/windows/hfbench_fx.ps1` shows
   whether enhancements are disabled.
4. Run the tone check (`hfbench audio check --snr 20 40`). The transmit and
   receive mismatches must be within 1 dB.
5. Run the 16QAM path test (`hfbench audio qam --snr 40 40`). Syba → Syba must be
   **flat (tilt < 0.5 dB) and at least 19 dB MER**. A periodic ripple across the
   carriers means the IONOS needs a reboot. Record every path's MER, its
   low/high-carrier MER and its tilt with the campaign: they are the bench's
   per-direction quality and belong in the report.

The bench's known limit (12 Nov calibration): the Sabrent adds an 8.4 dB
low-pass tilt when it plays, and an intermittent timing wander when it records.
The Syba → Syba path tops out at about 20 dB MER. Results above about 20 dB true
S:N on 16QAM-class modes are bench-limited.

## 4. Workload

- **Workload (revised 12 and 13 Nov 2026): one-way, 10 messages per run over one fixed hardware path**, so every modem is measured over the same path. **From the ARDOP sweep (13 Nov) on, the data goes from station 2 (VE3XZQ, Sabrent playback) to station 1 (VA3ZTF, Syba capture)** (`hfbench messages build ... --s1-messages 0 --s2-messages 10`). The Sabrent's playback impairment (an 8.3–8.4 dB low-pass tilt) has been the same at every check, while its capture side degraded from 18.7 to 14.7 dB 16QAM MER between 12 Nov 20:40 and 13 Nov 16:25. A stable impairment keeps a long sweep repeatable. The campaigns oneway28 (1 → 2) and oneway28r (2 → 1) gave ARDOP the same speed and failure rate in both directions. The receiving station sends nothing, and the sender's partner's Outbox must be empty. Campaigns before `oneway28` used the original rule: **5 messages queued at each station**, 10 per run, each with one 51,200-byte attachment from the fixed set `Text_50KB`, which has 10 unique files. The files are random UTF-8 text, about 6.4 bits per byte, so B2F compresses each to about 82% (about 42.2 KB on the air). Their compression ratios agree to within 0.1%, so content doesn't affect timing. That stability is what matters, more than strict incompressibility. The set hash (`hfbench payload hash Text_50KB`) is in the matrix and on every run-sheet row. Each station always sends the same five files; the matrix comments list them. Never edit or regenerate these files. `hfbench payload make` remains available for making a new binary set if one is ever needed.
- **What goes over the air:** B2F carries an attachment as raw bytes; base64 appears only in Winlink's on-disk `.mime` copy. It then compresses the whole message. The logged uncompressed size, 51,433 bytes, is the 51,200-byte file plus about 230 bytes of headers. The compressed size, about 42,200 bytes, reflects the files' random-text content. Goodput is computed on the *compressed* size from the `FC EM` proposal line, because that's what actually crosses the channel.
- **Run length:** the IONOS manual (§7.1) recommends at least 5–10 minutes per run. That gives adaptive modems time to settle and averages out slow multipath fading. N5TW sized transfers per mode: 120 KB for fast VARA and Pactor cases, 32 KB for slower ones, and 4–10 KB for ARDOP and WINMOR. No single size suits both VARA at 30 dB and ARDOP at 0 dB, so the two rules below apply (decided 13 Nov 2026).
- **Time box (every run):** each run stops after its 10 messages **or 60 minutes of session time**, whichever comes first (`time_box_minutes = 60` in the matrix; `abort_minutes = 90` stays as a safety net). At the box the runner ends the session and records the outcome **`timeboxed`**, with the number of messages delivered. A timeboxed run is **not a failure**: it measures how much a modem delivers in an hour. The message in progress when the box closes is counted as *cut*, not as failed.
- **Payload by S:N:** test points whose **measured data S:N is 10 dB or more** use `Text_50KB`. Points **below 10 dB** use `Text_5KB`: 10 files of 5,120 bytes, each the first 5,120 bytes of the Text_50KB file with the same name (`hfbench payload derive payloads/Text_50KB payloads/Text_5KB --bytes 5120`, set SHA-256 `85741279…384d4`). B2F compresses them to 84.1–84.5% (Text_50KB: about 82%). A matrix uses one set, so the small-payload points are a separate campaign, named with the suffix `-5k`.
- **Overlap point:** at each modem's 10 dB point (per profile), runs are made with **both** sets. Smaller messages carry relatively more per-message overhead (proposal, handshake and turnaround), so their goodput reads lower at the same S:N. The overlap point measures that offset, so the two parts of each curve can be joined.
- **Reporting:** every chart and table states which payload set each point used and marks the switch at 10 dB. Message success and goodput are only compared within one set. Net throughput (delivered bytes ÷ session time) is the measure that carries across the switch.
- **Partial results:** because the workload is split into 10 messages, a run that is time-boxed or fails still yields the number of messages delivered and a goodput for each completed message.

## 5. Channel profiles

IONOS offers fixed two-path (or four-path) Watterson presets. Delay and Doppler spread can't be set independently.

| IONOS preset | Doppler spread (Hz) | Delay (ms) | Standard equivalent |
| --- | --- | --- | --- |
| WGN | none | none | AWGN baseline |
| MPG | 0.1 | 0.5 | CCIR 520-2 Good / F.1487 mid-latitude quiet |
| MPM | 0.5 | 1 | CCIR 520-2 Moderate / F.1487 mid-latitude moderate |
| MPP | 1 | 2 | CCIR 520-2 Poor / F.1487 mid-latitude disturbed |
| MPD | 2 | 4 | IONOS "Multipath Disturbed"; not one of the CCIR 520 profiles |

**Source of the figures:** they come from the IONOS manual rev 2.03 (specifications page) and N5TW p. 6. The manual says its presets follow CCIR/ITU 520-2 and F.1487. The F.1487 equivalence in the table hasn't been checked against the recommendation text. That check only affects how the profiles are named in a report, because the IONOS values are what's actually used.

### Changes from the original plan

- **Flutter (0.5 ms / 10 Hz) is dropped.** IONOS has no such preset. IONOS flat fading (FADE DEPTH and FADE FREQ, WGN only) is not a substitute, because it has no frequency selectivity or Doppler spread. It can still run as a separate impairment, labelled as flat fading.
- **MPD is added** as the harshest condition available.
- **Number of paths:** 2. This matches N5TW and the CCIR two-path model. The setting is `ionos.multipaths` in the matrix.
- **No seed control.** IONOS has no random seed, so each run sees a different fading realisation (manual §7.1). That makes replicates essential. Report the spread between replicates, and use 5 replicates near the knee.

## 6. Test matrix and staging

Matrices are TOML files; see `runs/example-matrix.toml` and `runs/example-impairments.toml`. `hfbench sheet` expands a matrix into an ordered run sheet. Each row includes `ionos_commands`, the exact IONOS command sequence for that run, for example:

```text
BANDWIDTH:3000; MULTIPATH:2; OFFSET:0; FADE DEPTH:0; FADE FREQ:0; FM DEVIATION:0; FM RATE:0; MPP:10
```

The sequence resets every add-on explicitly, so nothing carries over from the previous run. Set the values with the knobs or send them over USB serial. The commands are the same in both cases (manual Fig. 9 and Fig. 10).

### Stages

> **Revised 13 Nov 2026:** the current staging, metrics and decisions are in [test-plan.md](test-plan.md). The stages below are the original plan.

1. **Pilot** (about 10 runs). Check that the pipeline matches actual transfers: payload delivered intact, stamps line up with Winlink log sessions, and goodput is plausible against N5TW's curves for VARA 2300 and ARDOP 2000.
2. **Coarse pass.** All modems × {WGN, MPG, MPM, MPP, MPD} × S:N {30, 20, 10, 5, 0} dB × 3 replicates.
3. **Targeted pass.** Refine the SNR around each modem's knee for each profile with `snr_by_profile`, using 1–2 dB steps and 3–5 replicates.
4. **Impairment pass (WGN only).** IONOS ignores offset, fade and FM on multipath presets and shows "no FM or Offset!", so the matrix loader rejects that combination. Run at an S:N a few dB above each modem's WGN knee:

   | Impairment | IONOS setting |
   | --- | --- |
   | Frequency offset | `OFFSET` ±20, ±50 Hz (range ±200 Hz in 10 Hz steps) |
   | Slow drift | `FM DEVIATION` and `FM RATE`, for example ±10 Hz at 0.1 Hz |
   | Flat fading | `FADE DEPTH` and `FADE FREQ` |
   | SNR step (adaptation speed) | Send a new mode command mid-run, for example `WGN:5`, and stamp it with `hfbench mark "WGN:5"` |
   | CW interferer, QRN | **Not supported by IONOS.** These would need external audio summing, so they're deferred. |

**Run order:** runs are blocked by modem, because changing modems is slow and error-prone. Within each block the order is randomised with a recorded seed, so slow drift in levels or temperature doesn't line up with S:N or profile.

## 7. Run procedure

### Fully automated (Winlink Express driven by hfbench)

Once per campaign, on the Windows bench machine:

```text
hfbench sheet runs\<campaign>.toml
hfbench messages build -d runs\<campaign> --payloads <folder with Text_50KB> --s1-call VA3ZTF --s2-call VE3XZQ --s1-messages 0 --s2-messages 10
```

`messages build` writes `messages\station1.template.xml` and `station2.template.xml`. Each holds that station's messages (all 10 at station 2 for the one-way workload) with their attachments already encoded. Per run, only the Message-IDs, the date and the run ID in the subject change, so every run's messages are byte-identical in size. Fresh IDs are needed because a receiving station rejects IDs it has already seen.

Then, with both Winlink Express instances open and **both Peer-to-Peer Session windows open and listening**, with station 2's set to call VA3ZTF, start the runner in the desktop session. Over SSH this is `hfbench_start_campaign.ps1 -Campaign <campaign> -MaxRuns N -AutoContinue -Recover` (add `-Relay` for VARA-protocol modems), which runs:

```text
hfbench run -d runs\<campaign> --automate --auto-continue 120 --recover
```

For each run, the runner:
1. Refuses to continue if either Outbox isn't empty.
2. Moves stale `Partials` to `quarantine\<run>`.
3. Imports both stations' messages for the run.
4. Sets the IONOS.
5. Presses **Start** in station 2's session window.
6. Detects the session from station 1's log. If the call fails (the session window
   returns to Listening with no session), it calls again, up to `abort_retries` calls,
   then records `dnc`.
7. Presses **Abort** at the 60-minute time box (`timeboxed`) or past the abort time.
8. Records the outcome from the run's own 10 Message-IDs, and after a failure runs the
   recovery below.

Keep the mouse and keyboard off the Winlink windows while it runs. Press `q` during the pause between runs to stop.

### Semi-automatic (used before the automation; still works)

Open a Command Prompt **on the Windows bench desktop** and run:

```text
hfbench run -d runs\<campaign>        (defaults: --port COM3  --winlink-dir "C:\RMS Express")
```

For each run, `hfbench run` does the following:

1. Sends the run's IONOS commands over COM3 and records every `OK`. It stops if the unit rejects a command.
2. Asks you to start the Winlink session. Queue the payload and click **Start** on station 1.
3. Finds the session in station 1's Winlink log and stamps the start and end times **from the log's own UTC timestamps**.
4. Applies the abort rule:
   - If no connection is made within `abort_minutes`, the run is recorded as `dnc`.
   - If a session runs past the limit, it sounds an alert. Disconnect in Winlink, and the run is recorded as `dnc`.
5. Records `completed` when the session closes with all `payload_messages` delivered, then waits for Enter before the next run. Type `q` to stop.

While a run is waiting, press **`i`** to mark it `invalid` (a bench fault) or **`d`** to mark it `dnc`. Runs marked `invalid` are repeated automatically. A run interrupted by a crash resumes when you start again.

| Other commands | Use |
| --- | --- |
| `hfbench ionos probe` | Checks the IONOS answers; sends an invalid command, so it changes nothing |
| `hfbench ionos send "WGN:20"` | Sends one command by hand |
| `hfbench ionos apply -d … <run_id>` | Applies one run's settings |

### Which modem ran

VARA HF, Data2G and Mercury all connect to Winlink Express through the VARA interface, so the Winlink log calls all three "Vara HF P2P". The modem is therefore taken from the run sheet. Before a campaign block, also:
- **Start only that modem's programs, one copy per station.** Never leave two VARA-type modems running at once. Mercury's GUI can keep running after its window is closed, so check the process list (the campaign start script refuses to start with other than one `mercury-ui.exe` per station).
- **Check the version** shown on screen against the run sheet.
- **Ports:** station 1's modem on 8300/8301, station 2's on 8310/8311, with station 2's Winlink on the relay at 8320/8321. Close the Ardop P2P session windows first (station 2's ARDOP TNC uses 8300).

### Winlink Express's P2P inactivity timer and the bench relay (15 Nov 2026)

In a P2P session Winlink Express sends `DISCONNECT` to a VARA-protocol modem 5 minutes
after its last write to the modem's data port, and logs "P2P session inactivity
timeout. Disconnecting." It hands the modem the whole message in one write, so any
message that takes more than 5 minutes to send triggers it; BUFFER, PTT, BITRATE and SN
reports don't reset it. VARA HF then ends the link once the current message is
through; Mercury reports `DISCONNECTED` at once and finishes on the air. Either way the
receiver's receipt never reaches the sender, the delivered message stays in the
sender's Outbox, and the rest of the run's messages aren't sent. ARDOP sessions don't
see it. No setting for it was found. Evidence: results-log.md, "Relay trace".

For VARA-protocol modems the bench therefore runs station 2's Winlink through
`scripts/vara_relay.py --hold-timeout-disconnect` (D6 in test-plan.md). The relay
passes every byte unchanged and logs the control port, and answers a `DISCONNECT`
with `OK` itself when the host has written nothing for at least 240 s and the modem
still reports bytes to send; any other `DISCONNECT` goes through. Winlink then carries
on normally ("Completed send", next message). Every held DISCONNECT is in the relay
log, and every VARA-protocol result is labelled with the relay.

### Manual (no serial, or for debugging)

```text
hfbench next  -d runs/<campaign>             # shows the next run and its IONOS commands
hfbench start -d runs/<campaign> <run_id>    # right before connecting
hfbench mark  -d runs/<campaign> "WGN:5"     # only for mid-run events
hfbench end   -d runs/<campaign> completed   # or dnc / invalid, with --notes "..."
```

### After a link error

Close and restart **both** Winlink Express instances, including their TNC windows, before the next run. On 11 Nov a session started straight after a "Received data stream not correct format" failure hit the same error at the same byte index within 9 s.

### Abort rule

Every run is time-boxed at `time_box_minutes` (60). As a safety net, a run is aborted after `abort_minutes` (90 in the current matrices) or `abort_retries` failed calls (3), whichever comes first. N5TW reports that ARDOP often dropped links on MPP at low S:N. Record those runs as `dnc` rather than rerunning them until one succeeds.

### Outcomes

| Outcome | Meaning |
| --- | --- |
| `completed` | The payload was delivered within the abort rule. |
| `timeboxed` | The 60-minute time box ended the session; the messages delivered are counted. Not a failure. |
| `dnc` | Did not complete under the abort rule. This is a **result**, and it counts against completion rate. |
| `invalid` | Bench fault, such as a wrong setting, a red level warning or operator error. It is excluded from results. Repeat the run with `hfbench start --retry`. |

Every attempt is kept in the event log (`events.jsonl`, append-only). The manifest has one row per attempt and marks the final one.

### Automation status

| Status | Item |
| --- | --- |
| Done | IONOS serial control, log-based stamping, the abort rule, time box and outcomes (`hfbench run`) |
| Done | Winlink Express automation: message import, Start/Abort, failed-call re-calls, automatic recovery (`--automate --recover`) |
| Done | Tone check, 16QAM path check and S:N recording (`hfbench audio check / qam / listen`); see bench-setup.md |
| Done | Bench relay for VARA-protocol modems (`scripts/vara_relay.py`) |
| Next | A timed mid-run SNR step, for the `snr-step` impairment |
| Next | Running the pre-checks automatically before each campaign |

Audio and GUI automation have to run in the desktop session. SSH sessions on Windows are session 0, which can't use the sound devices or windows.

**Serial link (IONOS firmware 2.03):** the unit ignores lines ending in a bare CR, although the manual says CR. A line ending in LF or CR+LF works, so `hfbench` sends CR+LF. Replies are `OK` or `?`. The baud rate makes no difference.

### S:N axis for the report (decided 13 Nov 2026)

Each modem puts out a different average power at a given drive level, and ARDOP's
own varies with the frame type it picks (its PSK frames arrive 2.7–6.2 dB below its
4FSK frames). Two options were considered: the IONOS setting with equal *peak* drive
(N5TW's convention), or the measured S:N. **Decided:** each modem's drive is set for
**equal average power** at the IONOS reference (D5), and every chart uses the
**measured data S:N** from `hfbench audio listen-report` (test-plan.md). The IONOS
noise isn't linear in the setting, so the setting is recorded but not used as the axis.
Each point's frame or mode mix is reported with it.

### Automatic recovery after a failed run (`--recover`, built and tried on the bench 12 Nov 2026)

A failed run (dnc) leaves messages in an Outbox and often a Winlink instance in a
bad state, so the next run can't start. With `hfbench run --automate --recover`
(`hfbench_start_campaign.ps1 -Recover`), the runner repeats the operator's manual
reset and then carries on:

1. abort the session if it is still connected;
2. select every Outbox message at both stations and press **Delete** (they go to
   Deleted Items);
3. close both session windows (**Exit**), then both Winlink Express instances;
   any process of that install still running after 60 s is force-stopped;
4. move partial files to `quarantine/<run_id>` (kept for `scripts/check_partial.py`);
5. start both instances, open the modem's session type from **Open Session:**
   (Ardop P2P: the ARDOP TNC starts with it; Vara HF P2P for VARA-protocol modems, whose
   programs are never stopped by recovery), and wait until **Start** is enabled;
6. check both Outboxes are empty.

Each recovery is recorded as a `recover` event and shows in the manifest's
`notes` ("recovery ok at …"). If recovery fails twice in a row, the runner stops for
the operator. `hfbench recover -d runs\<campaign> <run_id>` runs the same reset by
hand.

**Bench trial (12 Nov 2026, 21:40–22:10, operator watching):** each step was run
alone with `scripts/windows/hfbench_ui_do.ps1` and then as a whole. Results:
- Delete removed all 6 leftover Outbox messages in one go (15 s) without a
  confirmation box.
- Session window **Exit** and closing Winlink Express needed no confirmation.
  ARDOP_Win exits with its session window, so ports 8200/8300 are free on restart.
- **Open Session:** opens Ardop P2P, and the TNC starts with it (about 17 s to
  "Disconnected/Listening" with Start enabled).
- The full `hfbench recover` took **75 s** for both stations, with no force-stop needed.
- Winlink is started through its own scheduled task (`hfbench_winlink_<install>`,
  no time limit), not as a child of the runner, because Task Scheduler can kill a
  task's child processes.
- Fixed during the trial: a window that is closing can refuse UI Automation access,
  so the window search now skips windows it can't read.
- Found at the first import after a recovery restart (oneway28r, 22:38): in a
  restarted instance, Winlink's dialogs (Import, message boxes) appear as children
  of the main window, not as top-level windows. Dialog searches now look in both.

### Check the mode the modem actually ran (added 5 Dec 2026)

A modem's headline mode can be off by a host setting. ARDOP 1.0.3.587's Burst mode ran in none of our 36 sessions
because Winlink Express sent a 2000 Hz bandwidth. **Before every calibration with a new build, read the TNC's own log**
(for ARDOP: `BURST-SELECTION`, `SESSION BW`, the capability offer, and the frame types used) and confirm it shows
the mode under test. Put the line in the stage file. Any host-side bandwidth or mode setting counts as a modem setting
(see below) and is recorded.

### Modem settings that only matter on the air

A busy-channel detector protects other stations. On the bench there are none, and at
low IONOS noise ARDOP's detector false-triggered on the bench's own noise and blocked
every call. **Run each modem with its busy detector off** (ARDOP: BusyDet = 0, set
13 Nov 2026), and record the setting per modem in test-environment.md.

## 8. Metrics

| Metric | Definition |
| --- | --- |
| **Goodput** | Compressed message bytes (`FC EM` line) × 8 ÷ Winlink's per-message transfer time, which runs from "Sending/Receiving" to "Completed/received". Reported **per direction**, and in **bytes/min** as well to compare with N5TW. Session-level figures, which include the handshake and turnarounds, are reported separately. |
| **Session time** | Connect to disconnect, including handshake. |
| **Completion rate** | Completed runs ÷ (completed + dnc) at each point. Timeboxed runs are counted separately and are not failures (§4). Per-message success and net throughput are the main reliability measures; see [test-plan.md](test-plan.md). |
| **Messages delivered** | Per run, if the workload is split into messages. |
| **Retries** | Winlink logs don't record them. For ARDOP, the ARQ session statistics give failed decodes and mode shifts, and the debug log gives a per-frame timeline with ACK/NAK records. Other modems need their own logs. |
| **Knee SNR** | Superseded by test-plan.md: the lowest measured S:N with message success ≥ 90% and net throughput ≥ 10% of the modem's best. Use 5 replicates near the knee. |
| **Shannon efficiency** | Goodput (bit/s) ÷ C, where C = B·log₂(1 + SNR) and B = 3000 Hz, matching the IONOS reference bandwidth. Results may also be quoted against each modem's occupied bandwidth, labelled as such. |

Report the **median and range** (or IQR when n ≥ 5) for each point, along with n.

## 9. Privacy

Real logs contain callsigns, grid squares and subjects. `logs/`, `runs/<campaign>/` and `reports/` are git-ignored. Test fixtures under `tests/fixtures/` must be redacted before they are committed.

## Open questions

1. ~~Which modems and versions?~~ See §1 and test-plan.md. Still open: VARA HF registration for the second station (D2).
2. ~~IONOS firmware and serial?~~ Firmware 2.03; USB serial on COM3, used for all automation.
3. ~~Are the two Winlink Express instances on one Windows machine or two?~~ One machine, with two installs.
4. ~~What is the payload?~~ 10 messages one way per run, Text_50KB or Text_5KB; see §4.
5. ~~Personal or published?~~ **Published.** Callsigns VA3ZTF and VE3XZQ may appear. Report replicates, spread and calibration in full.
6. Are CW-interferer and QRN tests wanted badly enough to build external audio injection?
