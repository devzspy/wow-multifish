# WoW MultiFish

Say a keyword, send a keystroke to World of Warcraft: Forever. That's it.

This is a small Windows tray app for players who already use a one-button
fishing addon (like *Forever Fishing*) and want to trigger that same key by
voice instead of by hand - handy if your hands are busy (dishes, a
controller, whatever) but you can still hear and react to the game.

**What this is not:** an auto-fishing bot. It doesn't detect the bobber
splash for you, and it doesn't cast or reel on its own. You still have to
listen for the splash and say the keyword yourself, the same way you'd
press a key yourself with a normal fishing addon - this app just swaps the
input method from "press a key" to "say a word."

## How it works

1. You pick which window is your WoW Forever client.
2. You pick a keyword (default: `fish`).
3. You press the same key your fishing addon already uses as its Fishing
   Key (default: Space).
4. Whenever you say the keyword *while WoW Forever is the focused window*,
   the app sends that key press to the game - exactly as if you'd pressed
   it yourself. You'll hear a short confirmation beep every time the
   keyword is recognized, regardless of what happens in-game next - so if
   you miss a fish, the beep tells you whether it's worth adjusting your
   keyword/mic (no beep = it never heard you) or just bad timing (beep
   played, fish got away anyway).
5. Say "lure five" or "lure ten" any time you apply a 5- or 10-minute
   fishing lure, and the app will alert you with a distinct low tone when
   that buff is about to run out - so you know to reapply it without
   having to watch the clock yourself. The main window also shows a live
   countdown while a lure timer is running, if you keep it open on the
   side.
6. If 32 seconds pass without hearing your keyword again, the app
   speaks "Recast" out loud - a nudge for when a cast quietly expired
   without a bite and you didn't notice. It keeps nudging every 32
   seconds until you say your keyword again.

Speech recognition runs **entirely offline** on your own PC (via
[Vosk](https://alphacephei.com/vosk/)) - nothing you say is sent over the
network, and it doesn't need a GPU. The only network access is a one-time
~40MB download of the speech model on first run.

Because WoW's addon scripting has no microphone access at all, this has to
be a separate desktop app rather than an in-game addon - there's nothing to
install inside WoW itself.

## Updates and changelog

Each release is tagged with a version (e.g. `v1.0.0`) and listed in
[CHANGELOG.md](CHANGELOG.md). The app checks GitHub for a newer release
a few seconds after it starts, and again any time you choose "Check for
updates..." from the tray menu - if one is found, it asks whether to
open the download page. It never downloads or installs anything on its
own; you always decide. See what changed at any point from the "What's
new" button in the main window.

## Alternatives

This app is intentionally tiny - one keyword, one key, one target window.
If you want more flexibility (multiple voice commands, other games, more
control over recognition), these general-purpose voice-control tools solve
the same underlying problem and are both well established:

- **[Talon Voice](https://talonvoice.com/)** - free. Built for voice-driven
  computer control generally (including coding and gaming), so it can do
  far more than one keyword, but there's more of a learning curve to its
  config/scripting model.
- **[VoiceAttack](https://voiceattack.com/)** - roughly $10 (free trial
  available). Pure GUI, no scripting required - define a voice command and
  a key press in a few clicks, with built-in support for scoping commands
  to a specific game window.

Either can replicate what this app does (say a word, press a key, only
while a chosen window is focused) in a few minutes of setup. This project
exists for players who'd rather not install/learn a general tool or pay for
one just for this - pick whichever fits you best.

## Getting started

1. Download `WoWMultiFish.exe` from the
   [latest release](../../releases/latest) and run it. No installer,
   nothing else to set up.
2. On first launch it'll walk you through: picking your WoW Forever window,
   your keyword, your fishing key, and your microphone. It'll also download
   the speech model (~40MB, one time only).
3. Make sure the key you bind here is the **same key** your fishing addon
   is using as its Fishing Key (in Forever Fishing, that's whatever you've
   set under "Fishing Key" in its settings - Space by default).
4. Go fish. Say your keyword when you hear the splash, same as you'd press
   the key.
5. The tray icon shows status: green = listening, grey = paused, red =
   something went wrong (check the log, see below).

Right-click the tray icon any time to pause/resume listening, re-open
settings, or quit.

## Troubleshooting

- **Did it even hear me?** Listen for the confirmation beep - it plays on
  every recognized keyword, win or lose. No beep means the recognizer
  never caught it (try a more distinct keyword or check your mic); a beep
  with no result in-game means it heard you fine and something else
  (timing, window focus) is the issue.
- **Nothing happens when I say the keyword.** Make sure WoW Forever is the
  focused window - the app deliberately ignores the keyword everywhere
  else, so it won't fire while you're alt-tabbed or talking to someone.
  Also check Windows' microphone privacy settings
  (Settings → Privacy & security → Microphone → "Let desktop apps access
  your microphone").
- **It fires on the wrong word, or doesn't fire reliably.** Try a more
  distinct keyword in Settings (something like "reel" or "splash" may
  recognize more reliably than very short/common words), and use "Test
  keyword" to check it before saving.
- **The key I pressed didn't get captured.** Try running the app as
  Administrator - this is sometimes needed for low-level keyboard capture,
  though not for sending keys to the game.
- **The lure timer didn't start, or the expiry alert didn't play.** "Lure
  five"/"lure ten" is a fixed phrase (not configurable like the fishing
  keyword) and, like the fishing keyword, only fires while WoW Forever is
  the focused window. Saying "lure" and the number as one phrase works
  more reliably than pausing between them.
- **"Recast" plays even though I'm actively fishing.** Unlike the fishing
  keyword and lure command, the recast reminder isn't gated to WoW being
  focused, since it's just a spoken nudge with no game action attached -
  it'll still speak up if you alt-tab away mid-cast. It only tracks time
  since your keyword was last heard, so it has no way to know you're
  still waiting on a bite rather than idle.
- A rotating log file lives at
  `%LOCALAPPDATA%\WoWMultiFish\app.log` if you want to see exactly what was
  recognized and when.
- First run may trigger a Windows SmartScreen warning since this is an
  unsigned executable from a small project - that's expected for an indie
  tool like this; click "More info" → "Run anyway" if you trust the
  source you got it from.

## Building from source

```powershell
pip install -r requirements.txt
python run.py
```

To build the standalone `.exe`:

```powershell
python build/build.py
```

Output is `dist/WoWMultiFish.exe`.

## Credits

Speech recognition powered by [Vosk](https://alphacephei.com/vosk/)
(Apache 2.0).
