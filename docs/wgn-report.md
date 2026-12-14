# HF modems for Winlink in white noise: full report

**ARDOP (three builds), Mercury, Data2G, VARA HF, Aether HF and ULTRA on one bench, 13 November – 12 December 2026**

This report gives every result from the white-noise stage of hf-modem-bench, how each was
measured, and how far each can be trusted. Its purpose is to help Winlink users choose a modem.
A shorter summary is in [interim-report-wgn.md](interim-report-wgn.md). The day-by-day record,
including every fault, is in [results-log.md](results-log.md).

**Scope.** Every result here is in white noise only: a steady channel with no fading and no
multipath. Real HF fades, and the order can change in fading channels, which are tested next.
Results apply to the versions named.

**Updated 14 December 2026: ARDOP 1.9.0.594 floor check.** ARDOP_Win 1.9.0.594 (a development build, not published; its
developer plans to release it publicly, and this label will change then) was run on white noise at three IONOS settings
only (40, 35 and 30), two runs each, 50 KB messages, on 11–12 December. It is in the summary, the side-by-side table, the
charts (brown) and section 5. **It was not swept: the 587 Burst sweeps stay as the reference for the rest of the S:N range, and
594 is shown at the three settings it was measured at.** The comparison with 587 is **not like for like**: 594 ran at Express
`Drive Level` 80 on Winlink Express 1.8.6.6, the 587 sweeps at drive 90 (effective) on 1.8.6.5 (section 6).

**Updated 8 December 2026: ARDOP 1.0.3.587.** ARDOP 1.0.3.587 (a development build of the next ARDOP, using its
new Burst mode at 2400 Hz) was tested on 6–7 December and is now in the summary, the comparison tables, the charts
(pink) and section 5. It is a **development-build** result. Its first run on 4–5 December is not used: every session
ran in ARDOP's older 2000 Hz mode, because Winlink Express's own bandwidth setting overrode the TNC's. The developer
supplied a patched Express (1.8.6.5) and the sweeps were repeated in full with Burst confirmed in every session's log.
The IONOS was on firmware 2.06 for these runs (white-noise processing is the same as on 2.03).

**Updated 6 December 2026: PACTOR 4 reference.** The report now shows PACTOR 4 for comparison
(section 4, "Against PACTOR 4"). We have no PACTOR 4 hardware, so those figures are N5TW's, from his
published 2020 IONOS study, not measured on this bench, and carry caveats the section lists.

**Corrected 9 December 2026: PACTOR 4 figures.** The first version read the PACTOR 4 curve off a chart. N5TW's
workbook is published with the IONOS firmware, so the figures now come from its numbers. Six of the seven points
moved by 1 % or less; **the 0 dB point was wrong: 218 bit/s, not 133.** The 0 dB percentages in section 4 changed
accordingly (for example ARDOP 1.0.3.587 199 % instead of 327 %, Data2G 243 % instead of 398 %, VARA HF 74 %
instead of 121 %), and the sentences that rest on them were revised.

**Updated 6 December 2026: ULTRA.** ULTRA 0.6.4.5-pre-alpha, a development build, was tested on 5–6
December. Its earlier version (0.6.2) couldn't be tested here because it answered its own
signal on the bench; 0.6.4.5 works, and its results are now in the summary, the comparison
tables and the charts (red). Every ULTRA result is a **development-build** result and ran through
the bench relay (section 3). The IONOS simulator was updated to firmware 2.06 after these runs; its
channel processing for white noise is the same.

**Updated 1 December 2026: Mercury.** Mercury 1.9.23's receiver froze in half of the long sessions in
the first round (13–17 November). Its developers fixed that, and Mercury was re-tested on 30
November – 1 December with a development build, `mercuryv2` 19947164 (29 November, newer than the
1.9.26 release). The summary, comparison tables and charts now show that build. Mercury 1.9.23's
results and what went wrong with it are kept in section 5.

## Contents

