---
name: vidai-unlock-skill
description: Builds the Vidai Unlock channel's Tamil 2D cartoon political explainer video with the girl or boy host, infographics and a few picture cards (10%) from a voiceover and script: plans 1-2 picture sets, gives copy-ready prompts, waits for the sets, renders the MP4. Also saves video ideas with view counts when he sends a YouTube channel link or titles.
---

# Vidai Unlock: cartoon video with images

Hosts: a girl (main) and a boy, both in blue, yellow and orange. The voice decides who speaks. **Single mode** = one host leads the video. **Double mode** = two voices, both explain (guide section 1b).

Infographics, board writing and acting cartoon people carry the video. Picture cards are only for the biggest moments: **10% of the video time, never above 12%, 1 set of 10 pictures, 2 sets at the very most.** The host, charts and pictures never stay in the same place.

**Read `references/guide.md` fully before working.** It holds the style, the rule that no person or place is skipped, the scene language, the checks and the render steps. This file adds only the picture work.

**GitHub (user rule 2026-12-24):** a full copy of this skill, its old versions, every new character, place, flag and dress, and the script file are in the public repo `disnw2aa/vq-mira-7284`. All assets also stay inside this skill. Start of every video: `python3 tools/github_repo.py get WORK_FOLDER` (guide section 1). New items are saved there without asking (guide section 3b). Update this skill or the script file only when he says "update", as written in `references/UPDATING.md`.

## 1. First message (always, nothing else)
1. **Single or Double?**
   - **Single:** girl or boy? Then upload the voiceover audio and the full script.
   - **Double:** upload both voices (girl = Leda, boy = Enzo, all pieces in order) and paste the **join map** (the F1 / M1 list from the script writer).
2. Sample frames first, or direct full video?
3. Small sounds: few (default) or none?
4. Optional: channel name for the greeting and ending (default விடை Unlock, spoken "விடை அன்லாக்") and the main person's name.

Skip what he already answered. Time the voice with fast Whisper first (Single: `engine/sync.py`, guide section 1. Double: `engine/join.py`, guide section 1b). Then do guide sections 1 to 4b and plan the scenes. Say in one line which question the video carries and where it is answered; if the script does not ask or answer it, suggest 2 or 3 short lines to record (guide 4b) before the picture prompts. Do NOT render yet.

## 2. Choose the picture moments
- Number of pictures = video seconds x 0.10 / 4.5. 5 minutes = 6 or 7, 8 minutes = 10 or 11, 10 minutes = 13, 15 minutes = 20. Each stays 4 to 5 seconds, tied to spoken words.
- **Sets: 1 set (10 pictures) up to about 12 minutes, 2 sets above that. Never more than 2.** A **wide set** (4 landscape pictures for full screen) may be the second set; it is optional. With 1 set use at most those 10 pictures. For a short video still ask for 10 and use the best ones.
- Only these moments: the hook, the main person's first appearance, the biggest event or turning point, the most emotional moment, a real place that matters, the final result. Never for numbers, steps, comparisons or ordinary lines.
- **Give every picture a style, chosen by the scene** (see `references/layouts.jpg`). Never the same style and place twice in a row, at least 4 styles when there are 5 or more pictures:
  - `full` whole screen, no host, only the voice: the 1 to 3 biggest moments. Needs the wide set (w00 w01 w10 w11)
  - `duo` two pictures side by side: before / after, two people, two places
  - `tv` old TV: news, something people watched. `paper` printed page: an event that was reported. No headline text on it, ever
  - `round` circle: a person's first appearance, name pill under it
  - `card` tall white frame: everything else
- Never two picture scenes back to back. Every other person and place is drawn as a cartoon (guide section 3).

## 3. Tell the user what is needed (mandatory), in the chat only, never as a .txt file
1. One line: "Your 8:07 video needs 10 pictures = 1 set (1 set = one big image with 10 pictures). Make it 16:9 in 2K, 2752 x 1536 px."
2. One table per set: picture number (row 1 = 1 to 5, row 2 = 6 to 10), what it shows, the script line it is for.
3. One copy-ready prompt per set in its own text block, from this template:
```
Create ONE single 16:9 image that is a clean 5-column x 2-row grid of 10 separate pictures
(row 1 = pictures 1-5 left to right, row 2 = pictures 6-10). Straight pure white gutters (about 8 px)
between pictures and around the edge. Every picture is a PORTRAIT frame (about 2:3), same size, no borders,
no captions, no text, no logos, no watermarks, no UI elements.

IMAGE SIZE: 16:9 landscape, 2K resolution (2752 x 1536 px). Each of the 10 pictures is about 540 px wide x 756 px high, all exactly the same size.

STYLE (same for every set): colorful digital illustration with clean comic-style outlines,
warm saturated colors, soft dramatic light, rich detail and texture, Tamil Nadu / Indian setting,
friendly and respectful tone. People look like stylised illustrated characters, NOT photorealistic.
Faces clear and centered in the upper 60% of each frame.

PICTURES:
1. <who or what, setting, expression, action>
...
10. ...
```
   For the wide set (only when full-screen moments are planned) use this second prompt:
