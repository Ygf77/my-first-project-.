# LAW 25: RE-CREATE YOURSELF (59.25 s, 1080x1920, 24 fps, puppets on twos)
Story: a puppet dances with strings; an old puppet backstage has cut his. She looks up: the hands are her own. The song tells it; white words are the story, gold words the law.

They carved my face, they wrote my name, / a thousand nights, I danced the same.
- Old man, where are your strings? - I cut them. - Didn't you fall? - Yes. That's how I learned to stand.
Never live a role you didn't write.
- Then who is holding mine? - Look up. / They gave you the mask. YOU kept it on.
Carve your face! Choose your name! / Walk off the stage, step out of the frame! / If you don't write the part you play, / someone will write it anyway!
- So who are you now? - I'm not finished carving.

- Pictures: Higgsfield Soul Cinema (`art/`). Old puppet cut out by `src/cut_old.py`, moved in `src/comp.py`.
- Puppet, carving, fall, title: Blender 5.3 Cycles, `src/puppet.py`, `src/shots.py`; painted mask `src/mask.py`.
- Shots put into their worlds: `src/comp.py`. Edit, transitions, camera: EffectCraft, `comp/film.jsx`, `render.sh`. Words: `src/lyrics.py`; Cinzel and Kaushan Script (SIL OFL 1.1).
- Song: one take from Seed Audio 1.5 (`song/`), original lyrics, moved to the picture in `src/song.py`.
- Sound effects: 28 recordings from the Epidemic Sound library through Higgsfield, licensed for this video (the files themselves are not in this repo), and synthesised hits, strings and shimmers.
- Idea: Law 25 of "The 48 Laws of Power" by Robert Greene, in our own words and story.
- Reel version (`law-25-reel.mp4`, 62 s): a 2.75 s opening, `comp/hook.jsx`, `src/hook.py`, `src/hook_song.py`. Covers: `src/cover.py`, Blender shot `cover`.
- Teaser (`teaser.mp4`, 11.4 s): `comp/tease.jsx`, `src/tease.py`, `src/tease_song.py`.