1. [Summary](#1-summary)
2. [Modems](#2-modems)
3. [How the tests were done](#3-how-the-tests-were-done)
4. [Results compared](#4-results-compared)
5. [Results by modem](#5-results-by-modem)
6. [Fairness and limitations](#6-fairness-and-limitations)
7. [Data and reproducibility](#7-data-and-reproducibility)

## 1. Summary

| Modem | Top speed (net) | Lowest S:N still delivering | Integrity and stability | Connect |
|---|---|---|---|---|
| **ARDOP 1.0.3.587 Burst (dev)** | **5,479 bit/s** (28.5 dB) | −3.9 dB (234 bit/s, 30 of 30 delivered; the lowest setting tested, so its limit is lower) | no corruption, no stall in 300 messages | 4–8 s |
| **ARDOP 1.9.0.594 Burst (dev)**⁴ | 6,280 bit/s (23.4 dB; floor check, 50 KB, two runs) | not measured: the lowest of its three settings was 20.3 dB (5,964 bit/s, 20 of 20 delivered) | no corruption, no stall in 60 messages | 4–8 s |
| **Data2G 0.5.1** | 5,233 bit/s (29.4 dB) | **−13.9 dB** (15 bit/s; its limit is lower) | no corruption, no hang in 409 messages | 4–5 s |
| **VARA HF 4.9.1** | 3,341 bit/s (25.8 dB) | −9.4 dB (20 bit/s); nothing at −12.4 dB | 1 corrupted message in 320, caught by Winlink | 8–9 s |
| **ULTRA 0.6.4.5 (dev)** | 2,744 bit/s (23.8 dB) | 3.4 dB (302 bit/s, marginal: 2 of 3 runs); nothing at 0.7 dB | no corruption in 174 messages; every session below its limit ended without delivery | 16–21 s |
| **Aether HF 0.2.0-beta.159** | 2,637 bit/s (28.8 dB) | −11.3 dB (20 bit/s); nothing at −13.9 dB | no corruption, no hang in 339 messages | 12 s |
| **Mercury dev 19947164** | 1,331 bit/s (11.8 dB) | −9.0 dB (30 bit/s, 3 of 10 in an hour) | no corruption, no freeze in 31 sessions; 1 session lost to the receiving Winlink's timer (bench setting, since fixed) | 8 s |
| **ARDOP 1.0.2.9** | 1,259 bit/s (21.9 dB) | about −3 dB; nothing at −6.0 dB | 6 corrupted messages in 328, caught, all at 15–18 dB | 6–7 s |

⁴ Three IONOS settings only (40, 35, 30), two runs each, at Express `Drive Level` 80 on Winlink Express 1.8.6.6. The row is placed
beside 587's, not ranked against it: the drive, the Express version and the S:N coverage differ (section 6).

Speeds are **net**: message bytes delivered × 8, divided by the whole session time from connect
to disconnect. That is what a user waits for. S:N is the signal-to-noise ratio **measured at
the receiver** for each modem's own data frames, in a 3 kHz bandwidth.

- **ARDOP 1.0.3.587 (development build, Burst mode)** is a large step over ARDOP 1.0.2.9 and
    level with Data2G. At the same measured S:N and payload size its speed is 105–112 % of Data2G's
    from 19 to 28 dB (50 KB) and 89–116 % of it from 1 to 16 dB (5 KB). It is 1.6–1.7 times VARA HF
    from 7 to 19 dB, and 2–3 times at 1–3 dB. Its top net speed is 5,479 bit/s at 28.5 dB. It delivered all 300 sweep messages,
    all byte-identical, down to the lowest setting tested (−3.9 dB, 234 bit/s); it was not searched
    below that. Its S:N axis is for its own data frames; at the same IONOS setting these read 3–4 dB
    above its older mode's. At −0.9 dB it was 69 % of Data2G's figure, and Data2G's curve is uneven
    below about −3 dB, so read the lowest rows loosely.
- **ARDOP 1.9.0.594 (development build, Burst mode)** was checked at three settings, not swept. All 60 messages (two runs each
    at IONOS 40, 35 and 30, 50 KB) were delivered byte-identical, at 5,875–6,510 bit/s per run and 20.3–23.5 dB measured. Its
    measured S:N flattens near 23.5 dB at the bench's receive-path floor at drive 80: 20.3 dB at setting 30, 22.4 at 35 and 23.4 at 40.
    The 587 sweeps reached 28.5 dB at setting 40, at drive 90. That 5 dB gap is larger than the nominal drive step and its
    cause was not tested, so the two builds' WGN points are **not like for like** and no speed comparison between them is drawn
    here. Nothing is measured for 594 on 5 KB, below 20 dB, in crest runs or in connect time beyond these six runs.
- **Data2G** was fastest of the first five modems at every S:N and worked lowest of all that were
    searched. It delivered every message in every sweep.
- **VARA HF** was third in good conditions (behind Data2G and ARDOP 1.0.3.587). At the same S:N above about 15 dB it was about
    25–35 % faster than Aether HF.
- **ULTRA 0.6.4.5** (development build) was fast in moderate conditions and weakest at the
    bottom. At about 16 dB measured it ran at 2,783 bit/s, level with VARA HF at 17.9 dB (2,803)
    and above Aether HF (2,090 at 16.3 dB). At about 12 dB it was ahead of VARA HF (2,147 bit/s at
    12.0 dB against 1,898 at 13.4 dB). Its speed then stays flat at about 2,750 bit/s up to the
    bench's 22 dB ceiling, where VARA HF keeps climbing to 3,341. It stopped working at about
    1–3 dB: it delivered at 3.4 dB, but only two of three runs completed, and nothing at 0.7 dB.
    That is the highest floor of the six: about 6 dB above ARDOP 1.0.2.9's and more than 12 dB above
    VARA HF's, Aether HF's and Mercury's. It was also the slowest to connect (16–21 s). Nothing
    it delivered was corrupted. This is at equal average power; at equal peak power (section 4)
    VARA HF is about 2–3 dB better than ULTRA.
- **Aether HF** was fourth in good conditions. From about 5 to 12 dB it was level with VARA, and
    it kept delivering about 2 dB lower than VARA. Like Data2G, it had no corruption and no
    failures. It was the slowest to connect.
- **Mercury** (development build 19947164) no longer freezes, and now works far lower than 1.9.23:
    it still delivered at −9.0 dB, slowly. Its speed levels off at about 1,330 bit/s from 12 dB up,
    so in good conditions it is well behind the first three. From about −3 to 5 dB it is level with
    VARA HF. 1.9.23 froze in 8 of 16 long sessions and stopped at about −3 dB.
- **ARDOP 1.0.2.9** was behind in speed and stopped working at about −3 dB. Its corruptions come
    from a weak frame check in 1.0.2.9 ([results log](results-log.md)).
- **PACTOR 4** (hardware, not tested here; N5TW's 2020 figures) plateaus at about
    5,370 bit/s from 20 to 30 dB. Data2G's best (5,233 bit/s at 29.4 dB, 97 %) and ARDOP 1.0.3.587's (5,479 bit/s at
    28.5 dB, 102 %) are level with that plateau; ARDOP 1.9.0.594's floor-check points (5,964–6,280 bit/s at 20.3–23.4 dB) are
    above it, on three points and a different drive (section 4). VARA HF reaches about 60 % of it, ULTRA and
    Aether HF about half, and Mercury's development build and ARDOP 1.0.2.9 about a quarter. Below about 10 dB the gap closes and several software modems pass the PACTOR 4
    curve (section 4). Treat this as placement, not a measured comparison.
- No corrupted message ever reached a user: every corruption was caught by Winlink. Every
    delivered attachment, over 2,000 in all, matched what was sent byte for byte.

## 2. Modems

| Modem | Version | Interface to Winlink Express | Bench level setting | Notes |
|---|---|---|---|---|
| ARDOP | 1.0.2.9 (bundled with Winlink) | Ardop P2P (Winlink starts the TNC) | `DriveLevel` 90 | busy detector off |
| ARDOP | 1.0.3.0.587, development build, Burst mode at 2400 Hz (sent by its developer on 3 Dec) | Ardop P2P with a patched Winlink Express 1.8.6.5 (Winlink starts the TNC); P2P channel bandwidth 2400 in both stations | Express `Drive Level` 90 (the TNC's own ini said 86, but Express writes its own value to the TNC; found on 7 Dec) | no relay; station 2 is VA3ZTF |
| ARDOP | 1.9.0.594, development build, Burst mode at 2400 Hz (sent by its developer on 10 Dec; not published, a public release is planned) | Ardop P2P ("Ardop HF P2P" in Winlink Express 1.8.6.6's menu; Winlink starts the TNC); P2P channel bandwidth 2400 in both stations | Express `Drive Level` 80 (set in `RMS Express.ini`; the 587 sweeps ran at 90) | no relay; station 2 is VA3ZTF; WGN floor check only (IONOS 40, 35, 30) |
| Mercury | development build `mercuryv2` 19947164 (29 Nov); first round 1.9.23 | Vara HF P2P (VARA-compatible TCP) | `tx_gain_db` −7.5 / −8.0 (1.9.23: +3.5 / +3.0) | own 5-minute-timer handling on (sending station; both stations from 1 Dec); 1.9.24 also tried in the first round (same freezes) |
| Data2G | 0.5.1 | Vara HF P2P | `output_volume` −1 | no switch for its busy detector |
| VARA HF | 4.9.1, registered at both ends | Vara HF P2P | ALC drive −3 | both ends VA3ZTF (one licence) |
| Aether HF | 0.2.0-beta.159 | Vara HF P2P (`aetherd`, headless) | `tx_level` 0.35 | busy reports and default project upload off |
| ULTRA | 0.6.4.5-pre-alpha (development build, ProjectUltra) | Vara HF P2P (VARA-compatible TCP, `ultra_tnc`) | `--tx-drive` 0.35 (peaks under 1,000 mV p-p on the IONOS) | station 2 is VE3XZQ, because it rejects a call from its own callsign; relay used; both ends must run the same build |

**Not in this report's results:**

**ARDOP 1.0.3.3**, an earlier development build (48f2ae5, not public), replaced by 1.0.3.587 above. Only its
50 KB sweep was run before testing stopped for a newer build, and in its legacy 2000 Hz mode. Results, 84 of 86
delivered, all identical:

| Measured S:N | Net (bit/s), 3 runs |
|---|---|
| 24.4 dB | 1,110 / 1,110 / 1,009 |
| 16.4 dB | 1,107 / 1,096 / 993 |
| 11.9 dB | 1,041 / 1,033 / 1,048 |

In the run at 1,009 and the run at 993, the session ended early. The sender's 60-second
inactivity timeout ran out while it was repeating a 26-second frame. Reported to its developer.

- **ULTRA 0.6.2-pre-alpha** (earlier version, replaced by 0.6.4.5 above): couldn't be tested. On
    this bench each station hears its own signal (section 3), and 0.6.2 answered its own
    transmissions in an endless loop. Its TNC could also stay stuck after a failed session.
    Reported to its developer ([secup/ProjectUltra#38](https://github.com/secup/ProjectUltra/issues/38)).
    0.6.4.5 needed no workaround for either.
- **Modem73 2.5.0**: skipped. As released it is a KISS packet modem, with one fixed mode chosen
    by the operator, no ARQ and no Winlink host interface. Winlink Express can't drive it like the
    others. The one Winlink-capable fork (modem73fm) is built for FM radios on Linux.
- **Quicksilver**: skipped. Its developer reported it wasn't ready for testing.

## 3. How the tests were done

### The bench

- **Two Winlink Express 1.8.6.0 instances** (1.8.6.5, patched by ARDOP's developer, for ARDOP 1.0.3.587; 1.8.6.6 for ARDOP 1.9.0.594) on one Windows 10 PC. Station 1 is `C:\RMS Express`,
    callsign VA3ZTF. Station 2 is a second install, callsign VE3XZQ (VA3ZTF for VARA HF, ARDOP 1.0.3.587 and ARDOP 1.9.0.594). Each
    station has its own USB sound card: station 1 a C-Media (Syba), station 2 a C-Media-based
    Sabrent.
- **One IONOS HF channel simulator** (Teensy, firmware 2.03 for every run in this report except ARDOP 1.0.3.587's and 1.9.0.594's, which ran on 2.06 with the same white-noise processing) between them, wired for half-duplex
    as in its manual. Each station's audio goes into one IONOS channel, and both outputs carry the
    mix. Each station therefore also hears itself. Most modems ignore their own signal; ULTRA 0.6.2 didn't (0.6.4.5 does).
- **White noise:** IONOS mode WGN, 3 kHz bandwidth, no offset, set over USB for every run.
- **One-way traffic:** station 2 sends and station 1 receives, so data flows in one direction
    and only control frames come back.
- **No radios.** PTT was by VOX (none), and no transmitter was involved.

### Levels

The IONOS adds noise at a fixed level, so the S:N a modem gets depends on how loud its signal is.

- **Calibration:** both stations were set with a 1,500 Hz test tone so that the tone's S:N
    matches the IONOS setting. At WGN 20 they read −0.2 and −0.3 dB, and the tone check was
    repeated before campaigns.
- **Equal average power:** each modem's own level control was then set so its data frames
    arrive at the tone's average power.
- **Exceptions:** VARA HF ran 5.4 dB under that level, because its peaks turned the IONOS level
    meter red. Mercury's development build also ran under it: from 1.9.25 its fast modes peak 4 dB
    higher and are clipped harder, and at the level that matched 1.9.23 they drove the IONOS input
    meter to over 1,400 mV p-p. At the setting used, its fast modes arrive about 5 dB and its robust
    low-S:N modes about 7.5–10 dB under the reference (the IONOS meter peaked under 700 and 500 mV p-p). ULTRA 0.6.4.5 ran about 4–5 dB under it at WGN 40, set by its drive control so that the IONOS meter stayed under 1,000 mV p-p. Aether HF ran 0.9 dB under it, because its peaks would otherwise clip; it peaked at
    about 950 mV p-p on the IONOS with no red. ARDOP 1.0.2.9's PSK frames arrive 2.7–6.2 dB under
    its 4FSK frames at the same drive. ARDOP 1.0.3.587 ran at Express `Drive Level` 90 (not 86, as first
    recorded), with digital peaks of −5.4 to −6.1 dBFS in every run; the operator read the IONOS meter
    at about 850 mV p-p, under its limit and never red. Its mean level falls from −14.2 to −10.9 dBFS as it
    moves to its lower-order frames, at almost constant peak. ARDOP 1.9.0.594 ran at Express `Drive Level` 80 (the
    587 sweeps ran at an effective 90; section 6). The IONOS input
    level was logged once a second during its runs: peaks 607–810 mV p-p, under the 1,200 limit. At the receiver its signal stayed near
    −30 dBFS while the noise fell from −50.5 dBFS (setting 30) to −52.6 (35) and −53.5 (40).
- **Why it doesn't matter for the comparison:** all results are plotted against the S:N measured
    at the receiver, not the IONOS setting. A modem that is quieter or louder at a given setting is
    placed where its signal really was.

### Measured S:N

- **What is measured:** a recorder on the bench captures both receiving sound cards during every
    campaign. For each run, the sender's data bursts are found and their power measured at the
    receiver in a 3 kHz bandwidth. Bursts are found from the sender's own log, or from a digital
    loopback of what it played.
- **Noise:** measured in the quiet gap after each run.
- **Data only:** short control frames are not counted.
- **Detail:** the method for each modem is in [data/README.md](../data/README.md).

### Workload and settings

- **Payload:** ten different text messages per run, sent peer-to-peer from station 2 to
    station 1.
    - 50 KB set: 51,200 bytes each.
    - 5 KB set: the first 5,120 bytes of each.
    - Every received attachment is compared byte for byte with what was sent.
- **Sweeps:** the same IONOS settings for every modem, three runs each, in a blocked random
    order (same seed for every modem). Each run is limited to 60 minutes.

  | Sweep | Payload | IONOS WGN settings |
  |---|---|---|
  | Good conditions | 50 KB | 40, 22, 17 |
  | Poor conditions | 5 KB | 17, 12, 7, 2, −2, −5 |

- **Cliff search,** for modems still delivering at WGN −5:
    - the IONOS stays at −5 and the modem's transmit level steps down;
    - each step is two runs of ten 5 KB messages;
    - the search stops at the first step that delivers nothing in two hours.
    - WGN −10, the IONOS's highest noise setting, overloads its own output with any signal on
    top, so it isn't used.
- **Crest runs:** three short messages at eight settings, to measure each modem's transmitted
    peak-to-average power ratio (PAPR) from a digital loopback of its sound-card output.
- **Unattended operation.** A runner on the bench:
    - sets the IONOS;
    - queues messages by import;
    - starts each session and watches it end;
    - recovers if anything hangs (clears both Outboxes, restarts both Winlinks and the modem).
    - All of it is logged.
- **The 5-minute timer.** In peer-to-peer sessions with a VARA-type modem, Winlink Express
    disconnects after 5 minutes without new data, even mid-message. A small relay between station
    2's Winlink and its modem held that disconnect so long, slow sessions could finish, as ARDOP's
    do. ULTRA ran with the relay too. Mercury's development build handles this itself (`absorb_idle_disconnect_s`), so for it the
    relay only logged.
- **Busy detection** was off wherever a modem allows it. Data2G has no switch, but its detector
    didn't block a sweep.

### What "net" and "per message" mean

- **Net:** delivered message bytes × 8 / total session time (connect to disconnect), over the
    ten messages.
- **Per message:** the median of each message's own transfer rate, from the receiving Winlink's
    log. It leaves out connect time and the gaps between messages.
- **Connect:** time from the call to the connection.

## 4. Results compared

### Net throughput

![Net throughput against measured S:N, log scale](charts/wgn/netlog-wgn.png)

Solid lines are 50 KB runs and dashed lines are 5 KB runs. Each point is the median of its runs.
The cliff steps are the points below about −4 dB. Mercury is the development build 19947164 only, and ULTRA is the development build 0.6.4.5, run through the relay. ARDOP 1.9.0.594 (brown) has three 50 KB points only, from the floor check (IONOS 40, 35, 30, two runs each; the 30 point's S:N is from one run, because the recorders stopped during the other); it ran at drive 80 against the 587 sweeps' 90 (section 6), so its points are shown beside the 587 curve, not as a comparison with it.

![Net throughput against measured S:N, linear scale](charts/wgn/net-wgn.png)

### Per-message rate

![Per-message rate against measured S:N](charts/wgn/rate-wgn.png)

### Time to connect

![Connect time against measured S:N](charts/wgn/connect-wgn.png)

### Side by side at similar S:N

Net bit/s, with the measured S:N in brackets. The modems' own points don't fall at exactly the
same S:N, so read across with care.

| Conditions | Data2G | ARDOP 1.0.3.587 Burst (dev) | ARDOP 1.9.0.594 Burst (dev)⁴ | VARA HF | ULTRA 0.6.4.5 (dev) | Aether HF | Mercury dev 19947164 | ARDOP 1.0.2.9 |
|---|---|---|---|---|---|---|---|---|
| Best on this bench (50 KB) | 5,233 (29.4) | 5,479 (28.5) | 6,280 (23.4), 6,148 (22.4) | 3,341 (25.8) | 2,744 (23.8) | 2,637 (28.8) | 1,156 (24.4)¹, 1,331 (11.8) | 1,259 (21.9) |
| About 20–21 dB (50 KB) | 4,973 (21.3) | 4,870 (19.2) | 5,964 (20.3) | | | 2,485 (20.8) | | |
| About 15–18 dB (50 KB) | 3,869 (17.5) | 3,796 (15.7), 2,505 (15.8, 5 KB) | | 2,803 (17.9) | 2,783 (15.9) | 2,090 (16.3) | 1,320 (16.4) | 999 (15.4) |
| About 11–14 dB (5 KB) | 1,916 (14.1) | 1,838 (12.0) | | 1,274 (13.4) | 866 (12.8), 2,147 (12.0, 50 KB) | 1,018 (11.4) | 885 (11.8) | 499 (10.8) |
| About 5–9 dB (5 KB) | 1,611 (9.2), 987 (5.3) | 1,256 (7.5) | | 961 (9.1), 582 (5.4) | 845 (8.0) | 875 (6.4) | 515 (4.8) | 206 (6.7) |
| About 1–3 dB (5 KB) | 675 (1.3) | 692 (2.8), 626 (1.0) | | 262 (1.8) | 302 (3.4)³, **nothing** (0.7) | 375 (1.5), 154 (1.1) | | 143 (3.1) |
| About −1 to −3.5 dB (5 KB) | 325 (−2.7) | 314 (−0.9), 234 (−3.9) | | 135 (−3.5) | **nothing** (−3.2) | 155 (−1.9) | 185 (−1.0), 137 (−2.5) | 69 (−2.9) |
| About −5 to −6.5 dB | 201 (−5.6) | | | 50 (−6.5) | **nothing** (−6.1) | 151 (−4.8) | 30 (−6.0)² | **nothing** (−6.0) |
| About −7.5 to −9.5 dB | 88 (−7.4) | | | 20 (−9.4) | | 60 (−8.0) | 30 (−9.0)² | |
| About −11.5 dB | 39 (−11.5) | | | **nothing** (−12.4) | | 20 (−11.3) | | |
| About −14 dB | 15 (−13.9) | | | | | **nothing** (−13.9) | | |

⁴ ARDOP 1.9.0.594 ran only the floor check (IONOS 40, 35, 30; 50 KB; two runs each), at drive 80 on Express 1.8.6.6, so only the top
rows have a value. Not measured: 5 KB, and any S:N below 20.3 dB. Not like for like with the 587 column (drive 90, Express 1.8.6.5).
At 22.4 dB it measured 6,148 bit/s (per run 5,990 and 6,315); the 587 points on either side are 4,870 at 19.2 dB and 5,479 at 28.5 dB.
No speed comparison between the two builds is drawn from this.

¹ Includes the one session lost to the receiving Winlink's timer (0 of 10); the two complete runs
gave 1,221 and 1,304. Mercury's speed doesn't rise above about 12 dB on this bench.
² Time-limited: 3 of 10 messages in each 60-minute run.
³ Two of three runs completed (10 of 10); the third delivered 4 of 10 and the session then failed. The point pools all three.

### Robustness: how low each modem works

- **Data2G** was still delivering at its last step, −13.9 dB, so its limit is lower than that.
- **Aether HF** delivered at −11.3 dB and nothing at −13.9 dB.
- **VARA HF** delivered at −9.4 dB and nothing at −12.4 dB.
- **ULTRA 0.6.4.5** delivered at 3.4 dB (two of three runs complete) and nothing at 0.7 dB, −3.2 dB or
    −6.1 dB. Its weakest mode is only reached below about 1 dB, and it didn't get a message through.
    This was not searched with the cliff method, so its limit lies between 0.7 and 3.4 dB.
- **ARDOP 1.0.3.587** (Burst) delivered every message at its lowest setting, −3.9 dB (10 of 10 in all three
    runs, 234 bit/s). The sweep went no lower and no cliff search was run, so its limit is below that and unknown.
- **ARDOP 1.9.0.594** (Burst) was run only at 20.3, 22.4 and 23.4 dB measured (floor check), and delivered everything there. Its
    robustness at low S:N was not measured.
- **ARDOP 1.0.2.9** delivered at about −3 dB and nothing at −6.0 dB.
- **Mercury** (development build) still delivered at −9.0 dB, its sweep's lowest point, at a
    steady 36–38 bit/s per message. It wasn't stepped down further, so its limit is lower than
    that. (1.9.23 delivered 4 of 10 at about −3 dB.)

At the bottom, every modem that was searched that far uses a slow, robust mode (FSK, or Aether's 16-FSK floor), and these
modes put more average power into the channel than the fast modes at the same peak level. That
is one reason the measured S:N, not the IONOS setting, is used throughout.

### Equal peak power

![Net throughput at equal peak power, log scale](charts/wgn/peak-netlog-wgn.png)

A real transmitter is limited by its peaks, not its average, so a modem whose signal peaks high
above its average must run at a lower average power on air. Here each point is moved left by
its PAPR above a sine's 3 dB. These are the PAPRs, at 0.01 %, measured digitally at each sender's
sound card:

| Modem | Fast modes | Slow modes |
|---|---|---|
| VARA HF | about 11.7 dB | FSK about 3 dB |
| Mercury dev 19947164 | 6.8 dB (6.3–7.2 in the middle modes) | 3.1 dB at the bottom (1.9.23: up to 11.2 dB) |
| ARDOP 1.0.3.587 Burst (dev) | 7.9 dB at the top (50 KB), 4.7–6.7 dB lower down | 4.7 dB at the lowest setting tested |
| ARDOP 1.9.0.594 Burst (dev) | not measured (no crest run) | not measured |
| ARDOP 1.0.2.9 | PSK/16QAM about 10.4 dB | 4FSK 4 dB |
| Aether HF | OFDM 10.2 dB (8.7 at mid S:N) | 16-FSK floor 3.3 dB |
| Data2G | 9.3 dB at the top, 5.5–7.7 dB lower down | FSK 3 dB |
| ULTRA 0.6.4.5 (dev) | 7.8 dB at the top (50 KB), 6.0–6.3 dB in the 5 KB runs | 3.1 dB in the sessions that failed |

- **ARDOP 1.9.0.594 is not in this view,** because no crest run was made on it, so its transmitted PAPR is unknown.
- **In this view Data2G and ARDOP 1.0.3.587 stay level,** both ahead of the rest, and their lead over
    VARA and Aether grows in good conditions (Data2G 4,973 bit/s at an equal-peak 15.0 dB, ARDOP
    1.0.3.587 4,870 at 14.3 dB). ARDOP 1.0.3.587's PAPR is lower than Data2G's at the top (7.9 dB
    against 9.3), so it moves left less.
- **VARA keeps its lead over Aether in good conditions,** at about a third faster at equal peak
    power (2,803 against 2,090 bit/s at about 9 dB).
- **At the bottom, VARA's and Aether's constant-envelope FSK modes gain** and overlap Data2G's
    lower modes.
- **Mercury's development build has a low PAPR** (6.8 dB in its fast modes; only ULTRA's 5 KB waveform and ARDOP 1.0.3.587's are lower), so it
    moves least in this view; it stays ahead of ARDOP and behind the first three in good conditions.
- **ULTRA loses its lead over VARA HF in this view.** VARA HF reaches 2,803 bit/s at an equal-peak
    9.2 dB where ULTRA needs 11.2 dB for 2,783, and 1,898 at 4.8 dB against ULTRA's 2,147 at 7.8 dB:
    VARA HF is about 2–3 dB better. ULTRA stays ahead of Aether HF (2,090 bit/s at 9.1 dB).
- **No modem here was asked to work peak-limited.** How each would choose its speed on a real,
    peak-limited transmitter wasn't tested.

### Against PACTOR 4 (N5TW's figures, not measured on this bench)

![Net throughput of the modems with PACTOR 4 from N5TW's data, log scale](charts/wgn/pactor4-wgn.png)

PACTOR 4 needs dedicated hardware, so it is not one of the bench's modems. The dotted line is **N5TW's**
white-noise result for the SCS DR-7800 TNC, from *A comparison of Winlink digital mode performance… Take Three*
(Nov 2020, the same IONOS simulator). The figures are from the workbook published with the IONOS firmware, which matches his chart (bytes per minute × 8/60):

| IONOS setting (dB) | 30 | 25 | 20 | 15 | 10 | 5 | 0 |
|---|---|---|---|---|---|---|---|
| PACTOR 4 (bit/s) | 5,378 | 5,371 | 5,367 | 3,235 | 2,116 | 533 | 218 |

His chart stops at 0 dB (the workbook goes to −5 dB; not used here). Net bit/s of each modem at the same S:N, with its share of PACTOR 4's figure in
brackets (modem values interpolated on the measured axis; 50 KB runs at 15 dB and above, 5 KB runs below; n/a =
no measured points around that S:N):

| S:N (dB) | PACTOR 4 | ARDOP 1.0.2.9 | ARDOP 1.0.3.587 (dev) | VARA HF | Data2G | Mercury dev | Aether HF | ULTRA (dev) |
|---|---|---|---|---|---|---|---|---|
| 20 | 5,367 | 1,175 (22 %) | 4,920 (92 %) | 2,938 (55 %) | 4,574 (85 %) | 1,244 (23 %) | 2,407 (45 %) | 2,763 (51 %) |
| 15 | 3,235 | 947 (29 %) | n/a | 2,177 (67 %) | n/a | 1,324 (41 %) | n/a | 2,620 (81 %) |
| 10 | 2,116 | 417 (20 %) | 1,550 (73 %) | 1,019 (48 %) | 1,657 (78 %) | 768 (36 %) | 976 (46 %) | 854 (40 %) |
| 5 | 533 | 173 (33 %) | 913 (171 %) | 534 (100 %) | 956 (179 %) | 521 (98 %) | 685 (129 %) | 431 (81 %) |
| 0 | 218 | 89 (41 %) | 434 (199 %) | 161 (74 %) | 529 (243 %) | 221 (101 %) | 155 (71 %) | n/a |

- **At the top** PACTOR 4 sits at 5,370 bit/s, Data2G reaches 5,233 (97 %) and ARDOP 1.0.3.587 5,479 (102 %);
    the other modems top out between 1,260 (ARDOP 1.0.2.9) and 3,340 (VARA HF). ARDOP 1.9.0.594's three floor-check
    points (5,964 at 20.3 dB, 6,148 at 22.4, 6,280 at 23.4) are 111–117 % of that plateau; they are on the chart, but not in the table
    below, because the table interpolates between neighbouring points and 594 has none around its rows (20 dB falls just below its
    lowest, 20.3). They carry the drive and Express caveats of section 6, and the same S:N-axis caveat as every modem here.
- **In the middle** (10–15 dB) PACTOR 4 is ahead of the software modems on the table's rows, ULTRA coming
    closest at 15 dB. The exception is ARDOP 1.0.3.587 on 50 KB at 15.7 dB: 3,796 bit/s against about 3,480
    for PACTOR 4 there (about 110 %, interpolated), on a payload less than half the size of his.
- **At 5 dB and below** the software modems catch up with it, and several pass it (at 0 dB ARDOP 1.0.3.587 and
    Data2G are about two to two and a half times its figure, Mercury's development build level with it, the others
    behind it). His transfers were about 120 KB
    against our 5 KB there (below), so this end is the least comparable.

What limits this comparison:
- **Different S:N axes.** His S:N is the IONOS setting. Ours is measured at the receiver, and each modem's
    measured value differs from its setting by a different amount (section 3). The table puts the same S:N number on
    both axes. Reading the modems by their IONOS setting instead would move them by those differences, in
    either direction depending on the modem, so the ratios above carry that uncertainty.
- **Different workload.** He used about 120 KB transfers for the fast modes. Fast modes run faster on larger
    transfers, so our 50 KB and 5 KB runs sit below what they would do at 120 KB.
- **Different hardware and a different bench:** two SCS TNCs, sound cards with isolation transformers, an earlier
    IONOS firmware.
- **One run per point, as far as the paper says,** with no spread on his chart or in the workbook.
- **Take Two (July 2020) of the same paper has different PACTOR 4 numbers** because the simulator was revised.
    Take Three is used here.
- **Not a ranking.** It places the software modems against a hardware reference. It says nothing about fading, where
    N5TW found PACTOR 4 leading (see the fading report).

The chart and table come from `scripts/wgn_pactor_chart.py`.

## 5. Results by modem

Each table lists every point on the charts: the median of its runs, with the measured S:N for the
sender's data frames. "Delivered" counts messages across the runs. A time-limited run counts only
the messages it delivered. Cliff steps hold the IONOS at WGN −5 and lower the modem's own level
setting.

### Data2G 0.5.1

| Payload | IONOS WGN | Step | Measured S:N (dB) | Runs | Delivered | Net (bit/s) | Per message, median (bit/s) | Connect (s) | PAPR (dB) | Equal-peak S:N (dB) |
|---|---|---|---|---|---|---|---|---|---|---|
| 50KB | 40 | sweep | 29.4 | 3 | 30 of 30 | 5,233 | 6,023 | 5 | 9.3 | 23.1 |
| 50KB | 22 | sweep | 21.3 | 3 | 30 of 30 | 4,973 | 6,024 | 4 | 9.3 | 15.0 |
| 50KB | 17 | sweep | 17.5 | 3 | 30 of 30 | 3,869 | 4,221 | 4 | 7.7 | 12.7 |
| 5KB | 17 | sweep | 17.5 | 3 | 30 of 30 | 2,455 | 3,437 | 4 | 7.7 | 12.8 |
| 5KB | 12 | sweep | 14.1 | 3 | 30 of 30 | 1,916 | 2,774 | 4 | 7.1 | 10.1 |
| 5KB | 7 | sweep | 9.2 | 3 | 30 of 30 | 1,611 | 2,062 | 5 | 6.9 | 5.3 |
| 5KB | 2 | sweep | 5.3 | 3 | 30 of 30 | 987 | 1,127 | 4 | 5.5 | 2.8 |
| 5KB | −2 | sweep | 1.3 | 3 | 30 of 30 | 675 | 760 | 4 | 5.6 | −1.2 |
| 5KB | −5 | sweep | −2.7 | 3 | 30 of 30 | 325 | 348 | 5 | 5.7 | −5.3 |
| 5KB | −5 | cliff: output_volume −4 | −5.6 | 2 | 20 of 20 | 201 | 212 | 4 | 5.6 | −8.2 |
| 5KB | −5 | cliff: output_volume −7 | −4.5 | 2 | 20 of 20 | 110 | 115 | 5 | 3.1 | −4.6 |
| 5KB | −5 | cliff: output_volume −10 | −7.4 | 2 | 18 of 18 | 88 | 100 | 21 | 3.1 | −7.5 |
| 5KB | −5 | cliff: output_volume −13 | −11.5 | 2 | 8 of 8 | 39 | 49 | 20 | 3.1 | −11.6 |
| 5KB | −5 | cliff: output_volume −16 | −13.9 | 2 | 3 of 3 | 15 | 22 | 28 | 3.1 | −14.0 |

Delivered every message in both sweeps, with no failed session, no corruption and no hang.
Received about 1 dB above the reference. Its data acknowledgements run about 2 dB hotter again.
At output_volume −7 and below it switches to FSK modes that arrive louder than its −4 step's
modes, which is why that step's measured S:N is higher. Fastest connect, level with ARDOP 1.0.3.587. Its cliff
search stopped at its last step (−13.9 dB) while still delivering.

### VARA HF 4.9.1

| Payload | IONOS WGN | Step | Measured S:N (dB) | Runs | Delivered | Net (bit/s) | Per message, median (bit/s) | Connect (s) | PAPR (dB) | Equal-peak S:N (dB) |
|---|---|---|---|---|---|---|---|---|---|---|
| 50KB | 40 | sweep | 25.8 | 3 | 30 of 30 | 3,341 | 3,831 | 9 | 11.7 | 17.1 |
| 50KB | 22 | sweep | 17.9 | 3 | 30 of 30 | 2,803 | 3,225 | 8 | 11.7 | 9.2 |
| 50KB | 17 | sweep | 13.4 | 3 | 30 of 30 | 1,898 | 2,032 | 8 | 11.6 | 4.8 |
| 5KB | 17 | sweep | 13.4 | 3 | 30 of 30 | 1,274 | 1,603 | 8 | 11.6 | 4.8 |
| 5KB | 12 | sweep | 9.1 | 3 | 30 of 30 | 961 | 1,218 | 8 | 11.3 | 0.8 |
| 5KB | 7 | sweep | 5.4 | 3 | 30 of 30 | 582 | 661 | 8 | 10.8 | −2.4 |
| 5KB | 2 | sweep | 1.8 | 3 | 30 of 30 | 262 | 280 | 8 | 7.4 | −2.6 |
| 5KB | −2 | sweep | −0.5 | 3 | 30 of 30 | 139 | 144 | 9 | 3.0 | −0.6 |
| 5KB | −5 | sweep | −3.5 | 3 | 30 of 30 | 135 | 141 | 9 | 3.0 | −3.6 |
| 5KB | −5 | cliff: drive −6 | −6.5 | 2 | 10 of 10 | 50 | 61 | 10 | 3.0 | −6.5 |
| 5KB | −5 | cliff: drive −9 | −9.4 | 2 | 4 of 4 | 20 | 24 | 10 | 3.0 | −9.5 |
| 5KB | −5 | cliff: drive −12 | −12.4 | 2 | 0 of 0 | 0 | – | 10 | 3.0 | −12.4 |

Registered at both ends, so it ran at full speed. Both stations ran as VA3ZTF, the licensed
callsign. Run at ALC drive −3: at the reference level its peaks reddened the IONOS meter.
Sweeps 270 of 270 delivered and identical. One corrupted message, in the smoke test before the
sweeps: one byte was lost inside VARA's link, and Winlink rejected the message. It didn't happen
again in the 311 messages after it. Its fast modes have the highest PAPR here.

### Aether HF 0.2.0-beta.159

| Payload | IONOS WGN | Step | Measured S:N (dB) | Runs | Delivered | Net (bit/s) | Per message, median (bit/s) | Connect (s) | PAPR (dB) | Equal-peak S:N (dB) |
|---|---|---|---|---|---|---|---|---|---|---|
| 50KB | 40 | sweep | 28.8 | 3 | 30 of 30 | 2,637 | 3,309 | 12 | 10.3 | 21.6 |
| 50KB | 22 | sweep | 20.8 | 3 | 30 of 30 | 2,485 | 3,042 | 12 | 10.2 | 13.6 |
| 50KB | 17 | sweep | 16.3 | 3 | 30 of 30 | 2,090 | 2,645 | 12 | 10.2 | 9.1 |
| 5KB | 17 | sweep | 16.2 | 3 | 30 of 30 | 1,292 | 1,947 | 12 | 10.2 | 9.0 |
| 5KB | 12 | sweep | 11.4 | 3 | 30 of 30 | 1,018 | 1,338 | 12 | 10.3 | 4.2 |
| 5KB | 7 | sweep | 6.4 | 3 | 30 of 30 | 875 | 1,048 | 12 | 8.7 | 0.8 |
| 5KB | 2 | sweep | 1.5 | 3 | 30 of 30 | 375 | 414 | 12 | 8.7 | −4.2 |
| 5KB | −2 | sweep | 1.1 | 3 | 30 of 30 | 154 | 170 | 12 | 3.3 | 0.8 |
| 5KB | −5 | sweep | −1.9 | 3 | 30 of 30 | 155 | 170 | 12 | 3.3 | −2.1 |
| 5KB | −5 | cliff: tx_level −3 dB | −4.8 | 2 | 20 of 20 | 151 | 169 | 12 | 3.3 | −5.1 |
| 5KB | −5 | cliff: tx_level −6 dB | −8.0 | 2 | 12 of 12 | 60 | 69 | 12 | 3.0 | −8.0 |
| 5KB | −5 | cliff: tx_level −9 dB | −11.3 | 2 | 4 of 4 | 20 | 32 | 12 | 3.0 | −11.3 |
| 5KB | −5 | cliff: tx_level −12 dB | −13.9 | 2 | 0 of 2 | 0 | – | 74 | 3.1 | −14.0 |

All 339 delivered attachments were identical, with no failed sweep run and no hang. Settings
changed from its defaults:

- Busy reports off. With only `wait_for_clear` off, its detector still told Winlink "busy" after
    the IONOS setting changed, and Winlink held its call.
- Its default upload of session recordings and logs to the Aether project off.
- A regulatory profile set, since Aether transmits nothing without one.

Aether holds each burst's peak level, so its OFDM modes run below its 16-FSK floor mode in
average power. That is why the WGN 2 and WGN −2 points sit at nearly the same measured S:N.
Connect took 12 s every time.

### ULTRA 0.6.4.5-pre-alpha (development build, 5–6 Dec 2026)

| Payload | IONOS WGN | Step | Measured S:N (dB) | Runs | Delivered | Net (bit/s) | Per message, median (bit/s) | Connect (s) | PAPR (dB) | Equal-peak S:N (dB) |
|---|---|---|---|---|---|---|---|---|---|---|
| 50KB | 40 | sweep | 23.8 | 3 | 30 of 30 | 2,744 | 3,408 | 16 | 7.8 | 19.1 |
| 50KB | 22 | sweep | 15.9 | 3 | 30 of 30 | 2,783 | 3,478 | 16 | 7.8 | 11.2 |
| 50KB | 17 | sweep | 12.0 | 3 | 30 of 30 | 2,147 | 2,537 | 19 | 7.2 | 7.8 |
| 5KB | 17 | sweep | 12.8 | 3 | 30 of 30 | 866 | 1,186 | 17 | 6.2 | 9.6 |
| 5KB | 12 | sweep | 8.0 | 3 | 30 of 30 | 845 | 1,203 | 19 | 6.1 | 4.9 |
| 5KB | 7 | sweep | 3.4 | 3 | 24 of 26 | 302 | 431 | 19 | 6.0 | 0.4 |
| 5KB | 2 | sweep | 0.7 | 3 | 0 of 6 | 0 | – | 21 | 3.1 | 0.6 |
| 5KB | −2 | sweep | −3.2 | 3 | 0 of 6 | 0 | – | 40 | 3.1 | −3.3 |
| 5KB | −5 | sweep | −6.1 | 3 | 0 of 6 | 0 | – | 40 | 3.1 | −6.1 |

Run through the bench relay, at `--tx-drive` 0.35, with the IONOS meter peaking under 1,000 mV p-p.
Every delivered message (174 in the sweeps) was byte-identical to what was sent, and no run was lost to a
bench fault. For the failed runs, "of" counts only the messages the sender tried: the
sessions below 3.4 dB ended without a message arriving, after a handshake that took 21–40 s, and
the runner cleared both Outboxes and restarted both TNCs before the next run.

- **Speed.** At WGN 22 and 40 the net speed is the same, 2,783 and 2,744 bit/s, although they are
    7.9 dB apart in measured S:N: its top mode is reached by about 16 dB. The per-message rate
    varies most at WGN 40 (2,809 to 3,748 bit/s), as the mode choice at the top of its ladder
    moves with small changes.
- **The 5 KB points sit about 1.5 dB higher in measured S:N than the 50 KB points at the same
    setting.** ULTRA sends the short payload with a lower-peak waveform (6.3 dB PAPR at −15.4
    dBFS) than the 50 KB one (7.8 dB at −17.0). Both used the same drive.
- **The floor is marginal at 3.4 dB.** Two of three runs delivered all ten messages in 17 minutes;
    the third delivered four and the session then failed after 14 minutes. The point pools all
    three runs, which is why its net speed (302 bit/s) is below the two complete runs' (about 360).
    Between 3.4 and 8.0 dB the per-message rate falls by a factor of 2.8.
- **Below its floor** (0.7, −3.2 and −6.1 dB) ULTRA connected, sent its most robust waveform
    (3.1 dB PAPR) for 3.5 to 4.5 minutes and delivered nothing, in all nine runs.
- **No cliff search** was run, so its limit is only bracketed: between 0.7 and 3.4 dB.

### Mercury: development build 19947164 (re-test, 30 Nov – 1 Dec 2026)

| Payload | IONOS WGN | Step | Measured S:N (dB) | Runs | Delivered | Net (bit/s) | Per message, median (bit/s) | Connect (s) | PAPR (dB) | Equal-peak S:N (dB) |
|---|---|---|---|---|---|---|---|---|---|---|
| 50KB | 40 | sweep | 24.4 | 3 | 20 of 21 | 1,156 | 1,469 | 8 | 6.8 | 20.6 |
| 50KB | 22 | sweep | 16.4 | 3 | 30 of 30 | 1,320 | 1,474 | 8 | 6.8 | 12.5 |
| 50KB | 17 | sweep | 11.8 | 3 | 30 of 30 | 1,331 | 1,474 | 8 | 6.8 | 8.0 |
| 5KB | 17 | sweep | 11.8 | 3 | 30 of 30 | 885 | 1,204 | 8 | 6.8 | 8.0 |
| 5KB | 12 | sweep | 4.8 | 3 | 30 of 30 | 515 | 633 | 8 | 7.2 | 0.6 |
| 5KB | 7 | sweep | −1.0 | 3 | 30 of 30 | 185 | 205 | 8 | 6.4 | −4.4 |
| 5KB | 2 | sweep | −2.5 | 3 | 30 of 30 | 137 | 149 | 8 | 6.3 | −5.8 |
| 5KB | −2 | sweep | −6.0 | 3 | 9 of 9 | 30 | 36 | 8 | 3.1 | −6.2 |
| 5KB | −5 | sweep | −9.0 | 3 | 9 of 9 | 30 | 38 | 69 | 3.1 | −9.1 |

**What changed.** After the first round (below), Mercury's developers found the cause of the
receiver freeze: a deadlock between two of its threads when a large batch of received data met a
once-a-second status report. They fixed it in 1.9.25 (Rhizomatica/mercury #590). They also added a
setting, `absorb_idle_disconnect_s`, that lets Mercury itself ride out Winlink Express's 5-minute
peer-to-peer timer (#581), so the bench relay isn't needed. They asked for a re-test of their
development branch, so this is `mercuryv2` at 19947164 (29 November), 57 commits past the 1.9.26
release. Its Windows engine was built from source (MinGW), because the project publishes no Windows
build of the branch. Builds after 1.9.26 don't connect to 1.9.26
or older, so both stations ran it.

**Results.**

- **No freeze.** 31 long sessions in all: 6 in a freeze re-test at the settings where 1.9.23 froze
    most (60 of 60 delivered), then 25 in the sweep (218 of 219). Every one of the 278 delivered
    attachments was identical, and there was no corruption.
- **Speed:** about 1,470 bit/s per 50 KB message and 1,330 bit/s net from 11.8 dB up. It doesn't
    rise further; at 24.4 dB it is slightly slower than 1.9.23 was at 25.5 dB (1,621). In the
    middle it is much faster than 1.9.23: 1,320 against 834–949 bit/s at 16–18 dB.
- **Robustness:** it delivered every message down to −2.5 dB, and at −6.0 and −9.0 dB it connected
    every time and moved data at a steady 36–38 bit/s (3 of 10 messages per hour). 1.9.23 managed
    4 of 10 at −2.9 dB. Connecting took 8 s, or about 70 s at −9 dB.
- **The one lost session** (WGN 40) wasn't a Mercury fault. The first message was slow, and after
    5 minutes the receiving station's Winlink sent its timer disconnect too. The developers had
    advised the setting for the sending station only; with it unset at the receiver, Mercury ended
    the session after 149 s. The setting is now on at both stations.
- **Level:** run at `tx_gain_db` −7.5 / −8.0, under the reference level (section 3). Its PAPR is
    the lowest here (6.8 dB, 3.1 dB in its slowest mode), so on a peak-limited transmitter it would
    lose the least.

### Mercury 1.9.23 (first round, 13–17 Nov 2026)

| Payload | IONOS WGN | Step | Measured S:N (dB) | Runs | Delivered | Net (bit/s) | Per message, median (bit/s) | Connect (s) | PAPR (dB) | Equal-peak S:N (dB) |
|---|---|---|---|---|---|---|---|---|---|---|
| 50KB | 40 | sweep | 25.5 | 3 | 20 of 22 | 1,621 | 1,955 | 8 | 11.2 | 17.4 |
| 50KB | 22 | sweep | 17.5 | 3 | 17 of 19 | 949 | 1,073 | 8 | 7.7 | 12.8 |
| 50KB | 17 | sweep | 17.8 | 3 | 27 of 27 | 834 | 937 | 8 | 7.1 | 13.7 |
| 5KB | 17 | sweep | 17.4 | 1 | 10 of 10 | 557 | 674 | 8 | 7.1 | 13.4 |
| 5KB | 12 | sweep | 12.6 | 1 | 10 of 10 | 611 | 829 | 8 | 7.1 | 8.4 |
| 5KB | 7 | sweep | 7.7 | 1 | 10 of 10 | 606 | 830 | 8 | 7.1 | 3.6 |
| 5KB | 2 | sweep | 1.0 | 1 | 10 of 10 | 186 | 205 | 8 | 6.4 | −2.5 |
| 5KB | −2 | sweep | −2.9 | 1 | 4 of 4 | 40 | 49 | 8 | 6.4 | −6.3 |
| 5KB | −5 | sweep | −2.3 | 1 | 3 of 3 | 30 | 40 | 8 | 3.1 | −2.4 |

The receiving station's Mercury froze in 8 of 16 long sessions (ten 50 KB messages); a frozen
session delivered 3.4 of its 10 messages on average. It never froze in short-message sessions.
Because of this its 5 KB sweep was one run per setting, against three for the others. 1.9.24
froze the same way. One corrupted message, caught by Winlink, at the bench's best S:N. The −5
and −2 points are partial deliveries. These results are no longer in the charts; the development
build above replaces them.

### ARDOP 1.0.3.587 Burst (development build, 6–7 Dec 2026)

| Payload | IONOS WGN | Step | Measured S:N (dB) | Runs | Delivered | Net (bit/s) | Per message, median (bit/s) | Connect (s) | PAPR (dB) | Equal-peak S:N (dB) |
|---|---|---|---|---|---|---|---|---|---|---|
| 50KB | 40 | sweep | 28.5 | 3 | 30 of 30 | 5,479 | 6,481 | 8 | 7.9 | 23.5 |
| 50KB | 22 | sweep | 19.2 | 3 | 30 of 30 | 4,870 | 5,530 | 4 | 7.9 | 14.2 |
| 50KB | 17 | sweep | 15.7 | 3 | 30 of 30 | 3,796 | 4,161 | 4 | 6.8 | 11.9 |
| 5KB | 17 | sweep | 15.8 | 3 | 30 of 30 | 2,505 | 3,440 | 4 | 6.7 | 12.1 |
| 5KB | 12 | sweep | 12.0 | 3 | 30 of 30 | 1,838 | 2,483 | 4 | 5.6 | 9.3 |
| 5KB | 7 | sweep | 7.5 | 3 | 30 of 30 | 1,256 | 1,716 | 4 | 5.2 | 5.4 |
| 5KB | 2 | sweep | 2.8 | 3 | 30 of 30 | 692 | 937 | 5 | 5.0 | 0.8 |
| 5KB | 0 | sweep | 1.0 | 3 | 30 of 30 | 626 | 729 | 5 | 4.8 | −0.8 |
| 5KB | −2 | sweep | −0.9 | 3 | 30 of 30 | 314 | 386 | 4 | 4.8 | −2.6 |
| 5KB | −5 | sweep | −3.9 | 3 | 30 of 30 | 234 | 286 | 5 | 4.7 | −5.6 |

All 300 sweep messages were delivered and every attachment was byte-identical; none of the 38 runs
(including eight short crest runs) hit the 60-minute limit, stalled or needed a recovery. Burst was
confirmed in the TNC debug logs of both stations for every session (`BURST-SELECTION Armed` / `Probing`,
then `Burst <id>`, no `Legacy`).

- **What it is.** A development build of ARDOP (ARDOP_Win 1.0.3.0.587, sent by its developer, no commit hash)
    with a new Burst mode at 2400 Hz; ARDOP 1.0.2.9 is the 2000 Hz release. It needs Winlink Express 1.8.6.5
    (a patch from the developer) with the P2P channel bandwidth set to 2400 at both stations; with Express's stock
    setting the sessions fall back to the 2000 Hz mode. Winlink Express's connect line still reads
    `SESSION BW = 2000 HZ` in Burst sessions, so the mode must be checked in the TNC log.
- **Speed** is about 4 to 5 times ARDOP 1.0.2.9's at the same settings (50 KB at WGN 40: 5,479 bit/s at
    28.5 dB against 1,259 at 21.9 dB), and level with Data2G at the same measured S:N (section 4). The
    first message of each good-condition session is the slowest (5,300–5,500 bit/s against about 6,900 for the
    rest), and about 14 % of a session is connect and handover.
- **Level.** Run at Express `Drive Level` 90; the TNC's own ini said 86, but Winlink Express writes its own
    value to the TNC at each connect, which was only found on 7 Dec. Digital peaks were −5.4 to −6.1 dBFS in every
    run, and the operator read the IONOS meter at about 850 mV p-p, under its 1,200 limit. At the same IONOS
    setting its data frames measured 3–4 dB higher than its earlier legacy-mode run (28.5 against 24.3 dB at
    WGN 40), as measured S:N depends on the waveform; that is why results are compared at equal measured S:N.
- **Weak signals.** All three runs delivered 10 of 10 at −3.9 dB (234 bit/s), where ARDOP 1.0.2.9 delivered
    nothing below about −3 dB. The sweep did not go lower, so the floor is not found.
- **No relay** was used (ARDOP doesn't need one). Fading on this build is reported separately.
- **Net speeds here are the pooled figure** (all messages of the three runs over their total session time),
    as for every other modem. The median of the three runs, which the report sent to its developer quotes, differs
    from it by up to about 5 %.
- **Later check.** ARDOP 1.9.0.594, the next development build, was run at three of these settings on 11–12 Dec; see the next
    section. It was run at drive 80, not 587's 90, so the two are not like for like.

### ARDOP 1.9.0.594 Burst (development build, WGN floor check, 11–12 Dec 2026)

| Payload | IONOS WGN | Step | Measured S:N (dB) | Runs | Delivered | Net (bit/s) | Per message, median (bit/s) | Connect (s) | PAPR (dB) | Equal-peak S:N (dB) |
|---|---|---|---|---|---|---|---|---|---|---|
| 50KB | 40 | floor check | 23.4 | 2 | 20 of 20 | 6,280 | 6,607 | 4.5 | – | – |
| 50KB | 35 | floor check | 22.4 | 2 | 20 of 20 | 6,148 | 6,485 | 6.0 | – | – |
| 50KB | 30 | floor check | 20.3 (1 run) | 2 | 20 of 20 | 5,964 | 6,482 | 6.5 | – | – |

Per run (net bit/s, with the per-run median of the receiver's per-message transfer rate in brackets; measured S:N from the sender's
transmit log, digital):

| IONOS WGN | Run | Measured S:N (dB) | Net (bit/s) | Per message, median (bit/s) |
|---|---|---|---|---|
| 40 | 1 | 23.49 | 6,066 | 6,339 |
| 40 | 2 | 23.41 | 6,510 | 6,836 |
| 35 | 1 | 22.44 | 5,990 | 6,247 |
| 35 | 2 | 22.44 | 6,315 | 6,666 |
| 30 | 1 | 20.26 | 5,875 | 6,159 |
| 30 | 2 | no measurement | 6,055 | 6,351 |

The "Per message, median" column of the first table is the median over both runs' messages of the same per-message measure the other
tables in this section use (`goodput_median` in `points.csv`); the per-run column above is each run's own median of the
receiver's per-message transfer rate (`rate_median`), a differently windowed measure, so the two differ (for example 6,607 against 6,339 and
6,836 for the two runs at setting 40). PAPR and equal-peak S:N are not measured: no crest run was made on this build.

All 60 messages (six runs, 10 x 50 KB each) were delivered and every attachment was byte-identical; all six runs completed, none
reached its time box, stalled or needed a recovery (net 6,128 bit/s over the 55 minutes of sessions, longest run 574 s).

- **What it is.** ARDOP_Win 1.9.0.594, a development build sent by its developer on 10 Dec, not published (a public release is
    planned, and this label will change then). Burst mode at 2400 Hz, Winlink Express 1.8.6.6 (its P2P menu entry reads
    "Ardop HF P2P"), no relay, one-way station 2 to station 1, IONOS firmware 2.06 with the channel set over USB, 3 kHz WGN.
    The question it answered was whether measured S:N keeps rising at the top settings or stays near 23–24 dB.
- **Level.** Express `Drive Level` 80 (set in `RMS Express.ini`, as for every ARDOP run); the IONOS input level was logged
    once a second and peaked at 607–810 mV p-p, under the 1,200 limit.
- **Measured S:N flattens near 23.5 dB.** From setting 30 to 35 it rises 2.2 dB and from 35 to 40 only 1.0 dB. At the receiver the
    noise was −50.5 dBFS at setting 30, −52.6 at 35 and −53.5 at 40, while the signal stayed near −30 dBFS, so each 5-point step in
    the setting buys less than 5 dB at the receiver. This is a bench receive-path floor of about 23.5 dB at drive 80.
- **The one run without a measured S:N** (setting 30, run 2) cannot be placed on the S:N axis: the recorders stopped at 00:51 UTC,
    mid-run. It counts in delivery, net speed and connect time, and is left off the S:N axis, so the setting-30 S:N rests on one run.
- **Run sheet and payload.** The run sheet called for 5 KB x 3 messages per run, but the message templates carried the 50 KB set,
    so every run sent 10 x Text_50KB; the campaign file was corrected to match what ran. The archived run sheet was corrected the same way.
- **Against 587 Burst (not like for like).** The 587 sweeps (6 Dec) reached 28.5 dB at setting 40, at an effective drive of 90 on
    Express 1.8.6.5; this check reached 23.4 dB at the same setting at drive 80 on Express 1.8.6.6. The 5 dB difference is more
    than the nominal drive step. The cause was **not tested**; the inference is that the signal level at the receiver sets where
    the floor sits, which is an inference, not a measurement. Beside the 587 curve: at 22.4 dB 594 measured 5,990–6,315 bit/s per
    run, and the 587 curve has 4,870 bit/s at 19.2 dB and 5,479 at 28.5 dB (50 KB). Because the drive, the Express version and
    the S:N coverage all differ, **no conclusion about which build is faster on white noise is drawn.**
- **Not measured:** 5 KB payloads, any S:N below 20.3 dB (so no floor or cliff), PAPR, and connect time beyond these six runs
    (4–8 s). Fading results for this build are in the fading report.

### ARDOP 1.0.2.9

| Payload | IONOS WGN | Step | Measured S:N (dB) | Runs | Delivered | Net (bit/s) | Per message, median (bit/s) | Connect (s) | PAPR (dB) | Equal-peak S:N (dB) |
|---|---|---|---|---|---|---|---|---|---|---|
| 50KB | 40 | sweep | 21.9 | 3 | 30 of 30 | 1,259 | 1,388 | 7 | 10.4 | 14.5 |
| 50KB | 22 | sweep | 15.4 | 3 | 20 of 22 | 999 | 1,177 | 7 | 10.0 | 8.4 |
| 50KB | 17 | sweep | 10.8 | 3 | 18 of 18 | 552 | 660 | 7 | 10.3 | 3.6 |
| 5KB | 17 | sweep | 10.8 | 3 | 30 of 30 | 499 | 633 | 7 | 10.3 | 3.6 |
| 5KB | 12 | sweep | 6.7 | 3 | 30 of 30 | 206 | 226 | 6 | 8.6 | 1.1 |
| 5KB | 7 | sweep | 3.1 | 3 | 30 of 30 | 143 | 154 | 6 | 6.8 | −0.7 |
| 5KB | 2 | sweep | −1.8 | 3 | 21 of 21 | 69 | 79 | 6 | 6.8 | −5.6 |
| 5KB | 0 | sweep | −0.8 | 3 | 24 of 24 | 79 | 92 | 7 | 4.2 | −2.0 |
| 5KB | −2 | sweep | −2.9 | 3 | 21 of 21 | 69 | 80 | 7 | 4.2 | −4.1 |
| 5KB | −5 | sweep | −6.0 | 3 | 0 of 6 | 0 | – | 9 | 4.3 | −7.3 |

The WGN 0 point is from an extra run to locate its knee. Six corrupted messages in 328, all in
its 16QAM mode at 15–18 dB (about 9 % of messages there), all caught by Winlink. The cause is
ARDOP 1.0.2.9's frame check: a weak CRC, and Reed-Solomon parity that isn't checked when the
CRC passes. Its 50 KB runs at WGN 17 hit the 60-minute limit at 6 of 10 messages. Nothing was
delivered at −6.0 dB. Its busy detector had to be turned off: it blocked every call at WGN 40.

## 6. Fairness and limitations

- **White noise only.** No fading, no multipath, no interference. Fading (CCIR) tests are next,
    and the ranking may change there.
- **PACTOR 4 is not a bench result.** It is N5TW's 2020 figures (from his published workbook), on his bench,
    with 120 KB transfers and the IONOS setting as the S:N axis. Section 4 lists the differences.
- **One bench, one direction.** Two Winlinks on one PC, peer-to-peer, station 2 to station 1.
    There was no transmitter, so no ALC, no transmit/receive switching time and no real-radio
    filters.
- **Each station hears itself** on a single half-duplex IONOS. All the modems here cope with
    that; ULTRA's earlier 0.6.2 didn't.
- **Run counts.** Three runs per setting, except Mercury 1.9.23's 5 KB sweep (one run) and ARDOP 1.9.0.594's floor check
    (two runs per setting). Cliff steps are two runs each. Small differences between neighbouring points are within run-to-run spread.
- **Different S:N points per modem.** Each modem's signal level differs, so its points fall at
    its own measured S:N. Comparisons between modems are made along the measured-S:N axis, not
    setting by setting. A by-setting comparison favours a modem whose signal arrives louder.
- **Levels.** Equal average power where possible; VARA HF (5.4 dB under), Aether HF (0.9 dB
    under) and Mercury's development build (about 5–10 dB under) and ULTRA (about 4–5 dB under at WGN 40) are documented exceptions. ARDOP 1.0.3.587 ran at a drive that was recorded wrongly during the sweeps (86 against the 90 actually sent, section 2); the level was the same in every run. ARDOP 1.9.0.594 ran at drive 80. The axis is measured S:N in every case.
- **Modem settings.** Defaults, except where the bench required otherwise. All changes are listed
    in section 2 and in the results log.
- **ARDOP 1.9.0.594 is not comparable like for like with 587.** It ran at Express `Drive Level` 80 on Winlink Express 1.8.6.6 on
    IONOS firmware 2.06; the 587 sweeps ran at an effective drive of 90 on Express 1.8.6.5. Its measured S:N at setting 40 was
    23.4 dB against 587's 28.5 dB, a 5 dB difference that is larger than the nominal drive step; the cause is untested (the inference
    is that the signal level at the receiver sets where the floor sits). It has three IONOS settings (40, 35, 30), 50 KB only, two runs
    each (the setting-30 S:N from one run), no 5 KB, no low-S:N points, no crest run and no cliff search, so nothing is stated for
    it below 20.3 dB. 587 stays the reference for the rest of the S:N range. The report draws no conclusion about which of the
    two is faster on white noise.
- **Development builds.** Mercury's build 19947164, ARDOP 1.0.3.587, ARDOP 1.9.0.594 and ULTRA 0.6.4.5-pre-alpha are not releases.
    ULTRA's pre-alpha builds change quickly, and both ends must run the same build. ARDOP 1.0.3.587 needs a patched
    Winlink Express 1.8.6.5 and bandwidth 2400 to run its Burst mode, and its commit is unknown. ARDOP 1.9.0.594 runs Burst
    on Winlink Express 1.8.6.6 at bandwidth 2400; its developer plans a public release, and its label here will change then.
- **Versions.** Each modem was tested on one pinned version; newer versions may differ. Mercury
    was tested twice: 1.9.23 (first round) and a development build that is newer than any release.
    Mercury's development pace is fast, so its next releases may differ again.
- **The relay** held Winlink's 5-minute timer disconnect for VARA-type modems (ULTRA included). Without it, long
    messages at low S:N would fail in Winlink Express peer-to-peer sessions. Mercury's development
    build handled the timer itself instead, which is how a user would run it.
- **ULTRA's limit** is only bracketed (0.7 to 3.4 dB), and its 3.4 dB point rests on two complete runs and one partial one.
- **ARDOP 1.9.0.594's limit** is not measured: its lowest point is 20.3 dB.
- **Mercury's and ARDOP's limits** are approximate. They were not searched with the cliff method;
    Mercury's development build was still delivering at its lowest point (−9.0 dB), and ARDOP 1.0.3.587 at
    its lowest, −3.9 dB.

## 7. Data and reproducibility

- **Per-run data** (run sheets, results per run and per message, measured S:N, crest factors) is
    in [data/](../data/) (ARDOP 1.0.3.587's campaigns, `sweep-ardop587-50k-bw2400`, `sweep-ardop587-5k-bw2400` and `crest-ardop587-bw2400`, and ARDOP 1.9.0.594's floor check, `floor-ardop594` (`runs/floor-ardop594.toml`), are added with the next data export). The chart data is in [charts/wgn/points.csv](charts/wgn/points.csv)
    (the interim report's, with Mercury 1.9.23, stays in
    [charts/interim-wgn/points.csv](charts/interim-wgn/points.csv)).
- **Chart rebuild.** `points.csv` and the charts come from `hfbench report` over the campaigns listed in the table's `run_ids`
    plus `floor-ardop594` (modem versions relabelled in a scratch copy of the run sheets, as for 587 and Mercury; the 79 earlier
    points are unchanged, 3 new ones added), then `scripts/wgn_pactor_chart.py` for the PACTOR 4 chart.
- **Raw logs:** Winlink session logs, modem logs, relay logs, S:N recordings and transmit crest
    logs are attached to the GitHub releases, latest
    [data-20261120](https://github.com/jjones9527/hf-modem-bench/releases/tag/data-20261120). They
    are redacted only for the station's location and the bench computer's identifiers.
- **The full record,** with every bench fault and decision, is in [results-log.md](results-log.md).
    The plan is in [test-plan.md](test-plan.md) and the bench calibration in
    [bench-setup.md](bench-setup.md).
- **The bench software** (runner, IONOS control, S:N and crest measurement) is in this
    repository.
