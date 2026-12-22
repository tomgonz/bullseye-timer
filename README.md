# NRA "BULLSEYE" National Match Course Announcer

A simple web app that acts as a range announcer for a National Match Course
in NRA Precision Pistol ("Bullseye") competition.

## What it does

- Runs the standard National Match Course: one **Slow Fire** string
  (10 shots / 10 minutes), two **Timed Fire** strings (5 shots / 20 seconds
  each), and two **Rapid Fire** strings (5 shots / 10 seconds each).
- Announces each string with pre-generated audio files (male or female
  voice, selectable on screen) following the commands of
  [NRA Precision Pistol Rule 10.7](https://competitions.nra.org/media/10579/2026-precisionpistol_rulebook.pdf#page=27):
  *"Is the line ready?" → "The line is ready." → "Ready, on the right." →
  "Ready, on the left." → "Ready, on the firing line." → whistle (the timer
  starts with this command, per the rule) → whistle + "Cease firing."*
- Big countdown timer (wall-clock based, no drift) with progress bar; single
  whistle blast at commence, and a whistle plus spoken "Cease firing" when
  the time limit is hit.
- Click any string card to run just that string — handy when a string
  needs to be reshoot. Strings stay re-runnable after completion.
- Keyboard shortcuts: **Enter** = begin / next string, **Esc** = abort.
- Voice preference is remembered between visits (localStorage).

The app deliberately covers only the firing-line command sequence and the
timer. The rest of Rule 10.7 — the preparation period, "Are there any
re-fires?", and "The line is safe / score targets and paste" — is handled
by the Range Officer.

## Running it

It's a fully static site — no backend needed. Host the folder anywhere
(e.g. GitHub Pages) or serve it locally:

```bash
python3 -m http.server 8731
```

then open `http://localhost:8731/`.

## Regenerating the audio

`make_audio.py` generates all spoken phrases with gTTS (female voice) and
edge-tts `en-US-GuyNeural` (male voice), plus pure-Python whistle WAVs.
Edit the `PHRASES` list and re-run:

```bash
pip install gTTS edge-tts
python3 make_audio.py
```

## Credits

Commands per the official NRA Precision Pistol Rulebook (2026), paragraph 10.7.
Built with [goose](https://github.com/aaif/goose).