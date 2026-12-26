# Story and script format

## What high-retention horror reels do (measured)
- 60-90 s per part (or 30 s for fast reels), one continuous story over 3-4 parts, roughly 1.45 spoken Hindi words per second including dramatic pauses (about 45 words for 30 s, 85-95 words for 60 s, 120-135 words for 90 s).
- 12 to 33 cuts per part. Most of the screen time is big faces; inserts of feet, hands, and objects carry the clues.
- First-person narrator, mixed with short eerie direct lines when needed.
- Sentences of 2-7 words. One thought per sentence. Pauses (`...`) do the heavy lifting.
- On screen: Roman Hinglish captions, 2-6 words at a time, one key word in yellow, each speaker with an own soft colour.

## The shape of a series
1. **One strange rule** the world obeys, said in the first two lines.
2. **The danger is family or familiar.** The monster is loved, or the loved one is the monster. Horror plus emotion is what makes people wait for the next part.
3. **One clue the viewer can count or see** (feet, fingers, knots, a shadow, a bangle, a reflection, footsteps, lock clicks). Plant it early as an innocent detail; turn it later.
4. Each part answers one question and opens a worse one.
5. The last part closes with the first part's line or image, with a terrifying new meaning.

## One part, beat by beat (60-90 s)
| Time | Beat |
|---|---|
| 0-4 s | Hook: an impossible fact, said calmly. No greeting, no "ek baar ki baat hai". |
| 4-20 s | The rule, and the clue planted as a small detail |
| 20-40 s | Tonight something is different |
| 40-60 s | Fake safety: the narrator trusts the wrong one |
| 60-80 s | The clue turns (count, look, touch) |
| last 5 s | A line that changes who is dangerous. Cut. `PART 2` card |

30 s version: hook, rule + clue, sudden turn, cliffhanger. 5-7 crisp lines.

## Suggesting refreshed stories (strictly number-wise)
Always generate **5 completely fresh, original Indian horror story ideas** every time. Never reuse the bundled example ("Paanchvi Thaali"), the template example ("Saatvi Gaanth"), or repeat ideas already shown in the session.

Present all ideas strictly in a **numbered list (1 to 5)** followed by numbered refresh and custom options:
- `1.` to `5.`: Each idea must include Title, Hook line, the strange rule, the visual clue that turns, number of parts, and one line hinting at who the monster really is. Keep each idea to 3-4 crisp lines in simple conversational Hindi/Hinglish so the user can choose in under 30 seconds.
- Vary settings across every batch (e.g., purana chhat/aangan, gaon ka kuan, raat ki last local train, sunsan highway pul, purani haveli, hostel ka kamra, gali ka nal, purana hospital ward, jungle ki pagdandi, shamshan ke paas ka ghar) and vary the supernatural twist/entity type.
- Always include:
  - `6. Naye story ideas refresh karein`
  - `7. Apni khud ki kahani batayein`
- Recommend one numbered idea and state why in one short line.

## Showing the proper Hindi voiceover script
When showing Part 1 (or any part's) script to the user in chat:
- Put the entire spoken voiceover in **proper, natural Hindi (Devanagari script)** inside one clean copy-paste code block.
- Format it like a real ready-to-record Hindi narration script: smooth spoken Hindi, natural dramatic pauses using `...`, one clear line per beat.
- Inside the copy-paste voiceover code block, include **ONLY the Hindi spoken lines** (no numbering, no speaker tags like `Narrator:`, no English stage directions, no emojis) so the user can directly read it or paste it into ElevenLabs.

## `script.json`
```json
{ "title": "Teesri Khidki", "part": 1, "parts": 3, "lead": 0.3, "outro": 2.6, "music": "dread",
  "endCard": "*PART *2\nkal raat",
  "colors": { "narrator": "#ffffff", "maa": "#eaf3b8", "ghost": "#ffb3a0" },
  "lines": [ { "who": "narrator", "text": "दादी को मरे हुए... सात दिन हो गए।", "cap": "Dadi ko mare hue / *saat *din ho gaye." } ] }
```
- `text`: what is spoken, in proper Devanagari Hindi, numbers written as Hindi words. The voice timing is matched to this, so it must equal the recording.
- `cap`: the same words in Roman Hinglish. `|` = next caption, `/` = line break, `*word` = yellow. At most 5 words per caption line, 2 lines.
- `who`: colour of the caption. One line = one speaker where possible.
- `tension`, `ghostvoice`, `endDelay` (optional, see Sounds in `kit-api.md`): times are in seconds of the finished reel, so write them only after the voice has arrived, and never leave the example's values in.
- The last part's `endCard`: `"*SAMAAPT"` or a chilling question for the comments.

## Checklist before showing a script
- [ ] First line is impossible or wrong, and under 8 words
- [ ] Rule and clue both appear before the half-way point
- [ ] No sentence over 10 words; at least 4 places with `...`
- [ ] Copy-paste voiceover script is in proper, clean Hindi (Devanagari) with no extra labels or directions
- [ ] A listener who missed the captions still understands who is speaking
- [ ] Counts and details agree in every line (fingers, days, knots, steps)
- [ ] The last line changes who is dangerous; it does not merely stop
- [ ] Nothing copied from the samples or bundled examples
- [ ] `timeline.py` total is within 10% of the user's chosen duration
