# نُط

A 20-second vertical (1080x1920, 24 fps) multiverse short, drawn entirely in code.

- `src/shaders.js` four looks: printed comic, papyrus, brush ink, 8-bit
- `src/hero.js` character model, rig, poses, scarf
- `src/world.js` Cairo rooftops, tower and street
- `src/main.js` shot list, lettering, comic panels
- `music.py` synthesised score (144 BPM, no samples)

Render: `npm install && npm run render` writes `nott.mp4` (needs Playwright with Chromium, ffmpeg, Python with numpy).

Fonts (Lalezar, Rakkas, Noto Sans Egyptian Hieroglyphs, Press Start 2P) are SIL Open Font License; three.js is MIT.
