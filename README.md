# Khaufnama Horror Reels - ZONETEK DHEER
**Created by ZONETEK DHEER** · version 2.1.0

Hindi 3D stitched-cloth horror story reels (9:16, 1080x1920), part by part, made completely in code on your own computer - with **built-in automatic AI Hindi voiceover generation** and manual MP3 upload support.

### Install
- **Gemini / Antigravity:** Extract the `khaufnama-horror-reels-zonetek-dheer` folder into your workspace `.agent/skills/` folder (or your global skills folder), open a new chat, and invoke `khaufnama-horror-reels-zonetek-dheer` (or say *"khaufnama horror reel banao"*).
- **Claude Code / Gemini CLI:** Place the `khaufnama-horror-reels-zonetek-dheer` folder in `~/.claude/skills/` (Windows: `C:\Users\<your name>\.claude\skills\`) or `~/.gemini/skills/`.
- On first use, `setup.sh` checks and installs any missing tools (Node.js, FFmpeg, Python, `edge-tts`, Chrome) after your OK. Windows users need Git for Windows (`winget install -e --id Git.Git`).

### Flow
1. Automatic one-time setup check
2. 5 refreshed, original horror story ideas (strictly number-wise + refresh/custom options)
3. Option-wise video duration selection (30s, 60s, 90s, or Custom)
4. Part-by-part outline + proper Hindi (Devanagari) voiceover script
5. **Auto-Audio (`hk tts`)** or **Manual Voiceover Upload (`hk voice`)**
6. Cast & storyboard preview
7. Finished 1080x1920 MP4 with lip sync, captions, horror SFX, and music

Subscribe to ZONETEK DHEER for more skills like this.

Bundled third-party parts keep their own licences: three.js (MIT, `template/engine/vendor/LICENSE-three.txt`) and the Anton font (OFL, `template/engine/fonts/OFL-Anton.txt`).
