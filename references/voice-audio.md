# Voice & Auto-Audio Generation Guide (ZONETEK DHEER)

This skill supports **both** automatic AI Hindi voiceover generation (`hk tts`) AND manual ElevenLabs / custom MP3 uploads (`hk voice`).

---

## Option 1 - Auto-Generate Hindi Voiceover Automatically (Recommended, Free)

Generate the full Hindi horror voiceover automatically from `script.json` and align the lip-sync timeline in a single command:

```bash
hk tts
```

### Useful flags
- **Male deep horror narrator (default):** `hk tts` (`hi-IN-MadhurNeural`, rate `-8%`, pitch `-8Hz`)
- **Female eerie narrator:** `hk tts --voice female` (`hi-IN-SwaraNeural`, rate `-6%`, pitch `-6Hz`)
- **Multi-voice / creepy ghost pitch:** `hk tts --multi` (automatically shifts `ghost` lines to deeper/slower pitch `-22Hz` / `-16%` and switches female character roles like `maa`/`girl`/`dadi` to female voice)
- **Custom speed or pitch:** `hk tts --voice male --rate -10% --pitch -10Hz`
- **Custom pause between lines:** `hk tts --gap 0.45` (default `0.38` seconds)
- **ElevenLabs API (auto-call):**
  If the user has `ELEVENLABS_API_KEY` set in their environment (and optionally `ELEVENLABS_VOICE_ID`):
  ```bash
  hk tts --elevenlabs
  ```
- **Simple fallback (if Edge-TTS is blocked/offline):**
  ```bash
  hk tts --engine gtts
  ```

### Notes
- `hk tts` automatically writes `audio/voice.mp3` AND runs `python engine/timeline.py --voice audio/voice.mp3`.
- Always check the printed `match cost` after `hk tts` (it should be `< 4` and print `(good)`).
- Keep the **same voice flag** (`male` or `female`) across every part of a multi-part series.
- If a Hindi word is mispronounced by TTS, respell it phonetically in Devanagari in `script.json` (`text` field) and re-run `hk tts`.

---

## Option 2 - Manual ElevenLabs / Custom Voiceover Upload

If the user prefers to generate the audio manually in ElevenLabs (or record their own voice):

1. **Proper Hindi Script Block**: show one fenced code block with every `text` of `script.json` in clean, natural Hindi (Devanagari script), one line per beat, in order. Nothing else inside: no numbers, no speaker names, no emojis, and no stage directions.
2. **Recommended ElevenLabs settings**:
   - Model: Eleven Multilingual v2 (or v3 if preferred)
   - Voice: a low, slow Hindi storyteller (female if the narrator is a girl). Use the same voice for every part of a series.
   - Stability: ~35-45%, Similarity: ~75%, Style: ~25-35%, Speed: ~0.9-0.95
   - Generate the whole block in one go and download as MP3.
3. **Import & align**:
   ```bash
   hk voice "<uploaded file>"
   ```

- Do not add background music or SFX inside ElevenLabs - the engine mixes rain, wind, drones, whispers, and jump-scare hits automatically during `hk finish`.
- If the user uploads separate voice clips per character, join them in script order with `ffmpeg` using `0.4s` silence between clips, then run `hk voice`.
