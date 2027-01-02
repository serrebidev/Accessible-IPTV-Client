# Changelog

Readable release history for Accessible IPTV Client. New entries are prepended automatically by `build.bat release`. Older entries were reconstructed from the [Forgejo mirror](https://git.serrebiradio.com/serrebi/Accessible-IPTV-Client).
## v1.155.3 - 2027-01-02

### Bug fixes

- Fix silent playback failure when VLC is not installed (#143)

## v1.155.2 - 2027-01-02

### Other changes

- Translate the Cancel button in the remaining windows (#145)

## v1.155.1 - 2027-01-02

### Other changes

- No notable changes.

## v1.155.0 - 2027-01-01

### Features

- Add Ukrainian translation of the interface (#139)

### Bug fixes

- Give choice and text dialogs the app's own OK and Cancel buttons
- Make the equalizer preset names translatable
- Translate the Uncategorized category fallback

### Other changes

- I18n: add the Ukrainian user guide and list Ukrainian in the guides
- I18n: translate the equalizer preset names into Ukrainian

## v1.154.1 - 2026-12-23

### Bug fixes

- Sign in to a Stalker portal again after a failed login
- Read stream headers that Kodi playlists separate with an ampersand
- Cast channels whose playlist sends its segments from another server
- Try an update download again when the connection drops partway
- Keep a guide's time shift and a playlist's hidden categories when its address is edited
- Record two programmes back to back on an account with one connection
- The Mac app reports its real version

## v1.154.0 - 2026-12-22

### Features

- Hide categories, sort channels, step to the next channel and browse all films and series
- Stream information, audio delay and picture shape in the built-in player
- Edit playlist sources, provider accounts and guide addresses

### Bug fixes

- Retry a settings backup when another program briefly holds the old file
- Save films with MP4 subtitles as MKV recordings

## v1.153.1 - 2026-12-21

### Bug fixes

- Make the tray icon work from the keyboard

## v1.153.0 - 2026-12-19

### Features

- Accessible multi-band equalizer in the built-in player

### Bug fixes

- Make the equalizer dialog keyboard-operable on macOS

## v1.152.19 - 2026-12-18

### Bug fixes

- Name the backup operation in password prompts, allow retry, and save a verified recovery copy before importing

## v1.152.18 - 2026-12-17

### Bug fixes

- Right-click acts on the row under the pointer on macOS

## v1.152.17 - 2026-12-15

### Other changes

- Preserve the remote playlist cache if a replacement fails

## v1.152.16 - 2026-12-14

### Other changes

- Refine Hungarian menus, help and release notes

## v1.152.15 - 2026-12-12

### Other changes

- Navigate the macOS category tree with Left and Right
- Present macOS category rows as read-only tree labels
- Expose the macOS category tree to VoiceOver
- Restore VoiceOver announcements and Dock reopen on macOS (#123)
- Find external MPV installations on macOS (#124)
- Keep macOS app settings outside the signed bundle (#122)
- Use native macOS trust for HTTPS downloads (#121)

## v1.152.14 - 2026-12-04

### Bug fixes

- Fix recording, playback, playlist and VOD regressions (#56)

## v1.152.13 - 2026-12-04

### Bug fixes

- Fix recording, playback, playlist and accessibility regressions (#55)

## v1.152.12 - 2026-12-04

### Other changes

- Protect recordings during shutdown and verify archive download output (#54)

## v1.152.11 - 2026-12-03

### Bug fixes

- Fix recording space checks, seeks, subtitle decoding and settings recovery (#53)

## v1.152.10 - 2026-12-03

### Other changes

- Ignore nested XMLTV metadata and restore Hungarian release note (#52)

## v1.152.9 - 2026-12-01

### Other changes

- Polish Hungarian localization for v1.152.8 (#51)

## v1.152.8 - 2026-11-30

### Other changes

- Preserve guide, recording and backup data (#50)

## v1.152.7 - 2026-11-30

### Bug fixes

- Fix remaining guide, recording, and playback regressions (#49)

## v1.152.6 - 2026-11-28

### Bug fixes

- Fix recording, playback, and schedule regressions

## v1.152.5 - 2026-11-28

### Other changes

- Refine Hungarian menus, help and release notes

## v1.152.4 - 2026-11-27

### Other changes

- Improve recording workflows and playback tools

## v1.152.3 - 2026-11-27

### Other changes

- Refine Hungarian menus, help and release notes (#45)

## v1.152.2 - 2026-11-27

### Other changes

- Improve recording reliability, scheduling and local playback (#44)

## v1.152.1 - 2026-11-26

### Other changes

- Polish Hungarian UI, user guide and release notes (#43)

## v1.152.0 - 2026-11-24

### Features

- Report an issue on GitHub from the Help menu

## v1.151.6 - 2026-11-23

### Other changes

- Improve recording plans and local playback accessibility

## v1.151.5 - 2026-11-21

### Other changes

- Improve recording scheduling and add local broadcast clips and portable favourites

## v1.151.4 - 2026-11-21

### Other changes

- Recover recurring recordings and extend the guide and recording library
- MacOS legs to the xcode-27 image (macOS 27)
- All runs on GitHub runners, macOS legs on newest image

## v1.151.3 - 2026-11-20

### Other changes

- Improve durable planning and add recording exports (#39)
- Run checks on GitHub runners, not the local Forgejo runner

## v1.151.2 - 2026-11-18

### Bug fixes

- Start the built-in player at 100 percent volume

### Documentation

- Add reviewed Hungarian CREDITS translation (#38)

## v1.151.1 - 2026-11-17

### Bug fixes

- Hungarian localization for v1.150.67-v1.151.0 release notes and About credits

## v1.151.0 - 2026-11-17

### Features

- Allow the built-in player volume to boost up to 200 percent

## v1.150.68 - 2026-11-16

### Accessibility

- Make every About link a tab stop

## v1.150.67 - 2026-11-16

### Bug fixes

- Drop upload-artifact steps Forgejo rejects after publish

### Documentation

- Expand About dialog with credits and links
- Add About links to credits
- Standardize README and add credits

## v1.150.66 - 2026-11-15

### Other changes

- Improve recording tools, playback navigation and data recovery (#36)
- Complete Hungarian v1.150.65 notes and isolate the native dialog test (#35)

## v1.150.65 - 2026-11-12

### Bug fixes

- Retry transient Forgejo upload failures

### Other changes

- Add accessible playback and recording tools with safer state recovery (#34)

## v1.150.64 - 2026-11-10

### Other changes

- Improve DVR reliability and add accessible recording and playback tools (#33)

## v1.150.63 - 2026-11-10

### Bug fixes

- Drain a rejected upload before answering 404

### Other changes

- Build the .deb in local WSL

## v1.150.62 - 2026-11-08

### Bug fixes

- Publish releases to Forgejo instead of GitHub
- Build and upload the Linux .deb on every release

## v1.150.61 - 2026-11-08

### Other changes

- Move update checks, update downloads and project links from GitHub to Forgejo

## v1.150.60 - 2026-11-08

### Other changes

- Add manual recording times, VOD navigation, favourite lists, saved guide searches and full backups (#119)

## v1.150.59 - 2026-11-07

### Other changes

- Add episode-aware rerun suppression and per-event announcement switches (#118)

## v1.150.58 - 2026-11-01

### Other changes

- Playlist-scope combo: preview-only traversal, commit on activation (from #116) (#117)

## v1.150.57 - 2026-11-01

### Other changes

- Now-playing refresh answers to the gate and shares guide indexes (#109) (#115)

## v1.150.56 - 2026-11-01

### Other changes

- Search scans answer to the gate ticket; result batches yield to interaction (#108) (#114)

## v1.150.55 - 2026-11-01

### Other changes

- Playlist publication yields to interaction through the gate's playlist lane (#107) (#112)

## v1.150.54 - 2026-11-01

### Other changes

- Responsiveness: app-level cancellation and interaction gate (#106) (#111)

## v1.150.53 - 2026-11-01

### Other changes

- Update checks and downloads retry brief network drops and name the real failure instead of always saying check your connection

## v1.150.52 - 2026-11-01

### Other changes

- Improve large-playlist responsiveness and performance guards (replacement for #103) (#104)

## v1.150.51 - 2026-11-01

### Other changes

- Improve large-playlist responsiveness and stale background work (#102)

## v1.150.50 - 2026-11-01

### Other changes

- Audit the low-latency playback rules against a real 60 ms-away source

## v1.150.49 - 2026-10-28

### Other changes

- Add programme reminders and recording storage preflight (#101)

## v1.150.48 - 2026-10-27

### Other changes

- Add stable VOD resume identities and accessible continue-watching library (#100)

## v1.150.47 - 2026-10-27

### Other changes

- Complete reviewed Hungarian release notes and playback help (#99)

## v1.150.46 - 2026-10-27

### Bug fixes

- Fix scheduled buffered recordings and cold-start bitrate cap (replacement for #97) (#98)

## v1.150.45 - 2026-10-27

### Other changes

- Add bounded shared live buffer, rewind controls and sleep fade (#96)
- Add built-in sleep timer, VOD resume, command search and filtered diagnostics (#94)

## v1.150.44 - 2026-10-25

### Bug fixes

- Fix subtitle markup leaking into speech after unmatched openers (#93)

## v1.150.43 - 2026-10-25

### Other changes

- Land subtitle follow-up from #87: ASS speech, verified reloads, private voice rate (#92)

## v1.150.42 - 2026-10-24

### Bug fixes

- Abort stalled recording relay sources (#91)

## v1.150.41 - 2026-10-24

### Other changes

- Send complete audit changes upstream (#89)

## v1.150.40 - 2026-10-23

### Other changes

- No notable changes.

## v1.150.39 - 2026-10-23

### Bug fixes

- Fix MPV startup failure reporting and defer played-channel history (#84) (#85)

## v1.150.38 - 2026-10-23

### Bug fixes

- Fix remaining subtitle speech ownership, MPV cue assembly and output routing (#83)

### Documentation

- Configure Matt Pocock engineering skills

## v1.150.37 - 2026-10-22

### Bug fixes

- Two channels starred at once, and a relayed recording that lost its tail (#82)

## v1.150.36 - 2026-10-22

### Bug fixes

- A finished download is not junk, and a first run works (#80)

## v1.150.35 - 2026-10-22

### Bug fixes

- The account dialog stops inventing, and catch-up asks on the provider's clock (#79)

## v1.150.34 - 2026-10-22

### Bug fixes

- The MPV pipe belongs to one session (#77)

### Documentation

- Move the learnings out of agents.md, one file per subject (#75)

### Other changes

- Run the suite and the lint on every push and pull request (#76)

## v1.150.33 - 2026-10-22

### Bug fixes

- A number in an id cannot make two names agree (#72)

## v1.150.32 - 2026-10-22

### Bug fixes

- The channel that showed another channel's programme (#71)

## v1.150.31 - 2026-10-22

### Bug fixes

- The gaps the two-axis review found in the byte order mark fix (#70)

## v1.150.30 - 2026-10-22

### Bug fixes

- The playlist that opened with a byte order mark as its first channel (#69)

## v1.150.29 - 2026-10-22

### Bug fixes

- BBC 1 is not BBC 2 (#68)

## v1.150.28 - 2026-10-22

### Bug fixes

- The exit that froze the window, the help that was not there, and the tool that reported the session (#67)

## v1.150.27 - 2026-10-22

### Bug fixes

- The channel list that appeared ten seconds late, and the load that could not be measured (#66)

## v1.150.26 - 2026-10-22

### Bug fixes

- The categories that said no channels while the playlist was loading, and the logo nobody shows (#65)

## v1.150.25 - 2026-10-22

### Bug fixes

- The proxy that was never stopped, and the guide that did not exist yet (#64)

## v1.150.24 - 2026-10-22

### Bug fixes

- The lookup that read the whole playlist (#63)

## v1.150.23 - 2026-10-22

### Bug fixes

- The token that followed a redirect, the signature that was checked too late, and the guide that came in blank (#62)

## v1.150.22 - 2026-10-21

### Bug fixes

- The exit warning, the cast that started after the stop, and the row that took the catalogue (#61)

## v1.150.21 - 2026-10-21

### Bug fixes

- The canceled recording, the guide that loaded nothing, and the playlist that vanished (#60)

## v1.150.20 - 2026-10-21

### Bug fixes

- The player is told what the media is (#59)

## v1.150.19 - 2026-10-21

### Bug fixes

- A refreshed credential replaces the running transcode (#58)

## v1.150.18 - 2026-10-21

### Bug fixes

- The words that are not tags, the lock that is not ours, and the MPV handshake (#57)

## v1.150.17 - 2026-10-21

### Bug fixes

- The words that are not country codes, and the headers that are not headers (#56)

## v1.150.16 - 2026-10-21

### Bug fixes

- Two deadlocks, a recording that was truncated on the way out, and the wrong row acted on (#55)

## v1.150.15 - 2026-10-21

### Bug fixes

- The MPV adapter starts on a worker, and the one-copy guard is per user (#54)

## v1.150.14 - 2026-10-21

### Bug fixes

- The recording relay needs a token, the Stalker MAC is masked, and a country code is only a country when it is written like one (#53)

## v1.150.13 - 2026-10-21

### Bug fixes

- The built-in player's cues must reach the speech manager, and six more audit findings (#52)

## v1.150.12 - 2026-10-21

### Bug fixes

- Cache the guide usability check instead of scanning the index on the GUI thread (#51)

## v1.150.11 - 2026-10-21

### Bug fixes

- The DVR series scan must not block the scheduler, and four more audit findings (#50)

## v1.150.10 - 2026-10-20

### Bug fixes

- Six more audit findings - the modal guard, the subtitle toggle, a bad EPG date, and three config/provider ones (#49)

## v1.150.9 - 2026-10-20

### Bug fixes

- Keep the update manifest from pinning its own certificate, and four more audit fixes (#48)

## v1.150.8 - 2026-10-20

### Bug fixes

- Name the cast and EPG lists, report a failed cast, and fix a failed catch-up lookup (#46)

## v1.150.7 - 2026-10-18

### Bug fixes

- Reduce live refresh and recording playback delay

## v1.150.6 - 2026-10-17

### Bug fixes

- Stop the proxy waiting two seconds on every stop

## v1.150.5 - 2026-10-17

### Bug fixes

- Keep the saved live buffer and never slow playback to build one

## v1.150.4 - 2026-10-16

### Bug fixes

- Skip silent player Tab stops and disable playback controls after connection failure

## v1.150.3 - 2026-10-13

### Bug fixes

- Start live playback with a half-second cache while keeping the 25-second cushion

## v1.150.2 - 2026-10-13

### Bug fixes

- Build a 25-second live cushion without delaying first playback

## v1.150.1 - 2026-10-13

### Bug fixes

- Catch-up links use complete archive addresses

## v1.150.0 - 2026-10-13

### Features

- Live channels start fast and build a 10-second cushion

## v1.149.4 - 2026-10-09

### Bug fixes

- Windows catch-up downloads work with incomplete certificate chains

## v1.149.3 - 2026-10-09

### Bug fixes

- A failed cast from the player no longer blocks Teleelevidenie

## v1.149.2 - 2026-10-09

### Bug fixes

- The player keeps keyboard focus after a failed cast
- An audio-only recording format chosen on a TV channel is used
- Catch-up downloads on Teleelevidenie find the programme file again

## v1.149.1 - 2026-10-09

### Bug fixes

- App crashed at startup in v1.149.0

## v1.149.0 - 2026-10-09

### Features

- Channel search lists the closest names first
- Implement Tibor #45 architectural items 1-8

### Bug fixes

- MPV subtitle requests wait for the answer instead of giving up
- Opening the same stream in another player is no longer ignored
- Restore fast startup while keeping burst recovery
- Keep live streams connected through provider pauses

### Other changes

- I18n: fix UI string translations (13 languages)
- I18n: translate new subtitle-speech UI strings (13 languages)

## v1.148.0 - 2026-10-09

### Features

- Read the current subtitle again and review earlier ones

### Bug fixes

- Bound subtitle review by the playhead and offer it in Keyboard Shortcuts

## v1.147.3 - 2026-10-08

### Bug fixes

- Channels slow to start after browsing on Dispatcharr

## v1.147.2 - 2026-10-08

### Bug fixes

- App crashed at startup in v1.147 (application voice COM calls)

## v1.147.1 - 2026-10-08

### Bug fixes

- Complete subtitle-speech follow-ups from issue #37 review

### Other changes

- I18n: translate subtitle-speech follow-up strings (12 languages)

## v1.147.0 - 2026-10-08

### Features

- Wire MPV subtitle speech, backend choice and capability report into the app (issue #37)
- Add application-owned TTS backend with volume and output selection (issue #37)
- Add MPV session adapter for subtitle text via JSON IPC (issue #37)
- Add player-independent subtitle speech manager (issue #37)

## v1.146.5 - 2026-10-07

### Bug fixes

- Stop hanging on a channel whose streams are all offline (#44)

## v1.146.4 - 2026-10-06

### Bug fixes

- Stop a waiting reconnect from restarting a newly chosen channel (#43)

## v1.146.3 - 2026-10-06

### Bug fixes

- Keep retrying live channels while the server restarts them (#42)

## v1.146.2 - 2026-10-06

### Bug fixes

- Start channels faster and stop the pause after pressing Enter (#41)

## v1.146.1 - 2026-10-06

### Bug fixes

- Stop freezes on guide search results and cut background CPU use

## v1.146.0 - 2026-10-06

### Features

- Use the guide a playlist links to in its first line

### Bug fixes

- Import guides added while an EPG import is running

## v1.145.1 - 2026-10-06

### Bug fixes

- Show translated What's New text instead of a table of every language
- Forget guide channels the EPG no longer lists
- Keep guide history and use less disk space during EPG imports
- Search the EPG for % and _ literally
- Play catch-up on Xtream and Dispatcharr channels
- Read each channel's own programme in the channel list
- Show each channel's own guide in View EPG and catch-up lists

## v1.145.0 - 2026-10-05

### Features

- Read the current subtitle again and review earlier ones (#38)

### Bug fixes

- Cast dialog, stale EPG lock and cast relay thread join

## v1.144.15 - 2026-10-05

### Bug fixes

- Restore context help for audio output, recordings and casting

## v1.144.14 - 2026-10-05

### Bug fixes

- Request gzip and retry Winsock aborts so imports finish

## v1.144.13 - 2026-10-03

### Other changes

- Update dependencies and GitHub Actions for Node 24

## v1.144.12 - 2026-10-03

### Bug fixes

- Honor playback buffer settings and reset them on channel changes

## v1.144.11 - 2026-10-02

### Bug fixes

- Select the first channel result so its stream URL is available

## v1.144.10 - 2026-10-02

### Bug fixes

- Keep 6 seconds of live TV buffered so network hiccups no longer stall

## v1.144.9 - 2026-10-01

### Bug fixes

- Keep 4 seconds of live TV buffered so short source pauses no longer stall

## v1.144.8 - 2026-10-01

### Bug fixes

- Drop a channel's old schedule when its id now names another channel

### Other changes

- Remove stale committed binaries (1 files)

## v1.144.7 - 2026-10-01

### Bug fixes

- Never open a stream-type probe while something is playing

## v1.144.6 - 2026-09-30

### Bug fixes

- Tolerate brief live buffering without reconnecting

## v1.144.5 - 2026-09-29

### Bug fixes

- Stop reconnecting while a reconnect is still buffering

## v1.144.4 - 2026-09-29

### Bug fixes

- Play EPG live results as live streams

## v1.144.3 - 2026-09-27

### Bug fixes

- Replace stale programmes and recover abandoned imports

## v1.144.2 - 2026-09-27

### Bug fixes

- Open the catch-up list after its guide lookup, not at the cost of a frozen app
- Accept valid XMLTV timestamps shorter than 14 digits

## v1.144.1 - 2026-09-25

### Bug fixes

- F5 refreshes only the highlighted playlist

## v1.144.0 - 2026-09-25

### Features

- Refresh a playlist from the Playlist Manager menu

## v1.143.1 - 2026-09-25

### Accessibility

- Make NVDA read player status and subtitle cues

## v1.143.0 - 2026-09-25

### Features

- Speak subtitles from loaded SRT and WebVTT files (#37)

## v1.142.3 - 2026-09-25

### Other changes

- Stop bundling IPython, jedi and mypy and silence pycparser warnings

## v1.142.2 - 2026-09-25

### Bug fixes

- Translate backup errors, file filters and shortcut conflicts

### Other changes

- I18n(hu): review v1.142.1 additions and document subtitle speech audit (#36)

## v1.142.1 - 2026-09-24

### Other changes

- No notable changes.

## v1.142.0 - 2026-09-24

### Features

- Complete accessible playback and recording controls (#4)

### Documentation

- Drop a machine-specific path from agents notes

## v1.141.1 - 2026-09-23

### Other changes

- No notable changes.

## v1.141.0 - 2026-09-23

### Features

- Build a macOS app with ffmpeg and VLC bundled

## v1.140.1 - 2026-09-23

### Documentation

- Add missing #22 Hungarian tray-exit paragraph to hu.md

## v1.140.0 - 2026-09-22

### Features

- Make formats follow stream media type
- Collapse older English releases behind a toggle (#28)

### Accessibility

- Name manager lists, repair What's on Now keys, select now-airing EPG row (#3)

## v1.139.1 - 2026-09-21

### Other changes

- No notable changes.

## v1.139.0 - 2026-09-19

### Features

- Add recording problem jump times and fix update handoff

## v1.138.4 - 2026-09-19

### Bug fixes

- The Applications key opens the scheduled-recording menu, not Alt
- File > Exit quits even when Minimize to System Tray is on

## v1.138.3 - 2026-09-19

### Bug fixes

- Close the window when the update is done, and stop pressing Alt

## v1.138.2 - 2026-09-19

### Bug fixes

- Keep the window heard, and confirm the update only once

## v1.138.1 - 2026-09-19

### Bug fixes

- Stop Restart Manager aborting the silent install (#31)
- Keep one window on screen for the whole update (#30)

## v1.138.0 - 2026-09-19

### Features

- End every recording log with a summary of its length and problems

### Bug fixes

- Show ffmpeg's error in a failed download, not its command line

## v1.137.3 - 2026-09-19

### Bug fixes

- Run one copy of the app, so a reopened app cannot ruin a recording

## v1.137.2 - 2026-09-19

### Bug fixes

- Skip the UAC notice when Windows will not ask, and keep the update focused

## v1.137.1 - 2026-09-18

### Bug fixes

- Keep the status window focused through the install (fixes #30)

## v1.137.0 - 2026-09-18

### Features

- Install casting with the Debian package
- Cast to Chromecast, AirPlay, UPnP/DLNA, Sonos, Roku and Kodi with Caster's engine

## v1.136.9 - 2026-09-18

### Bug fixes

- Never mix an old partial guide download into a new one, and check update signatures more strictly
- Record rtmp, rtsp and udp channels, and stop recordings canceled while starting
- Keep other devices on the network out of the casting proxy

## v1.136.8 - 2026-09-18

### Bug fixes

- Say why an update failed and never leave a broken install (#26)

## v1.136.7 - 2026-09-18

### Bug fixes

- Show OK and Cancel in the app's language in every dialog (#29)

### Other changes

- Keep What's New translation commits out of the release notes (#27)

## v1.136.6 - 2026-09-17

- No notable changes.

## v1.136.5 - 2026-09-17

### Other changes

- Stop a release until every language except Hungarian is translated

## v1.136.4 - 2026-09-17

### Documentation

- Translate the latest help and release notes into every language except Hungarian

## v1.136.3 - 2026-09-17

### Other changes

- I18n(hu): translate the current What's New release notes (#26)

## v1.136.2 - 2026-09-17

### Bug fixes

- Start the Windows updater reliably and report when it cannot (#26)

### Other changes

- I18n(hu): clearer restart wording in the update prompt (#26)

## v1.136.1 - 2026-09-16

### Bug fixes

- Never classify Breaking from commit body prose

### Other changes

- I18n(hu): finalize v1.136.0 release-note localization and help wording

## v1.136.0 - 2026-09-16

### Features

- Localize What's New release notes

## v1.135.4 - 2026-09-16

- Align English help with v1.135.3 behavior
- Remove accidentally uploaded root hu.md
- Finalize Hungarian guide for v1.135.3

## v1.135.3 - 2026-09-14

- Restore show-player shortcut

## v1.135.2 - 2026-09-13

- Enforce Teleelevidenie single-stream sessions

## v1.135.1 - 2026-09-12

- Protect scheduled recordings on exit

## v1.135.0 - 2026-09-12

- Add in-app What's New history and refine scheduled recording deletion

## v1.134.3 - 2026-09-12

- Stop bundled ffmpeg before updating

## v1.134.2 - 2026-09-12

- Queue-dvr-notifications-and-improve-schedule-management
- Record issue-review chronology and help-source lesson

## v1.134.1 - 2026-09-12

- Apply final Hungarian gettext and help wording from #20
- Use the definite article in the Hungarian update-confirmation message
- Record catch-up truncation, padding and PO-filling learnings

## v1.134.0 - 2026-09-12

- Update confirmation, recording diagnostics, scheduler guidance, catch-up padding and truncation retries
- Ignore local agent scratch and the stray root update manifest

## v1.133.0 - 2026-09-12

- Translate the update helper's status window (#18)
- Proofread Hungarian user guide and interface wording (#17)
- Prefer exact channel name when scores tie (#16)
- Refresh catalogue source references

## v1.132.2 - 2026-09-11

- Close probe and redirect responses instead of leaking them

## v1.132.1 - 2026-09-11

- Preserve focus during recording handoffs (#15)

## v1.132.0 - 2026-09-11

- AI-drafted translations of the user guide in all 13 languages

## v1.131.0 - 2026-09-11

- Offline User Guide with context-sensitive F1 help (#14)

## v1.130.0 - 2026-09-11

- Watch and record a channel on one provider connection
- Catch-up cancel, return after download errors, and Del on favorites
- View EPG finds a channel by its own name before fuzzy ties
- Let a one-stream provider release the stream before ffmpeg asks
- Clear leftover update staging folders from Temp

## v1.129.0 - 2026-09-11

- View EPG starts at the programme on air now, without buttons
- Say why a catch-up download failed instead of a raw code
- Find the direct download without opening the archive stream
- Recover stalled live audio or video (#12)

## v1.128.1 - 2026-09-11

- Clearer Hungarian wording for the download-window hint
- Keep the chosen or described audio track

## v1.128.0 - 2026-09-11

- Name catch-up downloads for when the programme aired

## v1.127.0 - 2026-09-11

- Closing the player returns to the catch-up list
- Grey out the Player menu while nothing is playing
- Rename and Delete move to the EPG Manager's context menu
- A fuller programme description replaces a shorter one on re-import
- Run the Windows installer in English or Hungarian, following Windows
- Support Teleelevidenie timeshift archive (#11)
- Escape hides the download window; View > Show Downloads brings it back
- NVDA reads the whole update message
- More natural Hungarian wording for the delete-playlist question

## v1.126.0 - 2026-09-10

- Shorten the row actions to Rename, Delete and Catch-up
- Confirm before deleting a playlist
- Keep a window on screen for the whole install
- Drop the catch-up dialog's Close button
- Make the episode description Tab ring reversible
- Translate every string that was still English
- Pin the channels -> description -> URL Tab ring

## v1.125.1 - 2026-09-09

- Refine Hungarian EPG import messages
- Keep en.po msgstrs empty

## v1.125.0 - 2026-09-09

- Say when an EPG import has finished
- Let catch-up downloads use the fast direct file again
- Stop the app freezing when the player is closed during an EPG import
- Restore Hungarian gettext source references
- Update Hungarian translation

## v1.124.1 - 2026-09-08

- Add standard list rename and delete shortcuts

## v1.124.0 - 2026-09-08

- Survive-rename audio memory, cleaner catch-up Tab order, and an episode description field

## v1.123.1 - 2026-09-08

- Stop the Audio Output Device menu from crashing the player
- Keep the video off when a background stream reconnects

## v1.123.0 - 2026-09-08

- Install an update without a second confirmation and stop announcing success
- Apply the remembered audio track again by reading libVLC's state correctly

## v1.122.1 - 2026-09-08

- Make Tab and Shift+Tab reverse each other when the stream URL is hidden

## v1.122.0 - 2026-09-08

- Remember the audio track per channel, announce the one that is really playing, and stop a second update prompt from freezing the app

## v1.121.0 - 2026-09-08

- Record from the built-in player, Schedule Recording on EPG rows, an optional stream-URL field, and fixes for update restarts, About links, catch-up Enter and forgotten playlist names

## v1.120.0 - 2026-09-07

- Inline download errors and automatic catch-up download retry

## v1.119.2 - 2026-09-07

- About links respond to Enter/Space, stacked modal boxes no longer disable the main window, digit channel names match EPG again, audio-description preference works and survives restarts, old EPG databases get a clear repair path

## v1.119.1 - 2026-09-07

- View EPG and catch-up download windows no longer fail silently on open; all dialog constructors swept; uncaught UI exceptions logged

## v1.119.0 - 2026-09-07

- Hourly update checks, fuzzy EPG row matching, next programme in rows, EPG dialog descriptions

## v1.118.0 - 2026-09-07

- Announce the on-air programme in each channel row; drop the EPG info field

## v1.117.0 - 2026-09-07

- Copy URL in the EPG and Playlist managers

## v1.116.0 - 2026-09-07

- Faster catch-up downloads, clearer download window, EPG descriptions, audio device picker

## v1.115.0 - 2026-09-07

- Catch-up download progress window, context-menu actions, screen-reader names

## v1.114.1 - 2026-09-06

- Let Tab and Shift+Tab escape the search box; guard async refocus

## v1.114.0 - 2026-09-06

- Catchup templates, per-playlist All Channels, richer logs, audio-track memory

## v1.113.1 - 2026-09-06

- Accessible-playlist-controls

## v1.113.0 - 2026-09-06

- Improve accessible playback and recording

## v1.112.1 - 2026-09-05

- Restore Tab access to channel search and programme information

## v1.112.0 - 2026-09-05

- Name playlists and EPG sources and fix playlist navigation
- Document aborted-release recovery and drop the local memory block

## v1.111.1 - 2026-09-05

- Add a playlist scope picker before the categories list

## v1.111.0 - 2026-09-03

- Favorites, a preferred audio track, and shutdown after recording
- Stop the test suite blocking behind an invisible wx dialog

## v1.110.3 - 2026-09-02

- Finish writing the MP4 before stopping FFmpeg

## v1.110.2 - 2026-08-29

- Decouple category selection from channel-list activation
- Record category list selection/activation decoupling

## v1.110.1 - 2026-08-29

- Tab moves focus from group list to channel list
- Record audio-track re-apply and i18n line-ending learnings

## v1.110.0 - 2026-08-29

- Add audio track selection and keep group-list focus

## v1.109.1 - 2026-08-19

- Discover chardet pipeline hidden imports instead of hard-coding them
- Complete the translation audit and harden playback, casting, and updates
- Pin changelog line endings

## v1.109.0 - 2026-07-30

- Allow MAC-only Stalker portal accounts
- Keep Windows detection subprocess-free
- Record Windows test tooling quirks
- Upload-artifact v7 for the Node 24 runtime
- Clear the Node 20 deprecation warning and pin .po endings to LF

## v1.108.1 - 2026-07-29

- Keep the Stalker and Xtream dialogs from opening behind the Playlist Manager

## v1.108.0 - 2026-07-29

- Add Account Info for Xtream Codes and Stalker accounts

## v1.107.0 - 2026-07-29

- Build a Debian package in CI
- Split #EXTINF on the first unquoted comma
- Refresh agents.md memory index and correct stale module facts
- Pin LF endings for shell and YAML sources
- Add app screenshots and Debian install instructions

## v1.106.1 - 2026-07-29

- Repair channel-name matching, remove leaked credentials and dead code
- Resync translation catalogues and pin chardet for the release build

## v1.106.0 - 2026-07-12

- Add 12 languages and keep catalogues synced on release

## v1.105.2 - 2026-07-12

- Group untagged channels as Uncategorized, not by guessed country

## v1.105.1 - 2026-07-12

- Stop misclassifying live channels and single-stream shows

## v1.105.0 - 2026-07-12

- Add Video on Demand view for movies and series

## v1.104.1 - 2026-07-11

- Prevent broad searches from freezing the UI

## v1.104.0 - 2026-07-10

- Maintain project changelog
- Stop searches freezing the UI while EPG import is running


## v1.103.5 - 2026-07-09

- Stabilize NVDA virtual search results

## v1.103.4 - 2026-07-09

- Stop NVDA crashes during search by guarding virtual-list updates
- Restyle README to match BlindRSS format
- Refresh auto-maintained memory references in agents.md
- Tweak README tagline wording

## v1.103.3 - 2026-07-01

- Keep portable config beside executable

## v1.103.2 - 2026-07-01

- Cut startup/EPG-import CPU cost across DB repair scans, XMLTV parsing, and playlist caching

## v1.103.1 - 2026-06-30

- Stop region-fallback regex from scanning past the id's trailing segment
- Verify gzip download completeness by byte count, not just header probe

## v1.103.0 - 2026-06-30

- Add Inno Setup release installer

## v1.102.2 - 2026-06-30

- Improve startup laziness and recorder fixture

## v1.102.1 - 2026-06-29

- Tolerate BOM-prefixed JSON manifests
- Extract signing thumbprint with clean PowerShell

## v1.102.0 - 2026-06-29

- Silent updates with an accessible progress window
- Stabilize recording HTTP fixtures

## v1.101.1 - 2026-06-28

- Speed up startup and update checks

## v1.101.0 - 2026-06-22

- Virtual channel list for large playlists, faster EPG, and multiple bug fixes

## v1.100.2 - 2026-06-22

- Update Hungarian translation

## v1.100.1 - 2026-06-20

- I18n: revise Hungarian translation (contributed by @htibcsike)

## v1.100.0 - 2026-06-18

- Add DVR scheduling

## v1.99.0 - 2026-06-18

- Add IPTV recording

## v1.98.0 - 2026-06-18

- Add gettext internationalization with Hungarian translation

## v1.97.11 - 2026-05-17

- Stop bundled proxy from dying on every request (noconsole stderr)

## v1.97.10 - 2026-05-17

- Respond fast and serve bootstrap when HLS warm-up exceeds Chromecast tolerance

## v1.97.9 - 2026-05-17

- Keep Chromecast alive while slow HLS upstreams warm up

## v1.97.8 - 2026-05-17

- Harden AirPlay and Chromecast casting
- Refresh agent project notes
- Update agent release build rules

## v1.97.7 - 2026-05-16

- This time, I worked on EPG, and it now works as well as it did before.
- Sorry for the missing older releases again. Hopefully it will not happen again. Want to see this project's history?
- Https://git.serrebiradio.com/serrebi/Accessible-IPTV-Client

## v1.97.6 - 2026-05-16

- Keep draft cleanup release-safe

## v1.97.5 - 2026-05-16

- Repair release state verification

## v1.97.4 - 2026-05-16

- Harden release ffmpeg packaging

## v1.97.3 - 2026-05-16

- Add Telegram group link to README
- Ignore .claude/ local settings
- Enforce non-draft releases
- Document build and release flow
- Improve EPG import freshness and regional matching
- Keep GitHub releases published

## v1.97.2 - 2026-05-04

- **Full Changelog**: https://github.com/serrebidev/Accessible-IPTV-Client/compare/v1.97.1...v1.97.2

## v1.97.1 - 2026-03-08

- Require fixing build warnings/errors before shipping
- Fix laggy live stream playback by enabling frame dropping and reducing restart aggression

## v1.97.0 - 2026-03-04

- Fix casting bugs, enable adaptive buffering, and improve Opus stream stability

## v1.96.0 - 2026-02-01

- Fix focus-stealing when app is minimized to tray

## v1.95.0 - 2026-01-31

- Add 'What's on Now' feature (File > What's on Now, Ctrl+W)

## v1.94.3 - 2026-01-31

- Reduce stream startup delay from 3-5s to 1-2s
- Update learnings with stream startup and position tracking fixes

## v1.94.2 - 2026-01-31

- Fix system tray focus for NVDA and improve Xtream TS stream detection

## v1.94.1 - 2026-01-31

- Add learning about tray focus fix for NVDA
- Fix system tray: single left-click now restores app
- Update agents.md: system tray fix documentation

## v1.94.0 - 2026-01-31

- Add learning about PowerShell module loading fix for Authenticode
- Add Help menu with About dialog; fix NVDA focus issues
- V1.93.27: Add test suite, fix tray focus for NVDA

## v1.93.26 - 2026-01-31

- Update agents.md with today's learnings
- Authenticode verification now works with PowerShell Core environment

## v1.93.25 - 2026-01-31

- Legacy release; see the Forgejo mirror tag history for details.

## v1.93.23 - 2026-01-31

- Fix audio mute bug and improve stream startup time

## v1.93.24 - 2026-01-30

- Fix updater Authenticode verification with better error messages
- Document updater Authenticode verification fix

## v1.93.22 - 2026-01-30

- Fix updater invisibility, auto-cleanup backups, and optimize stream buffering

## v1.93.21 - 2026-01-28

- Prioritize channels with schedule data over strict region matching

## v1.93.20 - 2026-01-28

- Increase initial buffer to 64KB to prevent early stalling

## v1.93.19 - 2026-01-28

- Remove strict region filtering to find matches even if region tags disagree

## v1.93.18 - 2026-01-28

- Auto-repair stale normalized names in EPG database on startup

## v1.93.17 - 2026-01-28

- Correctly normalize channel names with tags in brackets like (UKHD)

## v1.93.16 - 2026-01-28

- Legacy release; see the Forgejo mirror tag history for details.

## v1.93.15 - 2026-01-28

- Improve matching for channels with suffix tags like UKHD/UKSD

## v1.93.14 - 2026-01-28

- Reduce buffer for audio streams to 2s for instant playback
- Reduce default video buffering to 4-6s for faster startup

## v1.93.13 - 2026-01-28

- Make radio station detection case-insensitive

## v1.93.12 - 2026-01-28

- Optimize chunk size (8KB) and fill (24KB) to reduce latency

## v1.93.11 - 2026-01-28

- Add 128KB initial buffer fill to prevent start-up stutters

## v1.93.10 - 2026-01-28

- Restore iptvclient.conf from backup during update

## v1.93.9 - 2026-01-28

- Implement 16MB threaded buffer for audio streams to fix slow playback

## v1.93.8 - 2026-01-28

- Force helper scripts to run from temp dir to fix legacy update locks

## v1.93.7 - 2026-01-28

- Run helper in temp dir to avoid locking install dir

## v1.93.6 - 2026-01-28

- Note netifaces install

## v1.93.5 - 2026-01-28

- Reduce startup CPU spikes
- Update agents

## v1.93.4 - 2026-01-04

- Fix update helper args
- Refresh readme and ignore build artifacts
- Make release script rerunnable

## v1.93.3 - 2025-12-30

- Resolve bundled assets (ffmpeg, update_helper) in _internal dir for PyInstaller onedir builds

## v1.93.2 - 2025-12-30

- Handle unclosed token error in EPG import for truncated/malformed XML

## v1.93.1 - 2025-12-28

- Support manifest signing thumbprint for updates

## v1.93.0 - 2025-12-28

- Add updater and release pipeline

## v1.92 - 2025-12-22

- I updated the build so hopefully it will work for everyone

## v1.91 - 2025-12-20

- Fixes.

## v1.9 - 2025-12-19

- Enhance casting, proxy, and accessibility features

## v1.8 - 2025-12-13

- Refactor player controls and add external player support

## v1.751 - 2025-12-11

- Retune internal player buffering for faster live startup

## v1.75 - 2025-12-10

- Add unified casting support and update docs

## v1.7 - 2025-11-22

- Added some sensible defaults for buffering settings in the conf file.
- Add per-channel HTTP headers and Plex-style volume control

## v1.651 - 2025-11-12

- Improve Xtream live TS stream recovery on stalls

## v1.65 - 2025-11-12

- Improve VLC player recovery for Xtream .ts live streams

## v1.64 - 2025-11-12

- Better URL display

## v1.63 - 2025-11-03

- Add EPG host offset support for DST correction
- Remove EPG host offset handling and config

## v1.62 - 2025-10-28

- Delete main.spec

## v1.61 - 2025-10-28

- Add advanced buffering and HLS variant controls to built in player

## v1.6 - 2025-10-28

- Add built-in IPTV player with adaptive buffering, and install for players you don't have

## v1.5.4 - 2025-10-16

- Add EPG import locking and expand playlist sources in the iptvclient.conf example

## v1.5.3 - 2025-10-04

- Improve playlist EPG import concurrency and locking

## v1.5.2 - 2025-09-28

- Improve EPG matching and add requirements.txt

## v1.5.1 - 2025-09-25

- Improve headless support and playlist parsing, so loading playlists should be much faster

## v1.5.0.6 - 2025-09-18

- Improve EPG import robustness and plus 1  scoring
- New Easier to digest ReadMe

## v1.5.0.5 - 2025-09-18

- Improve EPG handling and player launch logic

## v1.5.0.4 - 2025-09-18

- Improve EPG import robustness and logging

## v1.5.0.3 - 2025-09-17

- EPG Changes
- EPG optamizations

## v1.5.0.2 - 2025-09-17

- Improve config handling and region detection logic

## v1.5.0.1 - 2025-09-16

- Improve tray icon restore logic and add PyInstaller spec

## v1.5.0 - 2025-09-15

- More BugFixes
- Create main.spec
- Optimize EPG XML parsing to reduce memory usage
- Experimental XtreamCode and StockerPortal support.

## v1.4.2.0.7 - 2025-08-17

- Update README
- Added some clarity
- Made ReadMe easier to read.
- Update README.md

## v1.4.2.0.6 - 2025-08-11

- Fixed what's on now display: It picks the right channel like next on does.

## v1.4.2.0.5 - 2025-08-11

- Press enter fixes.
- Media players are no longer invisible.

## v1.4.2.0.4 - 2025-08-11

- Fixed EPG

## v1.4.2.0.3 - 2025-08-08

- Improve EPG matching

## v1.4.2.0.2 - 2025-08-07

- Fixed certain networks EPG

## v1.4.2.0.1 - 2025-08-07

- Major EPG updates
- Update README with clearer usage and requirements
- Update README.md

## v1.4.2.0 - 2025-07-31

- Improve config file handling and fix playlist result

## v1.4.1 - 2025-07-31

- Fixed EPG matching.
- Many bugfixes

## v1.4 - 2025-07-25

- Legacy release; see the Forgejo mirror tag history for details.

## v1.3.4 - 2025-07-25

- I fixed some uncategorized channels bugs, and also made it so you can left click or press enter on the system trey icon.

## v1.3.3 - 2025-07-05

- .
- Some orca crashing fixes.
- More fixes.
- I have limited results to 50 to cut down on Orca crashing. SO far so good. Wish I could find another way.

## v1.3.2 - 2025-07-05

- I added a menu button for Linux users which shows all the menu items for them.
- Aded some more Linux media players, so it probably has your favorit player now.

## v2025.07.04 - 2025-07-04

- I updated the system trey so you can left click to open the app, and I split the program up for vibe coding purposes!
- Back to 1.3.1

## v1.3.1 - 2025-07-04

- I have made it so EPG only caches the current program for each channel, and it stores 24Hours of this info. Every 3 hours, your EPG and playlists are refreshed. You also have the option of disabling EPG if you are used to living without it.
- Went back to the 1.2.2 version, and I think I have fixed EPG issue things.
- Went back to 1.2.2. Apologies.
- This is a reRelease. I moved EPG to temp directory which is whiped when you restart the app. Every 3 hours, your EPG and playlists are refreshed."
- Just included minimize to trey in the config file in the repo
- Fixed the options menu showing the correct value from the conf file, the conf file is unchanged.

## v1.3 - 2025-06-25

- Update README.md
- My radios playlist changed url.
- Updated.

## v1.2.2 - 2025-06-15

- Improved EPG matching again.

## v1.2.1 - 2025-06-14

- Made it less wordy
- Fixed parts of the ReadMe, nothing major.
- I updated list view logic so there's less lag, and improved SM player support on windows
- Way better EPG matching, and lag fix for the list of channels when there's EPG to look up

## v1.2.0 - 2025-06-11

- Fixed the traceback on exit.
- Tries to detect running Linux distribution and makes menu bar work with Orca
- Fixed accessibility on some Linux distros
- Tried to improve EPG matching
- Added some more media players. Let me know if you have any suggestions, but I think that's good.
- Fixed some paths for media players on windows. If you need a player added, let me know.

## v1.1.0 - 2025-06-08

- Hopefully I fixed media player access on Linux, and arrowing on Linux should work better now.
- Hopefully fixed Linux menu bar issues, and the traceback on exit is also hopefully fixed.
- Fixed some media player paths, and added a few MacOS options. You should have options on there now if you run it.
- I have split the project into three files. I'm adding it to the repo let me know if there's any issues, eventually I will remove the one file version.
- Update README.md

## v1.0.0 - 2025-06-06

- New version!
- Removed one time open functions until I can get them working.
- Update iptvclient.py
- Added some radio and TV sources to a conf I included in the Repo
- Now pressing enter reliably plays the currently selected stream.
- Update README.md
- Update README.md!
- Update README.md wordings
- Update README.md with better install instructions.
- Fix keyboarding in the lists.
- New config file layout, and new EPG support!
- Update ~$README.md
- New EPG logic, tries to match to channel ID. If it works done, if it doesn't work try to match as before.
- Added new public sources for streams. You should be able to find something to watch for sure now.
- Added some logic so you're not waiting for the GUI while the playlists load. Some lag when the playlists are added. I don't think it can be help, but it's less time than the waiting you were doing before.
- I fixed up EPG up next logic, and channel display for some channels.
- Updated channel matching. You may have to remove your epg.db .
- Added ability to use Global search to find channels airing a show and tune to them.
- Sorry for the quick change. Now global search will return EPG from now into future, and you can press enter on a result to play it even from EPG, if you want to tune a channel for the future.
- Media player choice now saves to the conf file.

## release - 2025-05-21

- Initial commit
- First version!
