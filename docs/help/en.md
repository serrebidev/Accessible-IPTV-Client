<!--
Accessible IPTV Client user guide, English. This is the reference version.

Notes for translators:
- Copy this file to docs/help/<language code>.md (for example hu.md) and
  translate the text. The app shows the guide for its interface language and
  falls back to English when there is no file for that language.
- Keep every {#topic-id} exactly as it is. F1 help uses these ids to open the
  right section. Translate only the heading text in front of them.
- A section you have not translated yet can simply be left out: F1 on that
  part of the program then opens the English section instead.
- Menu names and button labels should match the wording of the translated
  program, so users can find what the guide describes.
- Lines that belong together can be wrapped freely. A blank line starts a new
  paragraph. Lines starting with "- " are list items.
-->

# Accessible IPTV Client User Guide {#user-guide}

Accessible IPTV Client plays live TV, radio and video on demand from IPTV providers. It is built for the keyboard and for screen readers such as NVDA, JAWS, Narrator and Orca, and it copes with very large playlists and programme guides.

This guide explains every part of the program. Press F1 anywhere in the program to open it at the section about what you are using at that moment.

## Using this guide {#using-help}

The guide window has four parts, in Tab order:

- Topics: the list of sections. Moving through it with the arrow keys moves the guide text to that section. Press Enter to go straight into the text.
- Guide text: the whole guide as one read-only document. Read it with the arrow keys or with your screen reader's say-all command, select and copy text as in any document.
- Find: type a word and press Enter to jump to the next place it appears.
- Close.

Keys in the guide window:

- Ctrl+F: go to the Find field.
- F3: find the next match. Shift+F3: find the previous match.
- F1: come back to this section.
- Escape: close the guide and return to where you were.

F1 is context-sensitive. Pressed on a menu item, in a dialog, in the built-in player or on a control in the main window, it opens the guide at the section about that item. Where no section has been written for something yet, the guide opens at its beginning. Help > User Guide always opens it at the beginning.

The guide is part of the program, so it works without an internet connection. It is shown in the program's interface language when a translation exists, and in English otherwise.

## Getting started {#getting-started}

1. Open File > Playlist Manager (Ctrl+M) and add your provider: an M3U playlist file or address, an Xtream Codes account, or a Stalker Portal account. Choose OK. The channels load in the background.
2. If your provider gives you a programme guide (EPG) address, add it in File > EPG Manager (Ctrl+E). Xtream Codes accounts can add it for you.
3. Import the guide with File > Import EPG to DB (Ctrl+I). This runs in the background and tells you when it has finished.
4. Choose a category, pick a channel and press Enter to play it.

Your playlists, guide sources and settings are kept between sessions, so this only has to be done once.

## The main window {#main-window}

The main window is where you browse and play channels. Tab moves through its controls in this order, and Shift+Tab goes back:

1. Playlist view: which playlist to browse.
2. Categories: the channel groups.
3. Search: filters the channel list.
4. Channels: the channels in the chosen category, or the search results.
5. Episode description: what is on the highlighted channel now.
6. Stream URL: the address of the highlighted channel, shown only when Options > Show Stream URL is on.

After the last control, Tab wraps round to the first one.

On Linux, the menus this guide describes are under the Menu button at the top of the window.

### Playlist view {#playlist-view}

When you have more than one playlist, the Playlist view list chooses what the categories and channels show: All playlists, or a single playlist. Your choice is remembered.

### Categories {#categories}

The category list holds the channel groups from your playlists. Its first rows are All Channels and, once you have added some, Favorites. Each row says how many channels it holds.

- Up and Down arrows move through the categories without changing the channel list, so you can listen to them first.
- Enter opens the highlighted category and moves to the channel list.
- Tab opens the highlighted category and moves to the Search field.
- Left and Right arrows collapse and expand a category that has sub-groups.

The Applications key or Shift+F10 on a category offers Hide and Choose Categories. A hidden category is left out of the category list, All Channels and searches; its favorite channels stay in Favorites. View > Choose Categories lists every category with a check box, so you can hide or show many at once. Live channels and video on demand each have their own list.

### Searching {#search}

Enter a channel name or part of it in Search and press Enter or Tab. Clear the field and press Enter to show the whole category again. To find a programme currently on air by title, press Ctrl+W and use the Filter field.

### The channel list {#channel-list}

The channel list shows the channels of the chosen category or search.

- Enter plays the highlighted channel.
- The Applications key, Shift+F10 or a right click opens the channel's menu: Play, Add to Favorites or Remove from Favorites, Record or Stop Recording, Schedule Recording, View EPG, and Catch-up for channels that have an archive.
- Ctrl+D adds the channel to Favorites or removes it. In the Favorites category, Delete removes it.
- Ctrl+Shift+R starts recording the channel, and pressed again stops it.
- Ctrl+G asks for a channel number and plays the matching channel. Ctrl+0 returns to the previous channel, and Ctrl+H opens Recently Watched.
- Ctrl+Shift+I announces the current channel, programme times, next programme and recording status without moving focus.

Favorite channels are marked "(Favorite)", and each row also names the programme on air now when the guide has it. When a search also found programmes, their rows name the programme and the channel it is on.

Ctrl+Page Down and Ctrl+Page Up play the next and previous channel of the list on screen. View > Sort Channels orders the list by playlist order, name or channel number, or puts the newest films and series first.

### Episode description and stream URL {#episode-description}

Tab from the channel list reaches the Episode description: the programme on air now on the highlighted channel, with its times and description, and what is on next. Shift+Tab goes straight back to the channel list. The text follows the highlighted channel.

When Options > Show Stream URL is on, the Stream URL field comes one Tab later. It shows the channel's address, which can help when reporting a problem. Most people leave it off.

## Favorites {#favorites}

Favorites keep the channels you watch most in one place. Press Ctrl+D on a channel, or use its menu, or View > Add to Favorites. Favorites appear in the Favorites category near the top of the category list, and View > Go to Favorites takes you there.

To remove a favorite, press Ctrl+D on it again, or press Delete in the Favorites category.

Favorites are stored by provider and channel, not by stream address, so they survive a playlist refresh. Nothing about your account is stored with them.

View > Recently Watched lists channels you have played. View > Previous Channel (Ctrl+0) switches back to the channel you watched before this one.

In Favourite Lists, Export Favourite List saves one ordered list without stream addresses or account credentials. On the other computer, choose Import Favourite List. Review the matches, choose a local channel for ambiguous entries, and enter a new list name. Unresolved entries keep their places and can be linked later.

## Video on demand {#video-on-demand}

View > Video on Demand (Movies && Series) switches the category list from live channels to your provider's films and series. Categories are named Movies or Series followed by the provider's category. Choosing a series lists its episodes in season and episode order. Press Enter to play a film or an episode.

View > Live TV && Catch-up switches back to live channels. The search field clears when you switch.

Video on demand works best with Xtream Codes accounts, which describe their catalogue properly. For plain M3U playlists the program recognizes films and series from their group names and episode numbering.

Player > Automatically Play the Next Episode is off by default. When enabled, a series episode that finishes normally opens a 10-second countdown before the next identified episode. Play Now starts immediately; Cancel or Escape stops the continuation. A manual stop or an early playback failure does not trigger it. Changing playback or the playlist cancels an outdated continuation; if no unambiguous next episode is available, playback ends.

Playback > Previous Episode (Ctrl+PageUp) and Next Episode (Ctrl+PageDown) switch manually within the current series. These shortcuts are configurable. The current media keeps playing during lookup; an unavailable or ambiguous episode leaves it unchanged. A newer playback or playlist request invalidates the lookup.

Continue Watching now has a Type choice for Video on Demand or Recordings. Local positions remain in a separate store. Checking a recording searches only the configured recording folders in the background and requires its exact path and file signature. Missing or replaced files are not played. Removing or clearing positions affects only the selected type.

All Movies and Series, at the top of the category list, holds the whole catalogue, so a search there covers every category. Ctrl+D adds a film or series to Favorites, which then appears as a category. The Applications key on a title also offers Download, which saves the film or episode with your recordings, and Details, which reads the plot, cast, genre and rating when the provider has them.

## Playlist Manager {#playlist-manager}

File > Playlist Manager (Ctrl+M) lists your playlist sources. It opens with the list focused.

- Add File: an M3U or M3U8 playlist on your computer.
- Add URL: the internet address of an M3U playlist.
- Add Xtream Codes: an Xtream Codes account.
- Add Stalker Portal: a Stalker (MAG) portal account.

On a source in the list, the Applications key or Shift+F10 opens its menu: Copy URL, Rename (F2) and Delete (Del). A name you give a source is only a label; it does not change the source.

Refresh (F5) on the same menu downloads that playlist again and reloads the channels, and says when it is done. A new playlist has to be saved with OK first. Playlists are also refreshed each time the program starts and every three hours. Only the highlighted playlist is refreshed; the others keep their channels. To refresh every playlist, press Ctrl+A in the list first.

Choose OK to keep your changes, or Cancel to forget them. The channels reload after OK.

Edit (Ctrl+E) on the same menu changes a source's address or an account's details. An edited account keeps its favorites and hidden categories.

### Xtream Codes accounts {#xtream-codes}

An Xtream Codes account needs the server address, your user name and your password, which your provider gives you. The name is your own label for the account. Leave "Automatically add XMLTV URL" checked to add the provider's programme guide to the EPG Manager at the same time.

Xtream Codes accounts also give you video on demand, catch-up where the provider offers it, and the account status under File > Account Info.

### Stalker Portal accounts {#stalker-portal}

A Stalker Portal account needs the portal address and the MAC address your provider registered for you. Some portals also want a user name and password. "Randomise MAC" makes up a new MAC address, which is only useful when the provider asks you to choose one. "Attempt to add provider XMLTV" adds the portal's programme guide when it has one.

## Programme guide (EPG) {#epg}

The programme guide, or EPG, tells you what is on each channel now and later. It comes from XMLTV guide files that your provider or another source publishes. The program imports them into a local database, then uses it for the episode description, What's on Now, View EPG, catch-up lists and searches.

View > Assign Programme Guide lets you choose the guide channel for the selected live channel. Search by name or guide ID, select an entry and press OK. Use Automatic Matching removes the override. The choice is saved separately for each playlist or provider and applies to programme labels, guide views, searches and scheduled recordings. If the chosen guide ID disappears after an import, the programme stays unavailable until you correct the choice or restore automatic matching.

### EPG Manager {#epg-manager}

File > EPG Manager (Ctrl+E) lists your guide sources.

- Add File: an XMLTV file on your computer (.xml or .xml.gz).
- Add URL: the internet address of an XMLTV guide.

Also use the guide each playlist links to: many playlists name their own guide in their first line. While this is checked, as it is by default, those guides are imported along with the sources above, and a guide you already added is not imported twice.

The Applications key or Shift+F10 on a source opens its menu: Copy URL, Rename (F2) and Delete (Del). Choose OK to keep your changes.

Edit (Ctrl+E) changes a guide's address. If a guide's times are wrong by a fixed amount, Options > Guide Time Shift moves them earlier or later by the minutes you enter, then imports the guides again.

### Importing the guide {#import-epg}

File > Import EPG to DB (Ctrl+I) downloads every guide source and loads it into the guide database. It runs in the background, so you can keep watching and browsing, and a message tells you when it has finished. Large guides can take several minutes.

The guide is also refreshed automatically from time to time, silently. Channels are matched to the guide by their guide ID and their names, including the usual country and quality variations in channel names.

If an imported guide does not show up for a channel, check that the source covers that channel, then import again. The import writes a detailed log; see Troubleshooting.

### What's on Now {#whats-on-now}

In Programme Guide by Time, enter a local date and time, choose all channels, favourites or a named list, then select Show Programmes. Each row gives the channel, title, start and end. Select a programme to schedule a recording or set a reminder.

File > What's on Now (Ctrl+W) lists every programme on air right now across all channels, as "programme - channel".

- Typing letters jumps to the first programme that starts with them.
- Tab moves to the Filter field; type there to narrow the list to matching programmes or channels.
- Enter or the Play button plays the channel.
- Schedule Recording, or the programme's menu, schedules a recording of it.
- Escape closes the window.

In Programme Guide by Time, select a row and choose Programme Details to read the description, episode title and number supplied by the guide. Escape returns to the selected row.

### Channel guide (View EPG) {#channel-epg}

View EPG, on a channel's menu, lists that channel's programmes from the one on air now to as far as the guide goes. The programme on air now comes first.

- Tab moves between the list and the description of the highlighted programme.
- The Applications key or Shift+F10 on a programme offers Schedule Recording.
- Escape closes the window.

A programme reminder offers Remind Again in 5 Minutes and, before the start, Remind at Programme Start. Postponement is saved and survives restart; it must remain before the programme ends. Close dismisses the alert. The application must remain open, and these reminders do not wake the computer.

Export to Calendar on a programme’s context menu, or a selected reminder, saves an .ics file for import into a calendar. It includes title, channel and UTC start/end times, so the calendar can display its own local time. It does not create a recording, start playback or schedule a computer wake.

In Programme Reminders, choose **Review Guide Changes** to compare the original and revised times on the same channel. Select a change and confirm it to keep your usual lead time. For a postponed alert you can keep its offset from the new start or return to the usual lead time. Enable the notification checkbox to hear about changes after guide updates.

## Catch-up {#catch-up}

Channels that keep an archive let you watch programmes that have already been broadcast. Such channels have Catch-up on their menu in the channel list. It opens the catch-up window for the channel, listing its past programmes with their dates and times.

- Up and Down arrows move through the programmes.
- Enter plays the highlighted programme.
- The Applications key or Shift+F10 opens its menu: Open, to play it, and Download, to save it as a file.
- Tab moves to the programme's description and back.
- Escape closes the window.

When you close the built-in player after watching a catch-up programme, you return to the catch-up list at the same programme.

How far back you can go depends on your provider, usually a few days.

### Catch-up downloads {#catch-up-downloads}

Download saves a catch-up programme into your download folder (see Recordings), named after the channel and when the programme aired. Each download has its own window with its progress, time elapsed, time remaining and the size so far, all in one read-only field.

- Escape, or closing the window, hides it; the download continues.
- View > Show Downloads (Ctrl+Shift+D) brings the download windows back.
- Cancel stops the download after asking you to confirm. A canceled download cannot be resumed.

If a download fails, the window says why, and tries again automatically a few times when the problem may be temporary. Many providers allow only one stream at a time, so stop other playback from the same account if a download is refused.

## Built-in player {#built-in-player}

The built-in player plays channels inside the program. It opens when you play a channel, unless Options > Show Player on Enter is off, in which case playback starts without showing the window.

The built-in player plays through VLC, so VLC must be installed on your computer; the program does not include VLC itself. If VLC is missing, playing a channel tells you so instead of failing silently: install VLC 3.0 or later and try again.

Its controls, in Tab order: Pause or Play, Stop, Record, Cast, Full Screen, the Volume slider and Choose Audio Track.

Keys in the player:

- Space: presses the focused button, so on Pause it pauses and resumes.
- Ctrl+P: play or pause.
- Ctrl+S: stop.
- Ctrl+R: record what you are watching, and stop that recording.
- Up and Down arrows: volume in 2% steps. Ctrl+Up and Ctrl+Down: 5% steps.
- A: next audio track.
- S: next subtitle track, including Off. Playback > Subtitles lets you choose a track or load an external subtitle file.
- Shift+S: speak subtitles on or off.
- C: read the current subtitle, or the last one shown.
- Page Up and Page Down: go back through the subtitles already shown, and forward again to the latest one.
- I: announce the current channel, programme times, next programme and recording status.
- D: choose the audio output device.
- Ctrl+C: cast to a device.
- F11: full screen on or off. Escape leaves full screen.
- Ctrl+W: hide the player window; playback continues.
- Ctrl+Q: close the player and stop playback.

The same commands are on the player's Playback menu. The player reconnects on its own when a live stream drops, and keeps the audio track you chose.

Mute / Unmute silences the built-in player without pausing playback or recording. The default shortcut is Ctrl+Shift+M in the main window and M in the player; both can be changed in Keyboard Shortcuts. Muting survives channel changes and reconnects. Player > Remember Volume for Each Channel is optional and off by default: it recalls your chosen volume separately for each playlist or provider. Channels without a saved value use the ordinary player volume. Neither feature changes screen-reader volume.

In the built-in player's Playback menu, Add Named Bookmark saves the current position in on-demand media or a local recording. Seeking and a known duration are required. Named Bookmarks lists the current item's bookmarks: Enter or Go to Bookmark jumps to a position; Rename and Delete manage the selected entry. Names must be unique within that item. Up to 1000 bookmarks can be saved in total. These bookmarks are separate from the automatic resume position.

With the local live buffer active, Playback > Save Recent Broadcast saves the last seconds or minutes as a new MPEG-TS file. Choose the duration and a filename. Only complete local segments are used, so the excerpt may start slightly earlier. Cancel stops the export and keeps existing files.

N and P play the next and previous channel of the list in the main window. Shift+I opens Stream Information, with the picture size, the video and audio formats and the buffer. On the Playback menu, Audio Delay corrects sound that is ahead of or behind the picture in the current stream, and Picture Shape changes a stretched or squeezed picture until you close the player.

### Audio tracks {#audio-tracks}

Channels can carry several audio tracks, such as other languages or audio description. Press A to move to the next track, use Playback > Audio Track, or Tab to Choose Audio Track, which always names the track that is playing.

A track you choose is remembered for that channel and comes back next time. See Preferred audio track for choosing tracks automatically.

### Subtitle speech {#subtitle-speech}

During playback of a local MKV recording, choose **Playback > Read Embedded Subtitle Track** and select the language and track you want. With **Speak Subtitles** on, the player reads the selected text in time with the recording. You can also review the current or previous cue. Image-based subtitles are identified in the list. Choosing another subtitle source or stopping playback ends reading of this track.

Subtitle text appears in the video when the stream provides it. Playback > Load Subtitle File accepts an external subtitle file. Turn on Playback > Speak Subtitles (Shift+S) and the selected voice reads each subtitle of a loaded SRT, ASS, SSA or WebVTT file as it appears, also while the player window is hidden. The current subtitle is also shown as text at the end of the player controls. The built-in player cannot read subtitles embedded in live streams aloud.

Playback > Read Current Subtitle (C) reads the subtitle on screen, or the last one shown when none is on screen. Playback > Previous Subtitle (Page Up) and Next Subtitle (Page Down) move through the subtitles already shown, so you can hear a line you missed again. They never read ahead of playback, and they work whether Speak Subtitles is on or off. On Windows, Options > Subtitle Speech > Application voice speed adjusts the application voice from -10 to 10 (0 is normal); it does not change playback speed or screen-reader settings.

Playback > Subtitle Timing (Ctrl+Shift+T) adjusts subtitle delay by up to ten minutes in either direction, in milliseconds. The control steps by 500 ms; a positive value delays both display and built-in file-subtitle speech. Reset Timing sets zero; Cancel preserves the previous value. New media resets the adjustment; this does not change media or screen-reader speed.

During local recording playback, choose **Find Text in Recording Subtitles** in the Playback menu. Load a text subtitle file or select an embedded text track, enter a word or phrase, choose a result and press Enter to jump there. **Recording Playback Speed** changes the recording’s speed from 0.75× to 2×. Choose **Normal speed** to return to 1×.

In Playback, **Save Subtitle Transcript** exports the loaded text track with time stamps. In subtitle search results, select one or more rows and choose **Save Selected Subtitles**. To jump to a time, select just one row and press Enter.

### Audio output device {#audio-output-device}

Playback > Audio Output Device (D) chooses the speakers or headphones the player uses, for example to keep TV sound away from your screen reader. System default follows the Windows default device. The choice is remembered.

### Equalizer {#equalizer}

In the player window, open Playback > Equalizer to shape the built-in player's sound. Tab through the controls: an Enable equalizer switch, a Preset choice (Flat, Bass boost, Treble boost, Vocal clarity, Classical, Rock, Pop, Dance, Soft and Headphones), a Preamp slider, and ten band sliders from 60 Hz to 16 kHz. Arrow keys adjust the focused slider by one decibel, from -20 to +20, and each slider announces its band and value. Changes preview live while you listen; choosing a preset switches the equalizer on, and moving a slider turns the preset into Custom. Reset returns every slider to zero. OK saves your settings; Cancel, or Escape, restores the settings the dialog opened with. Your settings are remembered between sessions and apply to every channel the built-in player plays. External players keep their own sound settings, so the equalizer does not change what they play.

### Controlling the player from the main window {#player-from-main-window}

The Player menu in the main window works on the built-in player without switching to it:

- Show Built-in Player: Ctrl+Shift+J.
- Play/Pause: Ctrl+Shift+P.
- Stop: Ctrl+Shift+S.
- Cast / Connect: Ctrl+Shift+C.
- Ctrl+Up and Ctrl+Down change the volume.

## Media player {#media-player}

Options > Media Player to Use chooses what plays your channels: the Built-in Player, or an external player such as VLC, MPC, MPC-BE, MPV, PotPlayer, Kodi or SMPlayer. Custom Player lets you choose any other program by its file.

Recording, catch-up downloads and casting work the same whichever player you choose. The audio track features and the player keys described in this guide belong to the built-in player.

## Preferred audio track {#preferred-audio-track}

Options > Preferred Audio Track makes the built-in player choose an audio track by itself.

- "Prefer an audio description track when the channel has one" picks audio description wherever it is offered. It recognizes the names providers actually use in several languages, such as audio description, AD, Audiodeskription and Hörfilm, and the flag broadcasters put on such tracks.
- The text field takes track names or languages, most wanted first, separated by commas, for example: audio description, English. Leave it empty to keep whatever track a channel starts on.

A track you pick by hand in the player is remembered for that channel and takes priority over these rules the next time you watch it. The last track you picked anywhere is used for channels you have never chosen one for.

Recordings follow the same choice. An audio-only recording keeps the one track you would hear, and a video recording keeps every track with that one marked as the default.

## Recordings {#recordings}

In the Recording Library, select one or more recordings and choose **Add to Playback Queue**. Open **Recording Playback Queue** to review the order. Use Ctrl+Up or Ctrl+Down to move a recording, or Delete to remove it. **Play Queue** plays each recording from the beginning. Stop in the player cancels automatic advancement. **Stop after Current Recording** lets the current file finish. If a file is missing, changed or still recording, the queue pauses at that item. When a recording contains chapters, **Playback > Recording Chapters** lists their names and start times. Select a chapter and press Enter to jump to it.

In the Recording Library, select a file and open Recording Problem Times. Select a problem and press Enter to start the built-in player at that point. Estimated positions are marked. This action requires a matching recording log.

The program can record any channel to a file while you watch something else, or with nothing playing at all.

- Recordings > Start Recording (Ctrl+Shift+R) records the highlighted channel. Pressed again, it stops.
- Record on a channel's menu does the same, and Record in the built-in player (Ctrl+R) records what you are watching.
- Recordings > Stop Recording stops the highlighted channel's recording, and Stop All Recordings stops them all.
- Recordings > Open Recordings Folder opens the folder the files are saved in.
- Recordings > Set Download Folder chooses that folder. Catch-up downloads go there too.
- Every recording writes a log file into the logs folder inside the recordings folder. If a recording ends with a warning or error, its message includes a summary of any warning, error and fatal-error lines found in the log. Open the log for the details. The log ends with a summary: how long the recording was meant to be, how long it turned out, and every warning and error grouped by kind, with the times they happened.

Recording what you are watching in the built-in player uses the same connection to the provider, so it works even with accounts that allow only one stream at a time.

When you stop a recording or close the app, it gives the recording file time to finish writing. The time allowed depends on the file and recording format.

Recordings > Recording Space Monitor checks free space every five seconds while recording. Warning is enabled by default below 1024 MiB. Automatic stopping is off by default; enable it and choose a stop threshold, initially 256 MiB, to request graceful file closure before the drive fills up. The warning threshold must not be lower than the stop threshold. Recordings on the same drive share one warning; if stopping is enabled, all affected recordings are stopped. The check cannot reserve space or guarantee file closure on a full or disconnected drive.

Recordings > Recording Library lists finished files from up to 20 folders, including the current recording folder. Add Folder adds an existing folder; it does not change where new recordings are saved. Remove Folder from Library leaves its files untouched. The current recording folder cannot be removed.

Search by title, channel or date. Play / Resume opens the selected file and offers its saved position when available. Duration and completion status appear when known; older files may show Unknown. Active recordings and files currently playing in the built-in player are excluded. Rename Title changes only the displayed title, preserving the filename, resume position and bookmarks. Refresh updates the list.

Move to Recording Trash moves a file into the application's trash within its recording folder; this does not free disk space. Show Deleted Recordings lists these files. Restore Recording returns a file to its original folder without overwriting an existing file. Delete Recording File in this view permanently deletes it after confirmation. Removing an entry from Scheduled Recordings does not delete the media file.

All Recording Folders combines the configured folders. Filter by status and sort by date, title, duration or file size; Descending reverses the order. Ctrl+A selects all visible rows. Selected count and total size are shown. Trash, permanent deletion and restore support multiple selections; playback and title renaming require one. Disk scans and filtering run in the background; closing the window does not cancel a confirmed file action.

Recording Library > Export List to CSV exports the currently filtered and sorted list with title, channel, date, duration, status and size. It excludes file paths and stream URLs; spreadsheet formula prefixes in text are protected. The library remembers its folder, search, status filter, sort and direction when closed. Deleted Recordings is always off on reopening. Exports run only when requested, without rescanning media.

In the queue editor, **Save Queue** stores the remaining recordings in order under a name. **Load Saved Queue** restores the list and checks each file when its turn comes. Use **Delete Saved Queue** to remove a saved list. **Recording Notifications** in the Recordings menu lets you show a dialog, hear a short announcement, or use Notification History for successful starts and finishes. To save an excerpt, add a named bookmark inside a local recording and choose **Playback > Save Recording Excerpt**. Pick the start and end from bookmarks or file boundaries. The app writes video and audio to a new MKV in the background.

### Recording format {#recording-formats}

Recordings > Recording Format chooses how recordings are saved:

- Provider quality (copy, MKV): the stream exactly as broadcast, with every audio and subtitle track. Keeps everything the provider sends.
- MP4 (original video, AAC audio) copies the video and encodes all audio tracks as AAC at a target of 192 kbit/s. Subtitles and teletext are omitted. MKA copies all audio tracks in their original encoding.
- x264 re-encode (MKV or MP4): a smaller re-encoded file. Uses much more processor time.
- Audio only (MP3 V0, FLAC, WAV, AAC M4A or Opus): the sound only, useful for radio.

### Scheduled recordings {#scheduled-recordings}

In Scheduled Recordings, **Review Guide Changes** compares upcoming guide bookings with the current guide for the same channel, within six hours of the original start. It shows the old and new times and the padding. Check the programme and any conflicts before confirming. Manual and clock-based recurring recordings keep their own times. For a notice after a successful guide update, enable **Notify me of recording time changes after guide updates**. **Find Another Airing** also offers the same time on another source. When an account has a recording limit, the result shows the number of connections needed and that limit.

In Scheduled Recordings, open a pending recurring recording’s context menu and choose Skip This Occurrence. The confirmation gives the next recording time. For a missed, failed or partial recording, Recover from Channel Archive downloads a separate copy if the programme is still available and the recording connection limit allows it.

To record a programme in the future, choose Schedule Recording on a programme in View EPG, What's on Now or a programme row in the search results. Schedule Recording on a channel opens its guide so you can choose the programme first.

Recordings > Scheduled Recordings lists every scheduled, running and finished recording with its time, title, channel, status and format.

- The Applications key or Shift+F10 on a recording opens its menu: Refresh, Cancel and Delete.
- The programme menus in View EPG and What's on Now offer Record Daily, Record Weekly and Record Series beside Schedule Recording. While the app is running, a series rule finds future programmes with the same title on that channel. An episode already scheduled, being recorded or successfully recorded is not scheduled again; its episode number, episode title or description identifies repeats.
- More than one recording can be selected; Ctrl+A selects every row.
- Delete or Numpad Delete asks for confirmation, then removes the selected recordings. If any selected recordings are still in progress, the program stops them first.
- Escape closes the window.

Scheduled recordings start by themselves while the program is running, even when it is minimized to the system tray. The window refreshes by itself when you open it and whenever a recording starts, finishes or is cancelled, so the Refresh command is rarely needed.

Recordings > Recording Connection Limits sets the connections available to recordings for each provider account: 1–64, or 0 for no additional limit. Allow for playback and other devices; this setting does not discover the provider's actual limit. Scheduling checks the peak number of simultaneous recording connections for the same known account. Exceeding its budget requires confirmation; without a known budget, overlapping schedules receive the usual warning. A new recording is refused when its budget is full; existing recordings continue. A recording using the player's local buffer does not count as another provider connection. Existing single-stream protections still apply.

The program asks before it closes while any scheduled recordings are still waiting to start, because they can only start while the program is running. If you close it anyway, the waiting recordings will not start.

A nonempty file alone is not proof of a successful recording. Interrupted captures are marked Partial and their available files are kept; an intentional stop is marked Stopped by user. Failed, missed or partial episodes can be scheduled from a later airing, without retrying the same airing repeatedly. Schedule refresh preserves multiple selections, and confirmation states how many entries a partial selection will remove.

If saving a cancellation, deletion or repeat-rule change fails, the previous schedule is kept and an error is shown. An unreadable schedule is preserved in a separate backup before new schedules can be saved. If that backup also fails, schedule changes are blocked to protect the original file; check disk space and permissions before restarting.

On Windows, Recordings > Prevent Automatic Sleep While Recording is enabled by default. It requests that Windows remain awake during recordings; it does not keep the display on or prevent sleep initiated by the user, such as closing a laptop lid.

Wake for Scheduled Recordings (Windows) is off by default. When enabled, it requests a wake timer 60 seconds before the next recording's start, including schedule padding. The application must stay open, and Windows power settings and hardware must support wake timers. This cannot start a shut-down computer. Changing or cancelling the schedule updates the timer; exiting removes it.

Recording Conflicts in Scheduled Recordings lists overlaps for one selected entry, including padding. Details include the channel, configured account alias and actual recording window. Edit Times opens the existing timing editor. A conflict confirmation also offers these details and Schedule Anyway. Known account budgets restrict the comparison to that account; unknown budgets show time overlaps without claiming a provider limit.

Choose repeat weekdays in Schedule by Time, or use Scheduled Recordings > Repeat on Weekdays on one pending recording that is not a series rule. Clear every day for a single recording. In Schedule by Time, the first start must fall on a selected day. Later occurrences keep local programme times, including overnight windows and padding; nonexistent clock-change windows are skipped. Keep the application open. Existing recording connection limits still apply.

Choose Find Another Airing from a pending recording’s context menu or from Recording Conflicts. The app searches the next 14 days. A matching episode number identifies the same episode. A title match alone is shown as a possible repeat. Review the time and any conflicts before confirming. Moving one occurrence preserves the rest of the schedule.

In Scheduled Recordings, open an item’s context menu and choose **Pause Recording Rule**. The first and last dates are both included. Recording resumes with the next eligible broadcast. Reopen the rule to remove the pause. To export several upcoming bookings, select them and choose **Export Selected Recordings to Calendar**. The single .ics file includes the recording margins. On normal exit, the app asks before stopping an active recording and finishes writing the files before closing. Before confirming, you can review the first skipped recording and the first one after the pause, when their times are known.

In Scheduled Recordings, press Ctrl+F to filter by title or channel. Use the view selector to show the next seven days, failures and partial recordings, or paused rules. To see everything again, clear the search and choose All.

### Schedule padding {#schedule-padding}

Programmes rarely start and end exactly on time. Recordings > Schedule Padding sets how many minutes before a programme a scheduled recording starts, and how many minutes after it ends it keeps recording. Manual recordings are not affected. Catch-up downloads use the same minutes: the archive window requested from the provider is widened by them whenever the provider can serve it, and the download is retried when the file arrives shorter than the programme.

In Scheduled Recordings, open the context menu for a pending entry and choose Padding for This Recording. The original programme times are retained. For a recurring recording, select Apply to future occurrences too to change later recordings as well.

### Shutting down after recordings {#shutdown-after-recordings}

Recordings > Shut Down the Computer When Recordings Finish turns the computer off once every running and scheduled recording is done, which is useful for a late-night recording.

It never fires while something is still recording or waiting in the schedule. When the time comes, a window counts down 60 seconds; Cancel Shutdown is focused, so pressing Enter or Escape stops it, and Shut Down Now does not wait. The option turns itself off once it has been used or canceled.

## Casting {#casting}

Casting sends a channel to a TV or speaker on your network: Chromecast and other Google Cast devices, AirPlay speakers, DLNA and UPnP renderers, Sonos speakers, Roku players and Kodi.

File > Cast To searches your network and lists the devices it finds, each followed by its type. Choose a device and Connect. Once connected, playing a channel sends it to the device. Speakers, such as AirPlay and Sonos, play the channel's sound. Choose Cast To again to disconnect.

The Cast button in the built-in player, Player > Cast / Connect (Ctrl+Shift+C) and Ctrl+C in the player do the same.

Casting needs your computer and the device on the same network.

## Account Info {#account-info}

File > Account Info (Ctrl+Shift+A) shows the status of your Xtream Codes and Stalker Portal accounts: whether the account is active, its expiry date and the days remaining, whether it is a trial, and how many connections it allows and has open. Accounts found in playlist addresses are listed too.

Choose an account in the list; its details appear in the read-only field below. Refresh asks the provider again, and Copy Details puts the details on the clipboard. Passwords are never shown.

## Options {#options}

The Options menu holds the program's settings. Each one is saved as soon as you change it.

- Media Player to Use: see Media player.
- Preferred Audio Track: see Preferred audio track.
- Language: see Language.
- Minimize to System Tray: see System tray.
- Show Player on Enter: when on, playing a channel shows the built-in player window. When off, playback starts and focus stays in the channel list.
- Show Stream URL: adds the Stream URL field after the episode description in the main window.
- Auto-check for Updates: see Updates.
- Automatic Announcements: choose None, Errors only, Important events or Detailed status for automatic player and channel feedback. The same menu switches three kinds of announcements on or off separately: Playback, Subtitles and Guide.
- Keyboard Shortcuts: change a command's key combination. Conflicting shortcuts are rejected; restart the program after saving.
- Export Settings and Import Settings: save or restore an encrypted backup of playlists, guide sources, favorites and preferences. Keep the backup password; you need it to restore provider credentials. Import first explains and saves a verified encrypted recovery copy of your current settings under a new password you create, then asks for the existing password of the backup being imported; cancelling leaves your settings unchanged.
- Playback and Refresh Settings: the player's buffer, the highest stream quality, how often playlists (every three hours by default) and the programme guide are refreshed, and whether the last watched channel plays when the program starts.

### Language {#language}

Options > Language chooses the language of the program. Automatic follows your Windows or desktop language and uses English when there is no translation for it. The change applies completely after restarting the program.

The program is available in English, Spanish, Arabic, Brazilian Portuguese, French, German, Russian, Turkish, Italian, Polish, Hindi, Simplified Chinese, Japanese, Hungarian and Ukrainian. Corrections and new languages are welcome; see Getting help.

### System tray {#system-tray}

When Options > Minimize to System Tray is on, closing or minimizing the main window hides it in the notification area instead of exiting, so scheduled recordings keep running. Activate the tray icon to bring the window back. Its menu also has Restore, Player Controls, Stop Recording(s) while something is recording, and Exit. Exit uses the same confirmation as closing the window: every waiting recording is named with its scheduled local time, so you can cancel the exit rather than accidentally skipping it.

To quit the program completely, use File > Exit (Ctrl+Q).

## Updates {#updates}

On Windows the program can update itself. Help > Check for Updates looks for a new version now, and Options > Auto-check for Updates checks in the background from time to time.

When an update is available, you are told what is new and asked whether to install it. The download is checked before anything is installed. From then on one update window stays on screen for the whole update: it says what is happening at each step, offers Cancel while the download is running, stays up while the program closes and the update is installed, and tells you when the new version has started. Your settings, favorites and recordings are kept.

On Linux, install the new package over the old one instead.

Help > What's New lists the changes in every version, newest first. The section headings are always in your language. The notes for the three most recent versions are shown in your language once they have been translated, which can happen a little after a release; until then, and for older versions, they are in English.

## Troubleshooting {#troubleshooting}

- Help > Open Logs Folder opens the folder with the program's log files, including the log of guide imports and one log per recording.
- Help > Copy Log and Debug Information copies a report with the program's version, your system and recent log lines to the clipboard, ready to paste into a bug report. It contains your stream addresses, which can include your provider login, so check it before sharing it publicly.

Common problems:

- A channel does not play: many providers allow only one stream per account at a time. Stop other playback, recordings or downloads from the same account and try again.
- A channel has no guide: check that one of your EPG sources covers it, and import the guide again.
- Playback stutters: the built-in player adjusts its buffer by itself. You can raise internal_player_buffer_seconds and internal_player_max_buffer_seconds in iptvclient.conf for a more patient buffer.
- Catch-up says the programme is not available: it is probably older than your provider's archive.

## Keyboard shortcuts {#keyboard-shortcuts}

Anywhere:

- F1: help about what you are using.

Main window:

- Ctrl+M: Playlist Manager.
- Ctrl+E: EPG Manager.
- Ctrl+I: Import EPG to DB.
- Ctrl+W: What's on Now.
- Ctrl+Shift+A: Account Info.
- Ctrl+D: add the selected channel to Favorites, or remove it.
- Delete: remove the selected channel from Favorites, in the Favorites category.
- Ctrl+Shift+R: start or stop recording the selected channel.
- Ctrl+Shift+D: show the catch-up download windows.
- Ctrl+Shift+J: show the built-in player.
- Ctrl+0: return to the previous channel. Ctrl+H: choose a recently watched channel. Ctrl+G: enter a channel number.
- Ctrl+Page Down and Ctrl+Page Up: next and previous channel in the list.
- Ctrl+Shift+I: announce what is playing now and next, including recording status.
- Ctrl+Shift+P: play or pause the built-in player.
- Ctrl+Shift+S: stop the built-in player.
- Ctrl+Shift+C: cast or connect.
- Ctrl+Up and Ctrl+Down: built-in player volume.
- Enter: play the selected channel.
- Applications key or Shift+F10: the channel's menu.
- Ctrl+Q: exit.

Built-in player:

- Space: press the focused button, such as Pause.
- Ctrl+P: play or pause.
- Ctrl+S: stop.
- Ctrl+R: record.
- S: cycle subtitle tracks. I: announce what is playing. Shift+S: speak subtitles. C: read the current subtitle. Page Up and Page Down: earlier and later subtitles.
- N and P: next and previous channel. Shift+I: stream information.
- Up and Down: volume in 2% steps; with Ctrl, 5% steps.
- A: next audio track.
- D: audio output device.
- Ctrl+C: cast.
- F11: full screen; Escape leaves full screen.
- Ctrl+W: hide the player.
- Ctrl+Q: close the player.

Lists of sources in the Playlist Manager and EPG Manager:

- F2: rename.
- Delete: delete.
- Ctrl+E: edit.

## Getting help {#support}

Questions, bug reports and release news:

- The SerrebiProjects Telegram group: https://t.me/SerrebiProjects
- Bug reports and suggestions on GitHub: https://github.com/serrebidev/Accessible-IPTV-Client/issues

Help > About shows the version you are running and links to both. When you report a problem, Help > Copy Log and Debug Information gives the details needed to track it down. Help > Report an issue on GitHub asks for a title and a description, then opens the GitHub new issue page with both filled in and your version added; sign in and press Create.

If the browser cannot open an issue report, choose **Try Again** or **Copy Report** to keep the title and description.

## Personal tools {#personal-tools}

In a named favourite list, select an unavailable channel and choose Relink Missing Channel. Search for its replacement and confirm your choice. The entry keeps its position in the list.

Keep the application open for recording schedules, reminders and saved-search alerts. Reminders and search alerts do not wake a sleeping computer. Scheduled recordings can request a wake timer on Windows when the option described under Scheduled recordings is enabled.

- Recordings > Schedule by Time schedules the selected channel without a guide. Enter local dates as YYYY-MM-DD HH:MM. Clock-change ambiguities require a choice. Scheduled Recordings > Edit Times changes one pending recording or the end of a running one. Connection conflicts require confirmation as described under Scheduled recordings; duration is limited to seven days.
- During on-demand playback, Ctrl+Left/Right seeks 10 seconds, Ctrl+Shift+Left/Right 60 seconds, Ctrl+T opens Go to Time, and T announces elapsed, total and remaining time. Shortcuts are configurable. Seeking requires a seekable stream with known duration; live playback is unchanged.
- View > Favourite Lists manages up to 50 named lists of 2000 channels each, separate from the original favourites. Select a channel before opening the dialog to add it. Move Up/Down or Ctrl+Up/Down changes order. Missing channels remain listed and cannot play until available again.
- View > Saved Programme Searches stores up to 30 title or description searches. Choose all channels, the selected channel or a snapshot of a named favourite list. Searches run after guide imports and every 15 minutes over the next 14 days. Each search shows up to 500 matches; narrow truncated searches. New matches are announced according to announcement settings. Results can create reminders or recordings.
- Export Settings now encrypts recording schedules, reminders and search history as well as settings. Media files are not included. Import previews replacement counts and closes the app; reopen it to finish. Finish recordings and downloads first. Past or previously running recordings do not restart. Older backups replace only settings, keeping local schedules and reminders. Before importing, a verified encrypted recovery copy of your current settings is saved under its own new password; only then do you choose the backup and enter its existing password. Empty or mismatched passwords can be corrected and retried, or cancelled without changing your settings.

View > Notification History retains the latest 200 queued notifications for the current session. Select an entry to read its Details; Refresh updates the list, and Copy Details copies the selected text. Obvious credentials in URLs and credential lines are masked in this history and its copied text. This is not a guarantee that arbitrary messages contain no private information. Clear History asks for confirmation. The history is discarded when the application closes; existing log files are unchanged.

Reminder writes, saved-search history writes and backup encryption/file operations run in the background. Failed writes retain the previously saved data. Invalid reminder or recording-status entries are skipped only after preserving the original file; if preservation fails, writes are blocked. Recording metadata has a bounded read/write size limit; an oversized replacement never overwrites the previous index.
