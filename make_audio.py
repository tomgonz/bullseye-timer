#!/usr/bin/env python3
"""Generate announcer audio files for the bullseye National Match Course app.

Spoken phrases: gTTS (Google TTS, female) -> MP3 in ./audio/
                 edge-tts (en-US-Guy, male)  -> MP3 in ./audio/male/
Whistle/tone cues: pure Python WAV writer (shared).
"""
import os, math, wave, struct, asyncio
from gtts import gTTS
import edge_tts

HERE = os.path.dirname(os.path.abspath(__file__))
AUDIO_DIR = os.path.join(HERE, "audio")  # whistle WAVs live here
FEMALE_DIR = os.path.join(AUDIO_DIR, "female")
MALE_DIR = os.path.join(AUDIO_DIR, "male")
os.makedirs(AUDIO_DIR, exist_ok=True)
os.makedirs(FEMALE_DIR, exist_ok=True)
os.makedirs(MALE_DIR, exist_ok=True)

RATE = 22050

def speak(text, filename):
    gTTS(text=text, lang="en", tld="us", slow=False).save(os.path.join(FEMALE_DIR, filename))
    print(f"  {filename}: '{text}'")

async def speak_male(text, filename):
    await edge_tts.Communicate(text, "en-US-GuyNeural").save(os.path.join(MALE_DIR, filename))

def tone_wav(path, pattern, total_dur, gain=0.6, rate=RATE, waveform="sine"):
    """pattern: list of (freq_hz, start_s, dur_s)"""
    n = int(rate * total_dur)
    out = [0.0] * n
    for f, start, dur in pattern:
        s0, s1 = int(start * rate), int((start + dur) * rate)
        atk, rel = int(0.005 * rate), int(0.02 * rate)
        for i in range(s0, min(s1, n)):
            t = i / rate
            env = gain
            if i - s0 < atk:
                env *= (i - s0) / atk
            if s1 - i < rel:
                env *= (s1 - i) / rel
            ph = (f * t) % 1.0
            v = math.sin(2 * math.pi * ph) if waveform == "sine" else (
                4 * ph - 1 if ph < 0.5 else 3 - 4 * ph)
            out[i] += env * v
    pcm = [max(-32767, min(32767, int(v * 32767))) for v in out]
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(struct.pack("<" + "h" * len(pcm), *pcm))

print("Generating spoken phrases (gTTS)...")

# (text, filename) — same wording for both voices
PHRASES = [
    # Slow fire: rule 10.7 note — no round count; the competitor decides how many to load
    ("This is the Slow Fire target. Ten shots, in ten minutes. Load.", "intro_slow.mp3"),
    ("This is the first string of Timed Fire. Five shots, in twenty seconds. With five rounds, load.", "intro_timed_1.mp3"),
    ("This is the second string of Timed Fire. Five shots, in twenty seconds. With five rounds, load.", "intro_timed_2.mp3"),
    ("This is the first string of Rapid Fire. Five shots, in ten seconds. With five rounds, load.", "intro_rapid_1.mp3"),
    ("This is the second string of Rapid Fire. Five shots, in ten seconds. With five rounds, load.", "intro_rapid_2.mp3"),
    ("Shooters to the line.", "shooters.mp3"),  # shared prefix, played before every intro
    # Rule 10.7 command sequence (no prep period)
    ("Is the line ready?", "q_line_ready.mp3"),
    ("The line is ready.", "a_line_ready.mp3"),
    ("Ready, on the right.", "ready_right.mp3"),
    ("Ready, on the left.", "ready_left.mp3"),
    ("Ready, on the firing line.", "ready_line.mp3"),
    ("Cease firing.", "cease_firing.mp3"),
    ("The range is clear. You may handle your guns.", "range_clear.mp3"),
]

print("Generating female voice (gTTS)...")
for text, fname in PHRASES:
    speak(text, fname)

print("Generating male voice (edge-tts, en-US-Guy)...")
async def _male():
    for text, fname in PHRASES:
        await speak_male(text, fname)
        print(f"  male/{fname}")
asyncio.run(_male())

PAUSE_SECONDS = 0.1   # pause between "Shooters to the line." and the intro
print("Generating whistle tones...")
# Shared pause (silence) between the line call and each intro
tone_wav(os.path.join(AUDIO_DIR, "pause.wav"), [], PAUSE_SECONDS)
# Commence firing: short sharp whistle blast
tone_wav(os.path.join(AUDIO_DIR, "whistle_commence.wav"),
          [(900, 0.0, 0.7)], 0.75, gain=0.84, waveform="triangle")  # ~20% louder than voice commands


# cleanup test file
test = os.path.join(FEMALE_DIR, "test.mp3")
if os.path.exists(test):
    os.remove(test)

print("Done. Files in", AUDIO_DIR)