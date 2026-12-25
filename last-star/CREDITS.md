# THE LAST STAR (third cut, 57 s, 1920x1080, 30 fps)
- Stills of the worlds and the figure: generated with Higgsfield Soul Cinema.
- Depth: Depth-Anything V2 Small (Apache-2.0). 3D worlds, star, light, dust: `src/gl.py` (OpenGL). Brass machine, opening and lock: Blender 5.3 Cycles, `src/arm.py`, `src/opening.py`. End card: `src/card.py`.
- Comp, transitions, lettering, grade: EffectCraft, `comp/film.jsx`. Lettering: Kaushan Script and Cinzel (SIL OFL 1.1, `comp/fonts`).
- The words of the song: `src/lyrics.py` (Skia letters, lit by the star, set into the 3D worlds with depth mattes: `MATTE=z python src/gl.py`), each timed to the sung take.
- Song: sung take and voice stem from Seed Audio 1.5 (`gen/song_a.wav`, `gen/song_vox.wav`), original lyrics; orchestral interlude from ElevenLabs Music v2.5; arranged to the picture with synthesised drums, brass and effects in `src/song.py`.
- Second cut (song, no lyrics on screen): `the-last-star-v2.mp4`. First cut (60 s, instrumental): `the-last-star-v1.mp4`, sound by `src/score.py`.

One night every star went cold, / all but one, for her hands to hold.
She walked it through the forest of stone, / past the giants, all alone.
Higher, higher, into the black, / she opened her hands and gave it back!
Now the last star burns again, / and the dark is filled with light again!

Reels (`reels/`): `1-chorus.mp4` is film frames 1170-1719. `2-breakdown.mp4` (`./bts.sh WORK`) shows the bare mesh and unlit render (`src/bts3d.py`) above the finished film (`src/bts.py`), same frames. Day three is `the-last-star-v3.mp4`.
