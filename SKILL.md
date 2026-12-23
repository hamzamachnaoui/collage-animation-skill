---
name: collage-animation
description: Make short vertical videos (Reels, Shorts, TikTok) in a cut-paper collage style entirely with code - torn paper scraps, engraving-style hatched illustrations, stop-motion jitter, word-synced captions and paper sound effects, timed to a voiceover. Use when someone asks for a collage, cut-out, paper or vintage-newspaper animation, or wants a Reel animated without After Effects.
---

# Collage animation (papier découpé en code)

Build every frame in Python (Pillow + NumPy + OpenCV) and pipe raw frames to ffmpeg. No editing software.

## 1. Start from the voiceover
- Get the voice first (recorded, or text-to-speech). Split the script into short sentences, one idea per scene (5–8 scenes for 25–40 s).
- Find the pauses with `ffmpeg -i voice.mp3 -af silencedetect=noise=-35dB:d=0.3 -f null -` and cut scenes at the middle of the pauses.
- Place caption words inside each scene in proportion to their length, skipping the silences. Highlight the word being spoken.

## 2. Build the visual vocabulary (see `scripts/collage_kit.py`)
- **Background**: dark grainy paper with large torn scraps in muted colours and a faint halftone dot screen.
- **Paper scraps** (`paper`, `strip`): jagged polygon edges, soft drop shadow, film grain. Text strips in a heavy sans font, slightly rotated (±5°), "ransom note" feel. One accent colour only (brand colour) for key words, stamps and discs.
- **Engravings** (`engraving`): draw a white mask of a simple object (eye, scissors, envelope, frame, watch, pen, film strip), then fill it with diagonal hatching lines and an ink outline. `cut="shape"` cuts the object out of cream paper; `cut=True` puts it on a torn rectangle.
- **Accents**: accent-coloured disc or sunburst behind the main object, round stamps, a thick accent stroke to cross out a word.

## 3. Animate like stop-motion
- Quantise time to 12 fps (`step(t)`) even when rendering at 30 fps, and add a small random jitter of position and rotation that changes every step.
- Entrances: `slap` (drops from 135 % scale), `slide` (from the side), `drop` (from above), `fly` (arc path), `swing` (pendulum), and a `Split` effect where one picture separates into layers.
- Each scene: one hero object + 1–3 text strips, entering in the order the words are spoken.

## 4. Sound
- Voice: loudness-normalise (`loudnorm=I=-15`), light compression.
- Add a paper rustle on each entrance, a thud for stamps, a whoosh for flights, ticking for clocks, and a quiet music bed ducked under the voice. Final mix around -14 LUFS for Instagram and YouTube.

## 5. Check before the full render
Render one still per scene at its busiest moment and look at it: text inside the frame and above the bottom 300 px (covered by the app interface), dark ink never on the dark background, the accent colour used sparingly.

## Setup
`pip install pillow numpy opencv-python` and ffmpeg. Fonts (free, Google Fonts): Poppins Black and Bold, JetBrains Mono Bold, as `Poppins-Black.ttf`, `Poppins-Bold.ttf`, `JBMono-Bold.ttf` in a folder set by `COLLAGE_FONTS` (default `./fonts/`). Run `python scripts/collage_kit.py` for a 6-second demo, then write your own scenes with the same building blocks.

## Output
1080×1920, 30 fps, H.264, AAC. Export a cover frame from the hook scene.
