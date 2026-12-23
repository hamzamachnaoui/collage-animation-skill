---
name: promo-motion
description: Make short vertical promo videos (Reels, Shorts, TikTok) in a dark motion-design style - gold glow, animated Arabic/darija or Latin titles in white and gold, phone cards, rolling counters, a fake Instagram DM, progress bars and a comment-keyword call to action - entirely with code, with synthesized music and sound effects. Use when someone wants a promo, ad or teaser Reel in this style, or to announce a course, skill, product or giveaway.
---

# Promo motion (Reels 9:16)

Builds a 1080×1920, 30 fps promo video with `scripts/promo_kit.py`. No editing software, no stock footage: everything is drawn from code, and the music is synthesized.

## Setup
- `pip install opencv-python-headless numpy pillow soundfile --break-system-packages`, plus `ffmpeg`.
- Pillow must have libraqm for Arabic: `python3 -c "from PIL import features; print(features.check('raqm'))"` must print True. If it doesn't, install `libraqm0` (apt) and reinstall Pillow.
- Fonts (OFL) are in `scripts/fonts/`: Lalezar for titles, Tajawal for UI text. Point to another folder with `PROMO_FONTS`.
- Copy `scripts/promo_kit.py` and `scripts/fonts/` next to the scene script, or add `scripts/` to `sys.path`.

## Workflow
1. **Plan 5–7 scenes of 4–6 s** (cuts on even seconds, so they land on the bars of the 120 bpm music). A proven structure:
   hook question → proof (phone cards of real videos) → real numbers (counters) → process (progress bar + steps) → fake DM → CTA "write X in the comments".
2. **Write the on-screen text.** Keep each line in one script: an Arabic line with a single Latin word in a separate run is fine (`[("و ", "white"), ("Claude", "gold"), (" كيدير الباقي", "white")]`). Long mixed sentences render jumbled. Max ~18 Arabic characters per line at size 120–150, so the line stays inside the 1080 px width.
3. **Use only true numbers.** Counters and cards must show the creator's real figures. Never invent views or results.
4. **Card images**: captures of the creator's own videos (`ffmpeg -ss 6 -i video.mp4 -frames:v 1 c1.jpg`); they are cropped to 9:16.
5. **Check stills before rendering**: `python3 scene.py stills 3.5 8.5 15.5 …` writes `chk_*.jpg`. Put them on a contact sheet and look at them: no text touching the edges, no overlaps.
6. **Render**: `python3 scene.py` writes `video.mp4`, `music.wav`, `mix.wav`, then the final file (~55 s for 30 s on 2 cores). For Instagram, re-encode it smaller: `-c:v libx264 -crf 25 -c:a copy` (≈5 MB).

## API (promo_kit)
- `V = Video(dur=30, glow_path=[(t, x, y), …])`: the gold halo moves along this path.
- `V.add(sprite, t0, t1, x, y, enter="pop|zoom|rise|drop|left|right|fade|none", exit="fade|none", float_amp=0, sfx="auto"|name|None, z=0)`: (x, y) is the centre. A matching sound effect is added automatically (pop, whoosh, swish).
- `V.flash(t)`: white flash + impact at a scene cut.
- Sprites:
  - `Text(runs, size, fname=DISPLAY|UI|UIB, rtl=True)`: runs are `(text, "white"|"gold"|"dim"|"red"|(r,g,b))` in reading order.
  - `chip(text, size, fg, bg, border, grad=PURPLE, icon=…)`
  - `handle_chip("@handle", letter)`, `avatar(d, letter)`
  - `gold_disc(d, symbol)`
  - `phone_card(img, w, label, rot, badge)`
  - `glass(w, h, r)`, `rrect(w, h, r, fill, outline, grad)`
  - `bubble(text, me=True|False)`, `button_bubble(text)`
  - `arrow_down()`, `play_icon()`
  - `row(sprites, cx, gap)`: x positions for a right-to-left row.
- Dynamic sprites (functions of t):
  - `Counter(t0, t1, v0, v1, size)`: adds ticks.
  - `Progress(t0, t1, w)`: fills right to left.
  - `Typing(t0)`
- Audio:
  - `music(path, dur, bpm=120, drop=4.0, chords=…)`: drums start at `drop`.
  - `sfx_mix(music, V.sfx, out, voice=None)`: adds the effects, an optional voice with ducking, and loudnorm to -14 LUFS. Extra effects: `V.sfx.append((t, "ding|msg|riser|hit|tick|whoosh|pop"))`.
  - `mux(video, audio, out)`

`examples/promo_collage.py` is a complete 30 s scene (darija promo for a skill offered by DM to people who comment "collage"); `examples/promo_collage_voice.py` is the same scene timed on a darija voice-over. Start from them.

## Voice-over (optional)
With a voice (e.g. ElevenLabs in Arabic script), time the scenes on its pauses (`ffmpeg -af silencedetect=n=-35dB:d=0.2`) and pass `voice="voice.mp3"` to `sfx_mix`: the music ducks under the voice.
