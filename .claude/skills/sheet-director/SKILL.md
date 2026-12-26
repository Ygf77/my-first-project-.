---
name: sheet-director
description: Direct a consistent multi-shot AI film or anime (Kling 4.5, Firegoat, Seedance and similar) from a numbered reference sheet and a structured director's prompt. Use when the user wants an animated short, a fight, a dialogue scene, consistent characters across shots, or a long prompt with timed shots, voices and sound. Covers assets, the sheet, the prompt, takes, checks, edit, cost and the Higgsfield MCP connection.
---

# Sheet Director

Method learned from the ITOKIRI breakdown by @adilinthewildtempo (a 4-minute anime made in one chat):
https://higgsfield.ai/@adilinthewildtempo/blogs/how-to-direct-an-insane-4-minute-ai-anime-with-kling-4-5
Everything here is a restatement. Open the article for the author's own prompts; do not paste them into the user's work.

The idea: **pictures say how things look, text says what happens.** All designs sit on one numbered sheet; the prompt calls them by panel number and spends its words on place, action, camera, voice and sound.

## Order of work

1. **Story first.** Idea in a few lines, plus one or two rules that hold for the whole film ("she never speaks"). Break it into scenes with a length in seconds for each.
2. **Main character.** One batch of 4 full-body versions. Keep the one whose silhouette and colours read best. Everything else must match it.
3. **Face.** From the kept version, a second batch of 4 close-ups. Keep two: the resting face and one caught off guard. Both go into every scene the character is in.
4. **Cast and places.** Use the main picture as the style reference. One picture per person, per transformed form, per place. Check that one hand seems to have drawn them all.
5. **Sheet.** Put all of a scene's pictures on one dark sheet with a number on each: `scripts/make_sheet.py`. A new scene gets a new sheet: keep the hero and faces, swap the rest. Frames from finished shots may go on it to show how a place or a creature looks in the film.
6. **Prompt.** Fill `references/prompt-template.md`. Read the shot list before spending: every action there, in order, with its length.
7. **Takes.** Run about 3 takes of an important scene and use the best part of each. The author reports about 7 of 10 takes gave something usable.
8. **Inserts.** A shot that must be exact (a detail, a reveal) gets its own 4-5 s generation with its own small sheet.
9. **Edit.** Trim the sheet off the head, cut takes together, grade, add subtitles.

## Why a sheet

- Kling 4.5 takes up to 10 reference images, and references cannot be combined with a start or end frame. A sheet used as the start frame carries 11, 16 or more pictures in one.
- Numbers remove doubt: "PANEL 4 is the father".
- Panels can also be **storyboard frames**. For one long unbroken change (burning, melting, ageing) give 5-6 stages as panels and say they are moments of one shot, in order, with a time for each.
- Cost: the video opens on the sheet. Tell the model to hold it for a quarter of a second, then hard cut, and that the sheet never returns. Trim it in the edit.

## What makes the prompt work

- **Split into parts.** A 30-40 s generation is 2-3 parts, each with its own context, positions, first frame, shots, light and sound. Times are absolute across the whole video.
- **Input map per part.** Say which panel is what, and what to take from it ("the place only").
- **Fixed geography.** Say which side of the frame each person and landmark is on, and keep the camera on one side of the line. "The house is always on the left." Someone changes sides only by visibly travelling.
- **First frame with a meaning.** Describe the opening composition and what it should make us feel.
- **Every shot:** time range, HELD or moving, framing and angle, who is on which third, the action from start to end, the voice line, what remains at the end.
- **Cause and effect.** Attack, dodge or price paid, answer into the opening that was left. Each threat works differently, so each exchange looks different.
- **Rhythm is a wave.** Stillness, charge, release, stillness. The quietest beat sits right before the peak. After an extreme close-up, go wide. Never the same angle twice running.
- **Fastest moment is not shown clearly:** the pose before, a smear, the pose after. Flash frames only on the exact contact, with their times.
- **Body state carries over.** List injuries, clothes and what is in each hand at the start of each part and what changes, with the time. No new character picture is needed.
- **Voice in plain words.** Age and tone of each speaker once; then for each line the feeling, how it moves and where it breaks, then the exact words. Say who never speaks. Contrast is strong: kind words during a cruel act.
- **Sound as a list in order** for each part, with named silences. Say whether there is music.
- **Small acting.** Eyelid, breath, jaw, grip. State what the face never does.
- **World rule** in two or three lines: what things are made of, what happens when they break.
- **Lock what drifts.** Repeat, at the end of each part, the counts and states that must hold: how many people, one sword, hat on, which hand, no lettering.
- **Same style block, word for word, in every prompt.** Line, colour, shadow, light, frame rate feel, what it must not look like.

- **Write what should be there.** Positive wording: "the street is deserted", "screens glow blank", "she keeps walking", instead of lists of "no" and "never". Turn every ban into the picture that replaces it.
- **Draw every world first.** One picture for each place in the film, not only the first one, and look at them side by side before paying for video.

Length: the article's 22-40 s fight prompts run about 5,200-6,100 words with 19-26 shots; a quiet 23-25 s scene about 2,100-2,600 words and 6-10 shots; a 4-5 s insert 1,000-1,900 words. Long is fine for Kling 4.5. Do not assume it for other models.

## Models (checked 26 Dec 2026; check again before quoting)

| | Kling 4.5 Preview (Higgsfield) | Picsart Firegoat 1.0 / Turbo |
|---|---|---|
| Length | 3-45 s | 5-15 s, about 4 shots |
| Pictures | start/end frame **or** up to 10 references | start/end frame **or** up to 9 images, 3 videos, 3 audios |
| Naming a reference | `<<<image_1>>>` | `@image1` |
| Size | 480p draft, 1080p | 480P to 2K |
| Price | 15 s 1080p = 37.5 credits (2.5/s), 480p draft 15 | 15 s 1080P = 60; Turbo 30; Turbo 768P 15 |

- Firegoat: prefer separate references over a sheet, so the clip does not open on it. If one exact opening picture matters, use the start frame alone. Prompt expansion `none`. Fast throws and breaking objects are weak: slow them down or hide them in a cut. Keep the same block order but only the lines that matter; one 15 s clip is one part.
- Picsart Firegoat campaign: every clip must be Firegoat. Pictures and planning can come from elsewhere. Kling clips do not count there.
- The article drew characters with Soul 2.0, generated with Kling 4.5 and wrote prompts in chat.

## Higgsfield MCP

- ChatGPT: open higgsfield.ai/mcp, add Higgsfield, sign in.
- Claude: Settings, connectors or plugins, add a custom connector with `mcp.higgsfield.ai/mcp`, sign in.
- Coding agents: `npm i -g @higgsfield/cli`, `higgsfield auth login`, `npx skills add higgsfield-ai/skills`.
- In the chat: pictures with `generate_image` (batch of 4), upload the sheet with `media_upload` then `media_confirm`, price with `estimate_video_cost`, then `generate_video` with the sheet as `start_image`, then `jobs_wait`. Send the prompt word for word.
- Never spend credits without a price and a yes.

## Check each take

Face same as the panels, eyes included. Same side of frame throughout. Counts and hands right. Injuries and props carried over. Clean read of who hit whom. The pause before the peak is there. Voice has the feeling asked for. No lettering, no sheet after the first quarter second. Then decide which seconds to keep.

## Original work only

Original characters and names. Do not name a film, studio or living artist in a prompt; describe line, colour and print texture. Generators and campaigns reject protected characters and real people.
