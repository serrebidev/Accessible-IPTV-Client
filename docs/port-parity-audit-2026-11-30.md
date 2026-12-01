# Port parity audit, 2026-11-30

Reference: this Python client at v1.152.7 (`docs/help/en.md` is the feature list).
Compared against Rust v0.4.44, Android v0.2.27 and iOS v0.8.4 by guide text and source search.
Desktop-only features (system tray, Windows wake timers, shutdown after recordings,
Authenticode updater, audio output device picker) are not counted as mobile gaps.

## Rust

The Rust app implements every Python menu feature checked (Assign Programme Guide,
Find Another Airing, Recording Conflicts, Pause Recording Rule, named bookmarks,
saved programme searches, favourite lists, Report an issue and the rest).
Its user guide lags the code.

- R1 (easy, muse, help caught up in v0.4.45). `docs/help/en.md` and its 13 translations still say Chromecast is not
  supported and leave out features the code has (scheduled-recording review tools,
  Skip This Occurrence, Find Another Airing, Padding for This Recording, Repeat on
  Weekdays, Recording Problem Times, Report an issue, Export Favourite List).
- Known non-ports, decided earlier: AirPlay casting, Python's Chromecast probe and
  TS-remux relay ladder.

## Android and iOS

Done this round. The easy half went to muse.ai, the harder half to Claude Code.
Shipped as Android 0.2.28 and iOS 0.8.5.

- A1 (easy, muse). Android: Mute / Unmute in the player; survives channel changes and reconnects.
- A2 (easy, muse). Android: Back 10 s, Forward 10 s, Back 1 min, Forward 1 min and Time
  (elapsed, total, remaining) for seekable media. Not shown for live channels.
- I1 (easy, muse). iOS: on-screen Back 10 s, Forward 10 s and Time buttons, using the existing
  `PlayerController.skip(by:)`.
- A3 (easy, muse). Android: Add to Calendar on programme rows (calendar insert intent).
- I2 (easy, muse). iOS: Add to Calendar on programme rows (.ics file in the share sheet).
- A4 (easy, muse). Android: refuse to start a recording or download below 256 MiB free space.
- A5 (hard). Android: programme reminders: set from a programme, notify 5 minutes
  before the start, survive a reboot, More > Reminders lists and cancels.
- I6 (hard). iOS: reminders existed only as a Siri action; added Remind me on programme
  rows and More > Reminders (lists Siri's too).
- A6 / I3 (hard). Android and iOS: Automatically Play the Next Episode (off by default,
  10-second countdown, Play Now / Cancel) and Previous / Next Episode in the player.
- I4 (hard). iOS: saved resume positions (none existed) in Android's `resumePositions`
  format, and a Continue Watching list.
- A7 (hard). Android: subtitle timing and loading an SRT/WebVTT subtitle file.
- I5 (hard). iOS: subtitle timing.
- iOS `tools/build_help.py` now maps the Android help by section; global paragraph
  numbers broke because the translations place Android-only lines differently.

Found, larger, not started this round. All nine have since shipped, in five batches:

- Automatic playlist refresh every three hours. Shipped as Android 0.2.29 and iOS 0.8.6.
- Assign Programme Guide (manual guide channel per playlist channel). Shipped as
  Android 0.2.29 and iOS 0.8.6.
- Recording connection limits per account and the related conflict checks. Shipped as
  Android 0.2.30 and iOS 0.8.7.
- Programme Guide by Time (what is on at a chosen date and time). Shipped as
  Android 0.2.30 and iOS 0.8.7.
- Record Daily / Weekly / Series rules on Android and iOS. Shipped as Android 0.2.30
  and iOS 0.8.7.
- Saved programme searches with alerts. Shipped as Android 0.2.31 and iOS 0.8.8.
- Recording library tools: rename title, trash/restore, search, sort, playback queue.
  Shipped as Android 0.2.31 and iOS 0.8.8. Named saved playback queues (save the queue
  under a name, load it back, delete it; up to 30) followed as Android 0.2.33 and
  iOS 0.8.10.
- Named favourite lists with export/import. Shipped as Android 0.2.31 and iOS 0.8.8.
- Casting to DLNA/UPnP, Sonos, Roku and Kodi from the phone apps. Shipped as
  Android 0.2.32 and iOS 0.8.9. iOS limitation: DLNA and Roku are added by address —
  SSDP discovery needs Apple's multicast entitlement, which AltStore distribution
  cannot get; Kodi and Sonos auto-discover via Bonjour.