```
Create ONE single 16:9 image that is a clean 2-column x 2-row grid of 4 separate pictures
(row 1 = pictures 1-2, row 2 = pictures 3-4). Straight pure white gutters (about 8 px) between pictures and
around the edge. Every picture is a LANDSCAPE frame (16:9), same size, no borders, no captions, no text,
no logos, no watermarks, no UI elements.

IMAGE SIZE: 16:9 landscape, 4K (5504 x 3072 px) if possible, otherwise 2K (2752 x 1536 px). All 4 pictures exactly the same size.

STYLE: <the same style text as the first set>. Wide scene, main subject in the middle, calm area at the top.

PICTURES:
1. <who or what, setting, expression, action>
...
4. ...
```
4. Sizes to tell him: full set 2752 x 1536 px, smallest that stays sharp 2450 x 1380 px, each picture about 540 x 756 px, on screen about 460 x 650 px. Wide set: 4K 5504 x 3072 px is best (each about 2740 x 1530), 2K also works but looks a little softer on the full screen. Choose 16:9 and 2K in the image tool too, upload the original file, not a screenshot or a WhatsApp copy.
5. Say: "Generate each set as ONE image and upload all sets here. Then I will build the video." Then STOP and wait. If he uploads only some sets, make the parts whose pictures arrived and say which set is missing.

Prompt rules: one clear subject per picture, simple background, no text inside. Real public figures only as a stylised illustration, never a photo-like picture of an event that did not happen. Describe the main person the same way in every set. No pictures of real private people.

## 4. When the sets arrive
1. `python3 engine/cut_tiles.py tiles2 a=setA.png w=wideSet.png b=setB.png n1=single.jpg`. It cuts 10 pictures per set (4 from the wide set) and sharpens them. Names: `a00 a01 a02 a03 a04` = row 1, `a10 a11 a12 a13 a14` = row 2, wide set `w00 w01` and `w10 w11`. If it reports an error, tell the user which set is wrong and what to change.
2. Look at `tiles_sheet.jpg` and match every picture to its line by what you really see, not by the plan. Red names are small sources that will look soft: say so.
3. Add them in `scenes.py`:
```
IMGS.update({4: [('a00', 'S4', 'S6', 'round')], 19: [('w00', 'S19', 'E20', 'full')], 32: [('a12', 'S32', 'E33', 'duo'), ('a13', 'S33', 'E33', 'duo')], 41: [('b03', 'S41', 'E42', 'tv')]})
# first phrase of the scene : [(picture, in, out, style[, (x, y)])]     style: card duo tv paper round full
```
- Places come with the style (written for a host on the left): card (1570,520), duo (985,480) and (1500,505), tv (1340,500), paper (1420,550), round (1430,510). `side='R'` in `Sc(...)` moves picture and host to the other side. A fifth value `(x, y)` sets another place.
- While a picture shows, pills, icons, badges and infographics move into the free space between host and picture and wrap by themselves. A pill written straight under a picture stays there as its name. With `duo` put pills under the pictures (y 870 to 895). Host x 330 to 380, infographics `'w': 680` or less.
- `full` hides the host and people; heading and pills stay on top. A tall picture used as `full` is shown in the middle on a soft background, so prefer the wide set.
- `env`, `fort`, all flag items, `stamp`, `glass` do not make room by themselves: keep them clear of the picture.
- Change the picture as soon as the topic changes.

## 5. Check, render, deliver
Guide sections 9 and 10. In the sample frames show the freshly made people and places. `analyze.py` must show pictures at 12% or less. Also tell him which pictures were used and which were left out, that he needs the rights to any real photo, and to mark realistic AI content when he uploads to YouTube.
If he later replaces pictures: cut them again, change only `IMGS`, run analyze, render again.

## 6. Idea list (only when he sends a channel link, titles or ideas, or asks for topics)
This has nothing to do with making a video: do not ask the questions of section 1 for it.
- **The list is only on GitHub:** `records/content-ideas.csv` in `disnw2aa/vq-mira-7284`. Read it from there every time with `python3 tools/ideas.py list`. Never write ideas into this skill or into the script md file.
- **He sends a YouTube channel link:** open its Videos page in his connected browser, scroll to the end and read titles, views and descriptions as page text (JavaScript or page text, not screenshots: they cut the text). Take the exact view count from each video page.
  1. Keep only videos with **more than 50,000 views**, or the limit he names.
  2. Write a short brief of 1 or 2 lines in our own words.
  3. Save them: `python3 tools/ideas.py add rows.json`, one row = `["Not done yet", "title", "short brief", "view count", "channel name"]`. **The view count is always saved.**
  4. A title that is already in the list: only bring its views up to date with `python3 tools/ideas.py views "title" 583000`.
  5. Show him a table with views and titles, and say how many were saved.
- **He sends titles or ideas:** save them the same way, views only if he gives them.
- **He asks for topics:** read the list, highest views first, and follow section 14 of the script file (`skills/script-writer/vidai-unlock-script-writer.md` in the same repo).
- Saving needs `add_repo` (owner disnw2aa, repo vq-mira-7284, access `push`) first. Say "saved" only when it prints `uploaded to GitHub`.
