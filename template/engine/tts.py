"""script.json -> audio/voice.mp3 (automatic Hindi / Hinglish horror voiceover generator).

Usage (run inside a project folder containing script.json):
  python engine/tts.py                           # Free neural Hindi male narrator (hi-IN-MadhurNeural)
  python engine/tts.py --voice female            # Free neural Hindi female narrator (hi-IN-SwaraNeural)
  python engine/tts.py --voice hi-IN-MadhurNeural --rate -10% --pitch -10Hz
  python engine/tts.py --multi                   # Distinct pitch/voice for ghost & character roles
  python engine/tts.py --elevenlabs              # Uses ELEVENLABS_API_KEY (+ optional ELEVENLABS_VOICE_ID)
  python engine/tts.py --engine gtts             # Simple fallback using gTTS if installed

After generating audio/voice.mp3, run:
  python engine/timeline.py --voice audio/voice.mp3
(The `hk tts` command runs both steps automatically.)
"""
import argparse
import asyncio
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

VOICE_PRESETS = {
    "male": ("hi-IN-MadhurNeural", "-8%", "-8Hz"),
    "female": ("hi-IN-SwaraNeural", "-6%", "-6Hz"),
    "ghost": ("hi-IN-MadhurNeural", "-16%", "-22Hz"),
    "elder": ("hi-IN-MadhurNeural", "-14%", "-14Hz"),
    "girl": ("hi-IN-SwaraNeural", "-4%", "-2Hz"),
    "maa": ("hi-IN-SwaraNeural", "-10%", "-10Hz"),
    "en-male": ("en-IN-PrabhatNeural", "-8%", "-8Hz"),
    "en-female": ("en-IN-NeerjaNeural", "-6%", "-6Hz"),
}

FEMALE_HINTS = {"maa", "mother", "dadi", "nani", "girl", "beti", "behen", "sister", "wife", "woman", "aurat", "ladki", "chudail", "dayan"}
GHOST_HINTS = {"ghost", "bhoot", "chudail", "dayan", "pret", "aatma", "spirit", "demon", "shaitaan", "entity", "shadow"}


def load_script(project_dir: Path):
    script_path = project_dir / "script.json"
    if not script_path.exists():
        sys.exit("script.json not found. Run this command inside a project folder.")
    data = json.loads(script_path.read_text(encoding="utf-8"))
    lines = data.get("lines", [])
    if not lines:
        sys.exit("script.json has no lines.")
    return data, lines


def resolve_voice_for_line(who: str, base_voice: str, base_rate: str, base_pitch: str, multi: bool):
    if not multi:
        return base_voice, base_rate, base_pitch
    role = (who or "narrator").strip().lower()
    if role == "narrator":
        return base_voice, base_rate, base_pitch
    if role in GHOST_HINTS or any(h in role for h in GHOST_HINTS):
        return VOICE_PRESETS["ghost"]
    if role in FEMALE_HINTS or any(h in role for h in FEMALE_HINTS):
        return VOICE_PRESETS["maa"]
    if role in VOICE_PRESETS:
        return VOICE_PRESETS[role]
    return base_voice, base_rate, base_pitch


