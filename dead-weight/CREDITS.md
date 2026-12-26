# DEAD WEIGHT (63 s, 1920x1080, 24 fps)
- Pictures: Higgsfield Kling 4.5, worlds in Soul Cinema. Cut list `src/edl.json`, `src/assemble.py`, print finish `src/post.py`, shots with handles `src/shots.py`.
- The mind: two Soul Cinema pictures (`art/`), broken open in `src/mind.py`; chains and the years 2026 / 2027 in `src/iron.py` (Blender).
- Film coat over everything (grain, glow, corners): `src/filmlook.py`.
- Music under the whole film (`song/bed.mp3`): played by code in `src/song.py` on the chords of the song.
- Edit, transitions, 3D camera, shake, light, grade: EffectCraft, `comp/film.jsx`.
- Big words (WEIGHT, CHAIN, DOWN, RISE, title): Blender 5.3 Cycles, `src/iron.py`. All other words, sparks, compositing: `src/lyrics.py` (Skia); depth by Depth-Anything V2 Small (Apache-2.0).
- Lettering: Cinzel and Kaushan Script (SIL OFL 1.1, `comp/fonts`).
- Song: one take from Seed Audio 1.5 (`song/song.mp3`), original lyrics, arranged to the picture in `src/song.py` with synthesised drums, brass, choir and effects and four sound scenes from Seed Audio 1.5.

I dragged my heart through fire and rain, / I wore my love just like a chain.
Let it go! / Leave the weight of the year behind!
Rise! From the chain that held me down! / Rise!
