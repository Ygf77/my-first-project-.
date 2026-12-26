# How the films in this repo are made
Read this before starting or finishing any film. The benchmark is `last-star/` (`the-last-star-v3.mp4`, `CREDITS.md`).

- **Song: Seed Audio 1.5** (Higgsfield `seed_audio_1_5`), full sung song, everything wanted written in the prompt. Several takes, keep the best, arrange it to the picture (`last-star/src/song.py`).
- **Sound effects:** recorded ones from the Epidemic Sound library through Higgsfield (`/sfx`, `search_sound_effects`, `download_sound_effect`: no credits), else Seed Audio 1.5; drums and hits by code. Made last, after picture lock. Every word on screen gets its own soft sound.
- **Edit, transitions, camera, colour: EffectCraft** (`last-star/comp/`, `last-star/render.sh`). Cuts are joined by movement and light.
- **Words of the song on screen:** level of `last-star/src/lyrics.py`. Letters arrive and leave one by one, smooth easing, motion blur, small line words with one big hero word, each word moves and is coloured by its meaning, lit by the scene, 3D depth, stands behind things in the shot.
- 3D belongs in lettering, camera and depth. In a drawn film, keep the pictures drawn.
- Seed Audio 1.5 is priced by the length of the prompt: a full song prompt cost about 5 to 7.5 credits. Quote with the exact prompt that will be sent.
- Before using another model or tool than these, tell the user and say why. Quote the price and wait for a yes before spending credits.