def concat_with_ffmpeg(chunk_files, out_mp3: Path, gap_sec: float):
    """Concatenate per-line MP3 chunks with controlled horror pauses so timeline.py aligns cleanly."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        sil_wav = tmp_dir / "silence.wav"
        subprocess.run(
            [
                "ffmpeg", "-v", "error", "-y",
                "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono",
                "-t", f"{gap_sec:.3f}",
                "-c:a", "pcm_s16le", str(sil_wav),
            ],
            check=True,
        )
        norm_files = []
        for idx, src in enumerate(chunk_files):
            dst = tmp_dir / f"line_{idx:03d}.wav"
            # Trim excess leading/trailing silence from TTS output so pauses stay crisp & predictable
            subprocess.run(
                [
                    "ffmpeg", "-v", "error", "-y",
                    "-i", str(src),
                    "-af", "silenceremove=start_periods=1:start_silence=0.05:start_threshold=-45dB,"
                           "areverse,silenceremove=start_periods=1:start_silence=0.08:start_threshold=-45dB,areverse",
                    "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le", str(dst),
                ],
                check=True,
            )
            norm_files.append(dst)

        list_file = tmp_dir / "concat.txt"
        entries = []
        for idx, wf in enumerate(norm_files):
            entries.append(f"file '{wf.as_posix()}'")
            if idx < len(norm_files) - 1 and gap_sec > 0.01:
                entries.append(f"file '{sil_wav.as_posix()}'")
        list_file.write_text("\n".join(entries), encoding="utf-8")

        out_mp3.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            [
                "ffmpeg", "-v", "error", "-y",
                "-f", "concat", "-safe", "0", "-i", str(list_file),
                "-c:a", "libmp3lame", "-b:a", "192k", str(out_mp3),
            ],
            check=True,
        )


async def generate_edge_tts(lines, out_mp3: Path, voice_key: str, rate: str, pitch: str, multi: bool, gap: float):
    try:
        import edge_tts
    except ImportError:
        sys.exit(
            "edge-tts is not installed yet. Install it once with:\n"
            "  python -m pip install --user edge-tts\n"
            "Then re-run: hk tts"
        )

    if voice_key in VOICE_PRESETS:
        base_voice, def_rate, def_pitch = VOICE_PRESETS[voice_key]
    else:
        base_voice, def_rate, def_pitch = voice_key, "-8%", "-8Hz"

    use_rate = rate or def_rate
    use_pitch = pitch or def_pitch

    print(f"Generating Hindi horror voiceover with Edge-TTS ({base_voice}, rate={use_rate}, pitch={use_pitch}, multi={multi})...")
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        chunks = []
        for idx, line in enumerate(lines):
            text = (line.get("text") or "").strip()
            if not text:
                continue
            v_name, v_rate, v_pitch = resolve_voice_for_line(
                line.get("who", "narrator"), base_voice, use_rate, use_pitch, multi
            )
            chunk_path = tmp_dir / f"raw_{idx:03d}.mp3"
            comm = edge_tts.Communicate(text=text, voice=v_name, rate=v_rate, pitch=v_pitch)
            await comm.save(str(chunk_path))
            chunks.append(chunk_path)
            print(f"  [{idx + 1}/{len(lines)}] ({line.get('who', 'narrator')} -> {v_name}) OK")

        if not chunks:
            sys.exit("No spoken lines found in script.json.")
        concat_with_ffmpeg(chunks, out_mp3, gap)


def generate_elevenlabs_tts(lines, out_mp3: Path, voice_id: str, model_id: str):
    api_key = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if not api_key:
        sys.exit(
            "ELEVENLABS_API_KEY environment variable is not set.\n"
            "Either set ELEVENLABS_API_KEY, or run free built-in Edge-TTS with: hk tts"
        )
    vid = voice_id or os.environ.get("ELEVENLABS_VOICE_ID", "").strip() or "pNInz6obpgDQGcFmaJgB"
    full_text = "\n".join((line.get("text") or "").strip() for line in lines if (line.get("text") or "").strip())

    url = f"https://api.elevenlabs.io/v1/text-to-speech/{vid}"
    payload = json.dumps(
        {
            "text": full_text,
            "model_id": model_id,
            "voice_settings": {
                "stability": 0.40,
                "similarity_boost": 0.75,
                "style": 0.30,
                "use_speaker_boost": True,
            },
        }
    ).encode("utf-8")

    req = urllib.request.Request(
        url,
        data=payload,
        headers={
            "xi-api-key": api_key,
            "Content-Type": "application/json",
            "Accept": "audio/mpeg",
        },
        method="POST",
    )
    print(f"Generating voiceover via ElevenLabs API (model={model_id}, voice_id={vid})...")
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            out_mp3.parent.mkdir(parents=True, exist_ok=True)
            out_mp3.write_bytes(resp.read())
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="ignore")
        sys.exit(f"ElevenLabs API error {e.code}: {body[:300]}")


def generate_gtts(lines, out_mp3: Path, gap: float):
    try:
        from gtts import gTTS
    except ImportError:
        sys.exit("gTTS is not installed. Run: python -m pip install --user gTTS")

    print("Generating voiceover with gTTS (Hindi fallback)...")
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        chunks = []
        for idx, line in enumerate(lines):
            text = (line.get("text") or "").strip()
            if not text:
                continue
            chunk_path = tmp_dir / f"gtts_{idx:03d}.mp3"
            gTTS(text=text, lang="hi", slow=False).save(str(chunk_path))
            chunks.append(chunk_path)
        concat_with_ffmpeg(chunks, out_mp3, gap)


def main():
    parser = argparse.ArgumentParser(description="Auto-generate Hindi/Hinglish horror voiceover from script.json")
    parser.add_argument("--engine", choices=["edge", "elevenlabs", "gtts"], default="edge", help="TTS engine (default: edge)")
    parser.add_argument("--elevenlabs", action="store_true", help="Shortcut for --engine elevenlabs")
    parser.add_argument("--voice", default="male", help="Preset (male, female, en-male, en-female) or exact Edge-TTS voice name")
    parser.add_argument("--rate", default="", help="Edge-TTS speaking rate override (e.g. -8%%, -12%%)")
    parser.add_argument("--pitch", default="", help="Edge-TTS pitch override (e.g. -8Hz, -14Hz)")
    parser.add_argument("--multi", action="store_true", help="Vary voice/pitch by character role (who) in script.json")
    parser.add_argument("--gap", type=float, default=0.38, help="Pause in seconds between lines (default: 0.38)")
    parser.add_argument("--voice-id", default="", help="ElevenLabs voice ID (only with --elevenlabs)")
    parser.add_argument("--model", default="eleven_multilingual_v2", help="ElevenLabs model ID")
    parser.add_argument("--out", default="audio/voice.mp3", help="Output MP3 path (default: audio/voice.mp3)")
    args = parser.parse_args()

    engine = "elevenlabs" if args.elevenlabs else args.engine
    project_dir = Path(".")
    _, lines = load_script(project_dir)
    out_mp3 = project_dir / args.out

    if engine == "elevenlabs":
        generate_elevenlabs_tts(lines, out_mp3, args.voice_id, args.model)
    elif engine == "gtts":
        generate_gtts(lines, out_mp3, args.gap)
    else:
        asyncio.run(generate_edge_tts(lines, out_mp3, args.voice, args.rate, args.pitch, args.multi, args.gap))

    size_kb = out_mp3.stat().st_size / 1024
    print(f"Saved voiceover: {out_mp3} ({size_kb:.1f} KB)")


if __name__ == "__main__":
    main()
