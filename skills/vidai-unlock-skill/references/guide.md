# Shared guide (house style, scene language, checks, render)

Look at `references/backgrounds.jpg`, `references/infographics.jpg` `references/boards.jpg`, `references/hosts.jpg`, `references/dresses.jpg`, `references/dresses_double.jpg`, `references/dresses_everyday.jpg`, `references/people.jpg`, `references/actions.jpg` and `references/effects_icons.jpg`, `references/flags.jpg`, `references/party_flags.jpg`, `references/layouts.jpg`, `references/mystery.jpg` before planning the scenes.

## 1. Set up
1. Make a fresh folder, for example `work_<topic>/`. Run `python3 tools/github_repo.py get work_<topic>`: it copies this skill's `engine/` folder into it, adds the items saved on GitHub, compares the skill versions and prints the mistakes list. If it says DIFFERENT, ask him which version to use. Go through the CHECK lines. The saved people and places are only on GitHub: if it cannot be reached, try again, then tell him in one line and draw what is needed. Never edit engine files for one video: everything for the video goes in `scenes.py`, new people, places and other items go in `engine/saved/` (section 3b).
2. `pip install --break-system-packages pillow numpy opencv-python-headless fonttools` if one is missing. ffmpeg is needed. Pillow must have raqm (`python3 -c "from PIL import features; print(features.check('raqm'))"` prints True), otherwise Tamil letters break: stop and fix that first.
3. Save the script as UTF-8 `script.txt`, one paragraph per line, the same words as the audio. Then:
```
export VID_AUDIO=$PWD/voiceover.wav VID_SCRIPT=$PWD/script.txt VID_PHRASES=$PWD/phrases.json VID_SCENES=$PWD/scenes.py VID_TILES=$PWD/tiles2
python3 engine/render.py prep INPUT_AUDIO     # mono wav + the 0.1 s gap at the start (do not add the gap again)
python3 engine/sync.py                        # TinyASR (fallback: fast Whisper): phrases.json with the exact start, end and word times
```
Every new shell call needs the exports again: keep them in `env.sh` and run `. ./env.sh`.
4. **Exact timing with TinyASR (always, before planning scenes).** TinyASR (`tiny_words.py`) is the main tool: about 15 s for 6 minutes of voice. If it fails or a big piece of the script is not heard, `sync.py` goes back to fast Whisper by itself; the line "made with" says which one did it. `STT=whisper` in front forces Whisper. The fallback uses the faster-whisper and the turbo model that are already installed. **Never install or download them again when they are there**: it checks by itself and installs only what is missing.
   - The script is known, so the tool only has to find when each script word is spoken (Whisper: about 4 minutes or more for a 12 minute voice on 2 cores). The result is saved in `whisper_words.json`, the next run takes seconds.
   - A word after a pause starts when the voice starts, not in the silence before it. So nothing on screen comes early or late.
   - It lists lines to LISTEN to: the voice may say something else than the script. Fix `script.txt` to what is really said and run it again. If it says ERROR, the audio and the script do not match: tell the user, do not plan scenes.
   - `align.py` (pause detection only) is the last fallback, when TinyASR fails and Whisper cannot be installed. Then say so to the user.
   - Every picture, number, chart part and heading gets the anchor of the word that says it (`T12.3`), not only the start of the line.

## 1b. Double mode: two voices (only when the user chose Double)
Single mode never uses this section. Everything else in this guide is the same for both modes.
1. Save the join map as `join_map.txt`, exactly as he pasted it. One line = one paragraph with 2 to 4 sentences (older maps: one sentence per line, that works too). One turn after the other: `F` = girl, `M` = boy. `both` = both hosts in the frame here, `new` = a new topic starts.
```
F1 both | first paragraph of the girl
next paragraph of the same turn
M1 | first paragraph of the boy
F2 new | ...
```
   If he sends no map, only a script that shows who says what, write the map yourself. If nobody can tell who says a line, ask him.
2. Set the same `VID_...` exports as in section 1, then run (instead of `prep` and `sync.py`, never after it):
```
python3 engine/join.py join_map.txt --girl leda.wav --boy brio.wav --check     # only checks
python3 engine/join.py join_map.txt --girl leda.wav --boy brio.wav             # joins. A voice in pieces: --girl leda1.wav leda2.wav
```
   - TinyASR (fallback: fast Whisper) matches each voice only with its own lines. Doubtful lines are heard again and written down. Then each turn is cut in the silence, put in order, made equally loud, with a short pause between turns: 0.2 s, 0.15 s after a question, 0.3 s after "...", 0.36 s before a new topic. Long silences inside a turn are cut to 0.4 s; no word is touched. He asked for these little gaps. `--pause 0.8` makes all of them shorter, `--pause 1.3` longer, only when he asks.
   - It writes `voiceover.wav` (0.1 s gap included), `script.txt`, `phrases.json`, `turns.json`. The times are exact.
   - **LISTEN AND RECORD AGAIN:** tell him the voice, the turn number and the line, and stop. Do not plan scenes with a missing, doubled or swapped line. If the tool only wrote a word differently and the line is there, go on and say so.
   - If one voice is more than 12% faster it says so. `--speed-boy 1.05` helps a little; 0.92 to 1.08 only.
3. Top of `scenes.py`: `HOST['who'] = 'duo'`.
   - `HS(...)` = **one host**: the one who speaks in this scene, chosen by the voice. Start a new scene where the turn changes.
   - `*DUO()` = **both** in the frame, girl left, boy right, content in the middle (x 700 to 1220). `*DUO(swap=True)` changes the sides, `*DUO(near=True)` puts them side by side on the left with the content from x 1000. Faces for one of them: `*DUO(girl=dict(face='shocked'), boy=dict(faces=[('S9','happy')]))`.
   - Only the one whose turn it is moves the mouth and is a little bigger. The other one listens, blinks and nods by himself.
4. **Both only where it fits, about 30% of the video:** the places marked `both` in the map: welcome, handing over a topic, talking to each other, a surprise, a guess game, comparing two sides, the answer, the ending. A big chart, map, board or picture = only the speaker.
5. Give the listener a fitting face (surprised, worried, happy). Never let one of them smile while the other tells about a death or a loss.
6. Never let one host stand for one party, also not with colours or flags beside him.
7. **Different colours for the two** (he asked for this, so viewers tell them apart at once): both wear the same kind of dress, but after the opening the boy's has another colour (orange jacket, green silk shirt, green raincoat ...; `references/dresses_double.jpg`). The engine does it by itself in Double mode (`add2` in `vid_dress.py`). The opening and the thank-you ending keep the matching pair. A new dress you make needs its own `add2` colour for the boy.
   The dresses follow the scene for both together. The thank-you ending shows both in the blue and gold silk by itself.
8. Double videos are also made in full directly (user rule 2026-12-28). A sample of about 1 minute only if he asks for it.

## 2. The mix (measured by analyze.py)
| Screen time | Target |
|---|---|
| Infographics and board writing | 50% (47-60%, user rule 2027-01-01: 43% was too low) |
| Pictures | **about 11%, never above 13%**: 20 pictures in 12 to 15 minutes (SKILL.md section 2) |
| Cartoon scenes (host, people acting, effects) | 40% |

- On-screen text: **75% Tamil, 25% English**, counted in words, numbers not counted. Allowed 68-85%.
- Tamil is short spoken Tamil, 2 to 4 words ("மக்கள் மனசு மாறிடுச்சா?"), never a full sentence or bookish Tamil. English is for names, party names, and words everybody says in English (CM, Vote, Election, Plan, Phone).
- Every word and number on screen must be in the script. Below 1 lakh or in infographics write the full number (₹6,32,000). In cartoon scenes use லட்சம் / கோடி for 1 lakh and above.

## 3. Nobody and no place is ever skipped
Before planning, read the script line by line and make four lists. This is mandatory, and `analyze.py` checks it.
1. **People:** everyone the script names or describes (a politician, "ஒரு பாட்டி", a nurse, a crowd). Write `PEOPLE_IN_SCRIPT.update({'பாட்டி': 'grandmother', ...})`. Use a ready person when one really fits. If nobody fits, **make the person fresh** with `man()` or `folk()`: age, body, hair, clothes and colours from the script. Every person gets a different look.
2. **Places:** every place the story goes to. Write `PLACES_IN_SCRIPT.update({'அணை': 'dam', ...})`. Use a ready background only when it really is that place. If not, **draw it fresh** with `newbg()` and the kit in `engine/vid_kit.py`. Never replace a missing place with a similar one or with a plain wall.
3. **Objects:** every thing a line is about (umbrella, ration card, tractor). Write `OBJECTS_IN_SCRIPT.update({'குடை': 'umbrella', ...})` with the icon, drawing or prop name you used. If it is not in the icon list, draw it with `newicon()`, or as an `extra` in a person's hand.
4. **Flags:** every country, party or group whose flag helps the line. Write `FLAGS_IN_SCRIPT.update({'அமெரிக்கா': 'us', 'தவெக': 'TVK', ...})` and show it with a flag item (section 6b). A party that is not saved: look its latest flag and symbol up on the web and make both.
Never drop a line, a person or a place because it is not in the engine. If something truly cannot be drawn well, tell the user which one and what you used instead.

```
man('fisherman', skin='#7f4a2b', style='curly', dress='lungi', c1='#f3ecd8', c2='#c8453a', c3='#ffe08a', stache=1, w=.94)
folk('nurse', skin='#b87c52', style='bun', dress='churidar', c1='#ffffff', c2='#7fc8e0', c3='#d63a4a', sc='#ffffff')
```
- man style: short curly bald crop (also `towelhead='#..'`, `helmet='#..'`, `capc='#..'`). dress: shirt tee kurta veshti (`bare=1` = no shirt) lungi blazer (`tie='#..'`) coat police schoolboy gown.
- woman style: plait two bun lowbun open pony bob towel, front: part side bang. dress: saree farm churidar kurti school coat police blazer gown.
- both: c1 main cloth, c2 second cloth, c3 border, sc sleeve, sleeve='long', w body width .85-1.3, leg and tor length (child: leg=110, tor=100, head=.94, child=1), old=1, stache beard glasses watch shawl shoulder (towel) jasmine bindi ear jimiki chain bangles, prop: bag pack books pad mic stick pot baby kid_ball, extra=function(p, L, hs).
- Real people: a simple respectful cartoon with a name tag that suits age, hair and usual clothes, never an exaggerated or mocking face.
- **How a real person looks: find it yourself, never ask him for a photo.** Do it for every real person before planning the scenes:
  1. Image search with name + party or job, and web searches for age, hair, moustache, beard, glasses, usual clothes. Try the web page and picture of 2 or 3 good sources (assembly, Election Commission, big newspapers), and his connected browser when there is one.
  2. Draw from what you really found: hair colour and shape, moustache, glasses, build, clothes. For an old story use the look of that time.
  3. If the pictures cannot be opened, draw with the facts found in text, keep the rest plain, and go on. Never guess a special feature. Say in one line at delivery what could not be checked. Do not stop the work and do not ask him to send a photo.
  4. Never download a photo of a real person from the web into the video or the thumbnail: only look at it and draw.

```
def dam(c):
    K.sky(c, 'day', (300, 170)); K.hills(c, 420, '#8fb58a', 2); K.dam(c, 806); K.sea(c, 760, 830); K.ground(c, 830, 'grass')
newbg('dam', dam, outdoor=True, tex='canvas')        # tex: grain canvas halftone brush
```
Kit parts (K.): sky wall ground hills tree bush rocks palm hut heads board building shop window door shelf table bed lamp sea boat car auto pump well dam solar tower bars_cell machine crates. Read `engine/vid_kit.py` for their numbers. Add your own shapes with `c.p c.r c.e c.l c.glow`. A good fresh place has a sky or wall, a ground, 3 or more clear objects that say what the place is, and a calm middle for charts. Render it once and look before using it: remake it if it looks plain. `example/fresh.py` is a working example.

## 3c. Faces of the main leaders (user rule 2027-01-02)
**Saved = used as it is. A prompt only for a new main leader.** Main leader = a person of the title, or one who is on the screen in many scenes. Everybody else is drawn in the old way (`man()`, section 3).
1. Look at the saved people that `get` printed. Vijay = `vijayface` (white shirt) and `vijayfaceb` (black coat); only black and white clothes, take turns. Kamal Haasan = `kamalface`. Every other saved leader (`eps`, `stalin`, `seeman`, `annamalai` ...) stays as he is: no new prompt, unless he asks for it.
2. A new main leader without a saved face: look him up on the web (section 3, "How a real person looks"), fill the LOOK line, and give him this prompt in its own copy box, together with the other picture prompts:
```
Create ONE single 16:9 image, 2K resolution (2752 x 1536 px): a clean 4-column x 2-row grid with 8 heads of the SAME man, a cute 2D cartoon version of <NAME, Tamil Nadu politician>.

LOOK (same in all 8): <hair, forehead, eyebrows, moustache or beard, skin tone, glasses, age, one special feature>. He must be easy to recognise, but friendly and cute.

POSE: every head looks STRAIGHT at the camera. Full front view. Both eyes on one level line. Both ears visible equally. Nose, lips and chin exactly in the middle. NO tilt, NO side view, NO half turn.

HEAD ONLY: cut cleanly along the jaw and chin. No neck, no collar, no shoulders, no body.

EXPRESSIONS:
Row 1: 1 normal calm face, 2 soft closed-lip smile, 3 happy smile with a few teeth and OPEN eyes, 4 proud confident look
Row 2: 5 worried, 6 angry, 7 shocked with a small open mouth, 8 normal face with eyes closed (blink)

STYLE: clean 2D vector cartoon, thick dark brown outline, flat colours with soft simple shading. Not a photo, not 3D.

LAYOUT: plain pure green background (#00FF00) everywhere, all 8 heads the same size, each in the middle of its box, with empty green space around it. No green on the face. No grid lines, no text, no logo, no shadow on the background.
```
   Green clothes do not matter (head only). For a woman write "woman" and name hair, bindi and earrings. Never a laugh with closed eyes: he did not like it.
3. When the sheet is here: `python3 engine/cut_heads.py SHEET name`, look at `heads_name.jpg` (straight, in the middle, no green edge, no neck; `--eyes` turns a tilted head). Then save the person: `man('nameface', dress='veshti', c1=.., c2=.., c3=.., style='none', hair='#..', skin='#..', w=1.06, head=1.03, headfn=VP.headface('name'))` in `engine/saved/person_nameface.py`. Skin = the colour of the face. The head is about as wide as the shoulders, never bigger (Vijay's first head was too large). Look at one still beside the host.
4. If he does not send the sheet, draw the leader yourself in the old way and go on.
5. **The face pictures (`engine/heads/`) are private:** they are only in the skill file that he saves, never on GitHub (the tools leave them out). So after a new face: tell him in one line that it stays for the next video only with a skill file made by an update, and offer the update. Say "face pictures are missing" when `get` does not list them, and use his older saved look (`vijaytvk`, `kamalhaasan`) until he sends them.

## 3b. Save everything new, by yourself (user rule 2026-12-24)
Every new person, place, icon, flag, symbol or dress goes in its own small file in the work folder: `engine/saved/<kind>_<name>.py`, kind = person place icon flag symbol dress. The engine loads it by itself, so do not write it in `scenes.py` too.
```
# place | dam | a dam between green hills with water
def dam(c):
    K.sky(c, 'day', (300, 170)); K.hills(c, 420, '#8fb58a', 2); K.dam(c, 806); K.sea(c, 760, 830); K.ground(c, 830, 'grass')
newbg('dam', dam, outdoor=True, tex='canvas')
```
- First look at the saved items that `get` printed: use one again when it really fits. In one series of videos a person keeps the same look. Do not change an old item for a new video: make another name.
- A dress: `newdress('name', girl=dict(...), boy=dict(...), boy2=dict(c1=..., sc=...))`.
- After the stills look good: `add_repo` (disnw2aa/vq-mira-7284, access `push`), then `python3 tools/github_repo.py save work_<topic> "dam, nurse"`. Do not ask him. Say it is saved only when it prints `uploaded to GitHub`. If it cannot upload, tell him in one line and send the video anyway.
- The repo is public: only these drawing files go up, never his voice, script, video or photos.
- **Mistakes list:** when he corrects something that could happen again, ask once "Save it in the mistakes list?" and then run `python3 tools/github_repo.py mistake "what went wrong" "what to check next time"`.

## 4. Story formula
1. HOOK, first 20 s. **In the first 3 seconds** the host shows one strong emotion (`face='shocked'` or worried, happy, angry) with one big question on screen. Then the **mystery object** (section 4b) with "?" and the line that says the answer comes later. Something moves in the first second.
2. COMING UP: `coming` with 3 or 4 circles that tease the story.
3. GREETING: short, host waves, channel name.
4. BACKGROUND, then 3 to 5 PARTS. Each part starts with a short title card, has one idea per scene, and ends with a small question that pulls to the next part. Flashbacks use `cine` + `year`.
5. TURNING POINT: `stamp`, `fort` crack, `beforeafter`, `domino` or `tug`.
6. RESULT: numbers as infographics.
7. ANSWER: the same mystery object opens while the voice gives the answer, with `confetti` only when the news is happy.
8. LESSON in 3 points, then OUTRO (question for the comments, like, subscribe).

Creativity rules:
- For every line ask "what would this look like as an object?" before choosing text. Price rise = `thermo` or `coins`; two rivals = `tug` or `scale`; hidden reason = `iceberg`; chain of problems = `domino`; loan trap = `cycle`; investigation = `evidence` on `corkboard`; a journey = `road`; growth = `rocket`.
- Something new appears every 3 to 5 seconds, one thing at a time. Never an empty wall or two small things on a big empty screen.
- **Give people time to see it (user rule 2026-12-26: in the Kolathur video half of the finished charts were gone after 2 seconds and he could not read them).** `analyze.py` checks this (`TOO QUICK`, line `SPEED`):
  - Chart: after its LAST part has appeared it stays 2.5 seconds or more, 3.5 seconds with 3 or more rows and for maps. Board: 3 seconds after the pen has finished. An important number may stay longer. Never below these times (user rule 2027-01-01: half a second shorter than before, so that it does not feel slow).
  - Text: short (1 to 3 words) 2 seconds or more, longer 3 seconds or more. At most 4 texts and the heading in one scene.
  - Scene length by what it holds: hook (first 20 s) 4 to 6 s, simple scene 6 to 9 s, sad or strong feeling 8 to 12 s, chart, map or board 10 to 14 s. Mix them; **about 84 scenes in 12 minutes, 105 in 15 (about 7 in a minute, the Seeman video had 6.6; user rule 2027-01-01: slightly more shots than before, the video must not feel fast).** The reading times above always come first: make more shots by cutting long talking scenes, never by cutting a chart.
  - Too little time? Start the chart earlier in the voice, let the scene run over the next phrase, or show fewer rows. Never squeeze it.
- **A chart never waits for nothing.** Every part comes on the word that says it. When the voice goes on to a new point, the finished chart leaves after its minimum time. If it must stay, the host reacts or a `mark` ring shows the key number.
- **Longer is not still.** While a chart or board stays, something small happens every 3 to 4 seconds: the engine adds a light over the finished chart by itself; you add a `mark` ring round the key row when the voice says it, a new face or pose of the host, or a pill. Nothing may cover, cut or shake the text. `analyze.py` warns for `SLOW` and for a scene that is long in one place.
- Use at least 12 different infographic types in a video of 8 minutes or more, no type more than 3 to 5 times, and never the same type twice in a row.
- **The place comes from the words of the line, never for variety (user rule 2027-01-01, strict: no irrelevant backgrounds).** In the Seeman video a cargo ship, a desert, space, a jewellery shop and a waterfall stood behind political lines. Ask: what place does this line talk about? If none, use a place of the story: party office, stage, rally, assembly, polling booth, street, village, press meet, news. Repeating a right place is better than a new wrong one: change the time of day, the people, the size of the shot. `analyze.py` stops every other place unless the line has a word for it: fill `PLACES_IN_SCRIPT` (word: place) or write `Sc(..., why='கோர்ட்')` with the word of that line. Never write a false `why`. About 8 or more different places in 8 minutes, the same place in 2 neighbouring scenes at most, `wall` `paper` `sunburst` at most 10%, any other at most 25%. Add `@morning @evening @night` for a fresh look of an outdoor place.
- Card colours, palettes and textures change by themselves. Party or brand colours must be right, so always write those colours yourself in the row.
- Change the transition when the place or time changes: `slide` next topic, `iris` into a story, `flash` for a reveal, `up` for a new part, `fade` for the rest. Use `punch` on 1 key word in some scenes, not all.

## 4b. One secret from the start to the end (`analyze.py` makes this an error)
Every video over 2 minutes has ONE big question. It is asked in the first 25 s, teased in the middle, and answered in the last 30%.
1. Before planning, find in the script: the line that asks it and the line that answers it. Write `MYSTERY.update(question='S3', answer='S80', text='விலை ஏன் ஏறுது?')`.
2. **If the script has no question at the start, no answer at the end, or no reminder in the middle, tell the user before planning** and give 2 or 3 short spoken Tamil lines he can record, with the place for each. Do not invent an answer: it must come from the script. Without new lines, use silent returns with a hint that repeats words already said.
3. Choose the object from the topic, and not the same one as in the last video: `box` (money, gold, business secret), `envelope` (numbers, results, politics), `photo` (who is this person or what is this thing), `door` (a place, a decision, the future), `jigsaw` (several reasons that build one answer).
4. It returns 1 time in videos under 4 minutes, 2 times under 10 minutes, 3 times above. Every return has a **new** hint, true and a little bigger than the last: "சின்ன எண்", then "மூணு இலக்கம் இல்ல". A hint never gives the answer away.
5. It opens once, on the word that gives the answer, and that scene gets the space: nothing else big on screen.
```
('mystery', 'box', (1300,560), 'S3', None)                                                              closed, first time
('mystery', 'box', (1300,560), 'S30', None, {'shake':'S30+0.5', 'hint':'இது காரணம் இல்ல', 'hint_at':'S31'})   comes back
('mystery', 'box', (1300,560), 'S79', None, {'open':'S80', 'reveal':'Dollar\nவிலை'})                         opens
```
`jigsaw` also takes `'pieces': (2,4)`: 2 pieces are there, up to 4 come in at hint_at; 9 = full. `scale` changes the size. The object needs about 520 x 400 px, the open box and envelope 520 x 560: keep y 530 to 560, closed and open. The hint sits under the object, about 220 px below y.
See `references/mystery.jpg`.

## 5. Look
- **Two hosts. In Single mode only one leads a video** (Double mode: section 1b). Write it at the top of `scenes.py`: `HOST['who'] = 'girl'` (female voice, the main host of the channel) or `HOST['who'] = 'boy'` (male voice). `HS(...)` is always the chosen host.
  - girl: long open hair, small bindi, blue kurti, yellow dupatta, orange flower and shoes. No lipstick, no heavy makeup, no badge.
  - boy: puffed-up hair, blue jacket, plain yellow T-shirt, orange shoes. No badge.
  - Never change their hair, clothes or colours from video to video. Blue, yellow and orange are the channel colours.
- **Nothing stays in one place** (`analyze.py` makes this an error): the host, the charts and the pictures change their place from scene to scene. See `references/layouts.jpg`.
  - **side='R'** in `Sc(...)` turns a scene around: host right, content left. Write the scene as always (host x 250-520, content centre x 1100-1400); the engine moves everything and keeps the left-to-right order of the content. Never the host or a chart in the same place 3 scenes in a row.
  - Host in the middle: `HS(960, shot='small')` with content on both sides (centres near 440 and 1480).
  - **shot**: `'close'` = big face for a shock or a big question (x 420, content from x 960), `'small'` beside a big chart or map, normal for the rest. A close-up in the first scene is a strong hook.
  - **enter**: `HS(340, enter='walk')`, `'up'` (pops up), `'peek'` (looks in from the edge first). `move=(620,'S9',.8)` walks to the chart. About once a minute, not in every scene. She stands still while a number is read.
  - `desk=True` or `desk='செய்தி'` = news desk in front of the host. `sit='chair'` for a calm story part.
  - **Without the host** (section 5b): story people and leaders may act alone; at most 20% of the scenes show nobody at all (only a chart or picture). Lip-sync needs no host.
  - Charts: `(x, y)` changes too: right, left (side='R'), middle (host small or voice only), higher or lower, but never into the bottom 20%. They already come in from a different side every scene.
- The host talks with lip-sync and is already drawn 16% bigger.
- **Double mode uses section 1b, not this line.** Only when ONE finished recording already holds both voices: the script must show who says each line. Add both, each only talks in his own lines: `HS(300, lines=[('S1','E3')])` and `('boy', 620, None, True, None, {'scale':1.16, 'lines':[('S4','E6')]})`. If the script does not show it, ask the user.
- In a one-voice video the other host may appear as a silent partner who reacts, now and then.
- **The face follows the story.** The host never keeps one face all the time: question = worried or shocked, good news = happy, injustice = angry, loss = sad. Use at least 4 different faces in a normal video.
- People ready to use: see `references/people.jpg`. People in a story **act**: they walk in (`slide`), give money, vote, clap, sit, cry. Use at least 6 different people in a video of 8 minutes or more, women and men, young and old. A group is 3 to 5 different people, 200 px apart.
- Faces must match the line: `face` normal happy sad angry shocked worried crying, and `faces=[('S14','sad')]` to change on a word. For the host: `HS(300, face='worried', faces=[('S14','happy')])`.
- Name tags with `name='அண்ணா'`, for named people the first time they appear. The engine puts it near the head.
- Headings at the top (y 100), in changing styles (section 5b, point 8). **Nothing to read below y 864** (section 5b). At most 4 text pills at once. **Every text is easy to read on a phone (user rule 2027-01-01): on the screen at least 42 px high, numbers and % in a chart at least 54 px, better 60 to 90.** The check counts the size of the chart too (`TINY TEXT`): use shorter words, fewer rows or a bigger chart, normally scale 1.1 to 1.3.
- Sad events: `rain` or `night`, black `ribbon` icon, neutral words, no sound, no confetti. Nothing graphic.
- Real people are simple cartoons with a name tag. No invented quotes, no mockery. `paper` and `breaking` carry our own summary line only: never a real newspaper or channel name, never a fake headline or quote. `chat` is for imaginary people only.
- Treat all parties the same way: same style, same size, no insulting symbols. **The pose `give` holds cash: never use it for voters, party workers or a polling booth.**
- Use the user's pictures exactly as he sent them. If something looks wrong in one, tell him, do not repair it yourself.

## 5b. Story look (user approved 2026-12-31). Where an older line says the opposite, this section wins
He compared the same minute old and new and chose the new one. **It only improves: charts, maps, boards, characters, places, dresses and pictures stay as they are.**
**Strict**
1. Nothing to read in the bottom 20% (below y 864): the YouTube time line is there. Charts, maps and boards move up, their design stays.
2. Text never covers a face.
3. The screen is bright. Night and sad scenes may be darker, but faces and text stay clear. Use day places when the script does not say night.
4. **Real leaders are never shown doing something that did not happen.** A picture that everybody sees as an example (two brothers on a road) is fine; two real leaders shaking hands, bowing or meeting when it did not happen is not.

**Guides (the story decides, nothing is forced)**
5. **The host is the face of the channel:** opening, questions, charts, hints, reactions, ending. On screen about half of the time and back within 20 to 30 seconds. The host can stand inside the story scene.
6. **Leaders act, and their size changes (user rule 2027-01-01): in about half of their scenes the same size as the host, `LD(..., shot='same')`, in the other half bigger.** Big for a strong line: `LD('seeman', 430)` = half body, `LD(..., shot='full')` = whole body, `shot='mid'` for two or three people. `analyze.py` prints `LEADER SIZE`. Then name, pose, `nod=['S12']`, `slide`, `move`, `face`. A walk only where it looks natural.
7. **The picture matches the words.** The most important thing of the line is big on the screen: in the test a small lorry far away spoiled the main moment, he wanted it big. Objects face the way they move (`flip:lorry`).
8. Text: every style has its own job, 1 or 2 styles in a scene, 1 or 2 texts at a time, size 56 to 92. The box comes in .25 s (never faster), the *key word* pops a moment later. Anchor the text on the word the voice says.
   - `pl` dark box = the main words, not more than 3 scenes in a row. `lb` cream = names, dates, places.
   - `big` red, or `'yellow'` at the end = only the 3 to 5 biggest moments of the video: a shock, a result, a big number.
   - `word` white on a blue box = one strong or sad line. **Every text has a solid box (user rule 2027-01-01): letters directly on the place were hard to read.** No text or chart half over a board of the place (shop name, party office): move it, cover the board fully, or take a place without letters.
   - `say` speech bubble over the speaker's head (`'l'` or `'r'` = side of the tail) = the host's question or reaction. **A real leader gets a bubble only with words he really said.**
   - `old` torn paper = an old story or news of the past. Our own words, never a fake headline.
   - **Not one colour and style in the full video (user rule 2027-01-01, `analyze.py` stops it):** the old yellow heading `tag` (and `p` in gold) in at most 1 of 5 scenes and never 2 scenes in a row. The other scenes take the style that fits the line, or no heading when the picture is clear by itself. At least 5 of the 6 styles in every full video, no main style in more than about half of the texts. No new colours and always the same font: it must look like one channel.
   Old `p` pills are fine for small extra words, not next to `pl`. Keep `pl` and `lb` clear of pictures yourself.
9. **The camera stands still in most scenes.** `cam='slow'` = a very light zoom (3.5%) in about 1 of 4 scenes (15 to 28%): a long talk, a sad or serious line, the wait before an answer, a place where nothing else moves. Never with a chart, map or board, never two scenes in a row, not where a leader or object already moves (user rule 2027-01-01: not in the full video, but sometimes like the old one). The stronger moves `cam=(...)` only for a feeling, a big reveal or a new place: `cam=('S12', 1.1, x, y)` goes slowly nearer from that word, `cam=('wide', 1.16, 960, 480)` opens a place. About 8 to 12 of these in a video of 12 minutes or more, on strong moments (somebody stands up, a shock, a result), so that it is not boring; texts and charts stay still, only the place and the people move (user rule 2027-01-01).
10. Special light `light=[('glow', x, y, 420, 'S12')]` or `('spot', x, 260, 'S12')` only for 2 to 4 big moments of a whole video, so that it stays special.
11. **Mix wide, middle and close (user rule 2027-01-01: not always zoomed in, many things on the screen too).** `analyze.py` prints `SHOT MIX`.
   - Wide, about 40%: the whole place, full bodies, 3 to 5 people or things (crowd, road, lorry, buildings, `crowd=860`). The screen looks rich, not like an empty road. A new place starts wide. The main thing of the line is still big and clear. Only 1 or 2 texts.
   - Middle, about 40%: 1 to 3 people with a chart, picture or object.
   - Close, about 20%: a half body `LD`, or the host with `shot='close'`, for anger, shock or a strong line. Never more than 2 in a row.
12. **Hook: the main people of the story are on the screen in the first 3 seconds**, with the host between or beside them, in a place that fits the first line. Numbers stand over the person they belong to.
13. **No lonely chart.** A chart is big, or the leader or the object it is about stands beside it.
14. **Every chart says something true and clear from the script.** No chart only for decoration, no numbers without a meaning (`scale` writes a number only when you give it as a third value). The years or names stand under the numbers.
15. **No empty "..." bubble.** Use `say` with real words, or nothing.
   **Infographics in every part, not only where numbers are (user rule 2027-01-01).** Never more than 20 s without one in the first 2 minutes, never more than 30 s later (the opening of the mystery counts as one); `analyze.py` stops it with `NO INFOGRAPHIC from ... to ...`. Plan it before the scenes are written: go through the script part by part and give every part its charts first. Story lines without numbers get one too: two sides or a split party = `vs`, `tug`, `flow`; a day with many events = 3 steps in `flow` or `timeline`; somebody who changes sides = `beforeafter` or `cards`; an order, a list or reasons = `clip`; a date = `cal`; a place = `map`; cause and result = `domino`. The leaders stand beside the chart and keep acting. A sad or very strong moment may stay free, inside these limits. It is never decoration: point 14 stays.
16. **No blank moment (user rule 2027-01-01).** From the first half second of a scene something of the spoken line is on the screen: a chart, an object, a number or a text, not only people and a place. Let the first item start at `S12-0.3`. A chart does not stand there empty: it starts just before its first value is spoken, and until then an icon or a text shows the line. `analyze.py` prints `BLANK` and `EMPTY CHART`.
17. **A little lower (user rule 2027-01-01).** The engine moves every scene 40 px down (`LAYOUT['down'] = 40`), so the top texts are not at the edge and the floor at the bottom is not so empty. Write all places as before; what you write at y 110 is shown at y 150. So nothing to read below y 820 in `scenes.py` (the limit 864 is for the finished picture), and the name under a `round` picture at y 790 with the picture at (1430, 468).
18. Nothing growing out of a head: look at what stands behind people (the coloured tower in `partyground` and `smalltown`).
19. **Text not at the very top either (user rule 2027-01-02: hard to read there).** The middle of a top text is at y 150 or lower in `scenes.py` (190 in the picture), better 200 to 330 beside the face of the speaker, or in the free space between the host and a picture. When a chart has its own title, no extra heading over it. `analyze.py` stops `TEXT TOO HIGH`.
20. **Infographics bigger (user rule 2027-01-02).** In the Kamal video the middle chart filled 22% of the screen, too small. Target 28% or more, the big ones 35 to 42%: scale 1.25 to 1.35 for flat charts (bars, torch, vs, clip, flow), for tall ones (towers, cols) 1.1 with a wider `'w': 1080`, so that they do not touch the top. The host stands at the side with `shot='small'`; 1 chart of 4 stands alone in the middle of the full screen without the host. Chart left and host right as often as chart right and host left. `analyze.py` prints `CHART SIZE`. Tested places: `HS(300, shot='small')` + towers at (1230,475) 1.1 w 1080; torch at (730,470) 1.3 + `HS(1610, shot='small')`; road at (960,470) 1.15 alone.
```
Sc(112, 'emptystage', [LD('seeman', 430, 'talkR', face='angry')], [('info', 'tug', {...}, (1270,390), 'S112', None, 1.25), ('lb', 'சீமான்', (430,130), 58, 'S112', None), ('pl', 'ஒண்ணு *சேராது*', (1270,735), 84, 'T113.3', None)], soft=8)
Sc(120, 'road@night', [LD('vijaytvk', 900, 'down', shot='mid', face='worried')], [...], back=[('grow', 'flip:lorry', (2250,730), (1480,730), 1.7, 1.7, 'S122', 'S123')])
```
`soft=8` blurs the place behind a half body or a chart. `back`, `light` and `cam` do not work with `side='R'`, and a scene without the host is not turned with it either: write the places by hand. `back` = things behind the people; `grow` drives in and stops when both sizes are the same, or comes nearer when the second size is bigger. `crowd=860` = heads of a crowd in front. Half body: feet are out of the frame, so keep x 430 or 1490 and the content on the other side.
`CAMERA['calm'] = False` at the top of `scenes.py` brings the old slow zoom back, only when he asks.

## 5c. 3D scenes between the 2D scenes (user rule 2027-01-02: more 3D)
Real 3D places (three.js) with our own 2D people standing in them, as the background of a normal scene. He liked it in the Kamal video (2 minutes in 19 scenes) and wants more: **about a quarter of the video, 3 to 3.5 minutes in a 12 to 15 minute video, 24 to 30 scenes of 4 to 10 s, spread from the first scene to the end.** Never more than 2 minutes without one. 2D stays the main look.
1. Where: the first picture, big places and crowds (rally, sabha, street), one object that carries the idea (torch, chair, door, lock), things that grow or fall (house, towers, seats), a map from above, the answer. Not for a face talk or a chart with many words.
2. In the work folder: `python3 engine/three/t3d.py new`. It makes `t3d/story.js` with the 19 clips of the Kamal video as examples and `t3d/plan3d.json`. The first time it loads the packages (1 minute).
   Example clips: studio (two stars, two stands) rally (crowd from behind, stage, flag) torch (beam over a village) tnmap (Tamil Nadu from above, light on cities) gap (two towers, small gap) race (running on a road) far (stage and far village) behind (one person, camera rises: thousands) house (walls grow) army (view from the stage) battery (torch gets weak) shop (small and big shop) seats (2 chairs, 90 chairs) sabha (seat half circle, 108 light up) ward (lamps go on one by one) lamp (street lamp repaired) street (people stop a man) beams (light from above, light from below) doors (two doors).
3. Write the clips of THIS story: keep the parts at the top of `story.js`, change an example or write a new one with `build(S)` and `return t => {...}`. Times come from the voice: `q(45, 4)` = word 4 of phrase 45, `q(46)` = start of phrase 46. Never the same clip twice in a video, and in the next video other places and ideas (a clip may come back only when it is really changed). Real leaders are not built in 3D: put them on top with `LD(...)` in `scenes.py`, feet on the floor of the place.
4. `plan3d.json`: `"clips": {"rally": [27, 29]}` = from phrase 27 up to, not with, phrase 29: the same phrases as the scene `Sc(27, '3d-rally', [...], [...])` and the next `Sc`. `"people"`: only the 2D people that the clips use.
5. `t3d.py make`, `t3d.py shots`, **look at `t3d/shots.jpg`**: nothing cut off, bright enough, the main thing big, no one floating. Then `export VID_3D=$PWD/t3d/f3`, and the stills of `vid_main.py` show the scene with texts.
6. `t3d.py render` again and again until `3D DONE`. About 0.7 s for each frame with 2 workers: 3 minutes of 3D = about 50 to 60 minutes. Start it as soon as the clips are right and go on with the 2D scenes meanwhile; `render.py video` waits for clips that are not ready. Tell him the longer time at the start.
7. Texts on a 3D scene follow section 5b. A 3D scene that is a chart or map itself counts as an infographic: `CHART3D.add('name')` in `scenes.py`. `fore='leaves'` in `Sc(...)` = soft leaves in the front corners of a 2D village or street scene, for depth, 2 or 3 times in a video.

## 6. Scene language (`scenes.py`)
Anchors: `S12` start of phrase 12, `E12` end, `T12.3` word 3 of phrase 12 (counting from 0), and offsets `S12+0.4`. Never guess seconds.
```
Sc(first_phrase, 'background@time', [characters], [items], trans='fade|slide|up|iris|flash', punch='S13', side='L|R', tagx=960, why='word of the line that means this place', cam=None, soft=8, back=[...], crowd=860, light=[...])      the last five: section 5b
HS(400)                      the host at x 400. HS(400, pose='wave')
('farmer', x, pose|None, speaks, 'S9', {'slide':(from_x,.7), 'move':(to_x,'S10',.8), 'scale':.8, 'name':'பெயர்', 'dim':'shadow', 'reveal':'S11', 'out':'S12', 'flip':True, 'face':'sad', 'faces':[('S10','happy')], 'sit':'chair' or 'wheelchair', 'walk':True})
poses: down talk talkR point up think wave namaste clap hip phone give vote cry hold(baby) book stick
items:
('tag', 'text', t_in, t_out)                                    typed yellow heading on top, at most 1 of 5 scenes (section 5b)
('p', 'text', (x,y), kind, size, t_in, t_out[, 'check'|'cross'])  kinds: cream gold red dark green blue white teal chalk (chalk only on board / class)
('pl', 'text *key word*', (x,y), size, t_in, t_out)             main text: white on dark, *key word* yellow      ('lb', 'text', (x,y), size, t_in, t_out)  names, dates, places: dark on cream
('big' | 'word' | 'say' | 'old', 'text *key*', (x,y), size, t_in, t_out[, 'yellow' for big, 'l'|'r' for say])      section 5b
('ic', 'icon', (x,y), t_in, t_out[, scale])                     'flip:lorry' looks to the left. star ballot bulb chair film blueprint mountain drop factory shield med ball bottle house ribbon books bell thumb bubble play pin heart flag megaphone donut:35 cal:FEB|2 crowd:#e0873a|24
('bd', 'NUM\nLABEL', diameter, (x,y), t_in, t_out, ring_hex, size, ink_hex)
('info', kind, {params}, (x,y), t_in, t_out[, scale])           see section 7
('mystery', kind, (x,y), t_in, t_out[, {...}])                  section 4b
('env', (x,y), t_in, t_out[, open_at, 'NUM\nlabel', scale])     simple envelope
('stamp', 'உண்மை', (x,y), t_in, t_out[, '#1f8a45', 84])         rubber stamp, may lie over a chart corner but never over a number
('year', '1967', t_in, t_out)   ('cine', t_in, t_out)   ('confetti', t_in)   ('glow', (x,y), r, t_in, t_out)
('fort', 'DMK', (c1,c2), (x,y), t_in, t_out[, crack_at, w, h])  flags: section 6b
('mark', (x,y), (w,h), t_in, t_out[, colour])                   red ring drawn by hand round the key row or word; make it wider than the row so it never cuts a letter or number
('glass', (x,y), t_in, t_out)   ('ring', (x,y), (rx,ry), t_in, t_out)   ('crack', t_in, t_out) only on castle
```
A scene starts in the middle of the pause before its first phrase and ends where the next scene starts. Use `t_out=None` for "until the scene ends".

Ready backgrounds (anything else: draw it with newbg): stage city wall paper castle village news board assembly temple market class office night maptable kitchen rally counting stadium court home hospital factory busstand beach courtroom library space bank jewel theatre newspaper tech chess rain railway villagehall teahills waterfall palace festival harbour airport lab underwater desert forest road sunburst corkboard blueprint

`example/scenes.py` with `example/script.txt` is a small working example.

**The `shocked` face (surprise):** plain black eyes with a small white shine, brows a little up (`bright_eye()`), and the soft teeth mouth (`teeth_mouth()`, 4 open sizes that follow the voice, a small smile in pauses). The user approved exactly this. Never bring back the white staring eyes or the round O mouth, and no lashes, brown layers or make-up look: he wants it simple.
- It looks friendly and curious, so never use it where someone loses, is hurt or dies: use `worried` or `sad` there, or it looks like she makes fun of them.
- The other 6 faces (normal happy sad worried angry crying) keep their own look: do not change them unless he asks.

**The host's dress follows the scene by itself** (`engine/vid_dress.py`, look at `references/dresses.jpg`). The user asked for this: the costume changes with the atmosphere of the scene. Face, hair, flower and simple eyes never change.

| dress | places |
|---|---|
| old | castle palace, and every scene that tells an old story |
| court | court courtroom |
| news | news counting assembly office bank |
| village | village villagehall teahills forest market |
| festival | festival temple jewel (normal dress when the face is sad, crying or worried) |
| rain | rain waterfall (dark blue `raindark` when the face is sad, crying or worried) |
| night | night space, and any place with `@night` that has no dress of its own |
| lab / sport | lab / stadium |
| silkblue | the thank-you ending (and the opening of the boy alone) |
| anarkali longcoat lehenga shrug | opening of the girl by turns; later also in the middle |
| palazzo vest sharara capegown | everyday, by turns with the old ones: orange top with wide pants, waistcoat (offices, politics), purple short top with frilled pants, blue gown with cape |
| sunny | everyday: the normal model in yellow with a blue shawl, boy in a yellow (or, beside the girl, blue) jacket. He chose this himself |
| leaf | everyday: girl long green frock, boy checked shirt with belt and jeans |
| rose | everyday: girl pink jacket and jeans, boy striped T-shirt and jeans |
| quiet | sad or serious parts: girl grey churidar with shawl, boy plain full-sleeve shirt |
| normal | one neutral part at most, and always the last scene before the thank-you ending |

These four are in `references/dresses_everyday.jpg`, the 8 new ones in `references/dresses_new.jpg`. **Old and new are mixed, no old dress is ever taken out (user rule 2027-01-02).** **A new dress is another model (cut, sleeves, lower part), not only another colour (user rule 2026-12-26).** `sunny` is the one exception, so do not put `sunny` and `normal` next to each other.

- Go through the scenes after planning and set `HS(..., dress='old')` where the line tells an old story in a neutral place, and `HOST['dress_at']['fortgate'] = 'old'` for a fresh `newbg` place with a clear mood. `HS(..., dress='normal')` keeps the normal dress in one scene.
- **Every part of the story has its own dress, and keeps it for the whole part (user rule 2026-12-26: the blue normal dress filled 86% of the Kolathur video; never again).** After a part the host does not go back to blue, he or she goes on to the next dress.
  - After planning the scenes write the parts in `scenes.py`: `HOST['dress_parts'] = {27: 'old', 93: 'leaf', 118: 'village', 145: 'rose', 207: 'news', 255: 'sunny', 300: 'festival', 349: 'quiet', 357: 'normal'}` = first phrase of the part : dress. A part is 40 to 100 seconds, 8 to 11 parts in 12 minutes. Choose by the story: old times `old`, village `village`, counting day or news `news`, the answer `festival`, death or loss `quiet`, neutral parts `leaf` `rose` `sunny`. Never the same dress in two parts next to each other.
  - Left out: the engine cuts parts of about 75 seconds and chooses by itself. Look at the result.
  - A single scene in court, rain, lab or stadium still gets its own dress while there is room. At most 15 changes (`HOST['dress_max']`; 0 = a dress in every fitting scene, only when the user asks). `HS(..., dress='old')` by hand always stays.
  - Limits, checked by `analyze.py` (line `DRESS TIME`): normal at most 25% of the video, any other dress at most 35%. An error must be fixed before rendering. Say the dress time in one line when you deliver.
- **The girl opens every video in one of 5 fixed dresses, in this order (user rule 2027-01-02):** `anarkali`, `longcoat`, `lehenga`, `shrug`, `festival` (the only saree: the same saree at every start was boring). Scenes that start in the first 20 s. See `references/opening_dresses.jpg`.
  - **Take turns, never the same one twice in a row.** Look for the line `Opening dress:` of his last video (this chat, memory, past chats) and set the next one: `HOST['dress_first'] = 'longcoat'`. The Kamal video had `festival`, so the next one starts with `anarkali`. If you cannot find it, leave `dress_first` out: the engine picks one by the script. `analyze.py` prints it. When you deliver, write `Opening dress: anarkali`.
  - Do not use the opening dress again in the middle of the same video. The green frock (`leaf`) never opens a video.
  - A sad opening (death, accident, loss): `longcoat`, bright silk looks too festive. The engine does it when the face is sad or crying; with another face set `dress_first` yourself, also when it breaks the turn.
  - Two hosts: the boy wears the matching dress. The boy alone keeps his three classic ones by turns: `old`, `festival`, `silkblue`.
- **The thank-you ending: always both hosts in `silkblue` (C)**, also in Single mode (`ENDING` in `vid_dress.py`).
- The dress never changes inside one scene. If the host tells one story over two scenes in the same place, keep the same dress.
- `HOST['dress'] = 'normal'` = one dress in the whole video, only when the user asks. `analyze.py` prints which dresses are used and how often they change.
- A place with no fitting dress: make one with `VD.add` style entries in `vid_dress.py`, look at a still, tell the user. No party colour pairs (black with red, maroon with yellow, saffron with green) and nothing with a party symbol.
- Death, accident or loss: nothing bright. Use `quiet` or `raindark`.

## 6b. Flags and party symbols
```
('flag', what, (x,y), t_in, t_out[, h, 'label', (new_x,'S14')])        waving on a pole, h = whole height (320)
('flagup', what, (x,y), t_in, t_out[, h, 'label'])                     the flag goes up the pole
('flagpair', (A,B), (x,y), t_in, t_out, act_at, 'join'|'vs'|'split'[, h, (labelA,labelB)])   alliance, contest, break-up
('flagrow', [(what,'label','S3'), ...], (x,y), t_in, t_out[, per_row, h])   flags pop up one by one
('flagpin', what, (x,y) tip of the pin, t_in, t_out[, r])              round flag pin on a map
newflag('name', ('#c8202f','#f7c948'))        fresh stripes; way='v' = stripes from the pole, sizes=(1,2)
newsym('name', fn, '2026-12-23')               fresh election symbol: fn(p) on 200x200 with p.poly(points, colour) p.line(points, colour, width) p.el(x,y,rx,ry,colour); date = when you looked it up
newflag('name', None, fn=lambda d: ...)       fresh drawing on 600x400 with d.r(x0,y0,x1,y1,c) d.e(x,y,r,c) d.p(pts,c) d.star(x,y,r,c)
```
- what = 2-letter country code ('in', 'us', 'lk', also 'un', 'eu'), many English or Tamil country names, a party (DMK ADMK TVK BJP CONGRESS PMK DMDK MDMK VCK NTK CPI CPM), a colour tuple, or a newflag name.
- Country flags are the real designs (Syria is the new three-star flag). **Flags change: if the story is about a new flag, a coup or a new government, check it on the web first** and use newflag() if it is different. Afghanistan `af` is the republic flag that many countries still use; the Taliban government uses a white one, so ask which one the story means.
- **Saved parties, ready to use again (see `references/party_flags.jpg`):** DMK ADMK TVK BJP CONGRESS DMDK VCK CPI IUML. `flag`, `flagup`, `flagpair` and `flagrow` show the election symbol by themselves, in a round badge below the cloth. Do not draw it again. Keep about 1 flag height free around it.
- PMK MDMK NTK CPM have colours but no saved symbol yet: `analyze.py` says SYMBOL MISSING.
- **A party in the script that is not saved: search the web, then make it. Never guess and never leave it out.**
  1. Search "<party> flag colours" and "<party> election symbol Election Commission <year>". Take the **latest**: parties split, and symbols get frozen or changed. Two sources that agree, best is the Election Commission or a big newspaper.
  2. Make the flag with `newflag()` and the symbol with `newsym()` in their own files in `engine/saved/` (section 3b), in the same simple cartoon style (thick dark outline, flat colours). Look at a still before you go on.
  3. Tell the user which party was new, what you found and the date. It is saved on GitHub for the next videos by section 3b.
- **Saved parties too:** `CHECKED` in `engine/vid_symbols.py` has the date of the last web check. For a video about an election, a party split or a symbol dispute, check again even when it is saved. A story about an old election uses the symbol the party had **then**.
- The symbols are our own drawings of the thing (a sun, a whistle), never a copy of the party's artwork. Party emblems and leader faces on the cloth are left out (TVK elephants, DMDK hand with torch, Anna on the ADMK flag). Tell the user this when he asks for "exactly the same".
- **Congress is a name board on a pole, not a flag:** its flag without the emblem looks like the national flag drawn wrong. Never show a plain saffron, white and green cloth for a party.
- Always add the party name as the label. Same size and same time on screen for rival parties. Show only parties the script talks about: one extra flag tells a wrong story. No party flag or symbol in the thumbnail unless the user asks.
- Tamil Nadu has no official state flag on 2026-12-23 (the government said it is considering one). Check again when a script needs it, use the map if there is still none, and never invent one.
- Never put text or a person over the Indian flag, never show it upside down, torn, burning or on the ground.

## 7. Infographics
`'at': ['S12', 'T12.4', 'S13']` makes element 1, 2, 3 appear on those words. Always give `at`: that is what makes the chart follow the voice. Optional for all: `theme` (cream kraft mint sky rose night blueprint green) and `pal` (classic sunset sea temple festival).
- **count**: counting number. to, frm, dec, pre, suf, label, color
- **bars**: horizontal bars. title, rows=[(label, value, color)], max, suf, dec
- **cols**: vertical columns. title, rows=[(label, value, color)], line=(value, label) optional target line
- **line**: line graph. title, pts=[(label, value)], color, suf
- **pie**: pie with legend. title, rows=[(label, percent, color)], center
- **timeline**: timeline. rows=[(year, label)] max 5
- **flow**: steps joined with arrows. rows=[label or (label, icon)]; dir='v' for a vertical flow
- **vs**: A vs B table. a, b, rows=[(what, a_value, b_value)], ca, cb
- **rank**: ranking list, reveals from the last place to the first. title, rows=[(label, value_text)]
- **people**: n out of total people. n, total (max 50), label, color
- **assembly**: seat half circle. total, rows=[(label, seats, color)], need=(118, 'பெரும்பான்மை')
- **table**: result table. title, rows=[(label, value_text, color)]
- **cards**: year cards with tick / cross. rows=[(top, big, small, True|False|None)] max 4
- **range**: slider from a to b (age, distance, target). a, b labels, frm, to (0..1), value (text over the dot)
- **coming**: 'coming up' circles. rows=[(icon_name or short text, label)] max 4
- **cal**: calendar page that flips to the date. top (month), big (day or year), label
- **map**: map. which='tn'|'india'|state, h, hl={district or state: color} (all at once, on at[0]), pins=[(town or (lon,lat), label)] (at[1:], one each), route=[towns] dashed line, dots=n small dots spread inside, flagcols=(c1, c2) for the dots
- **scale**: weighing scale. rows=[(label, weight), (label, weight)]: the heavier side goes down on the 2nd anchor
- **gauge**: speed meter. value 0..1, text, label, low, high
- **thermo**: thermometer that fills to a goal. value 0..1, text, label, color
- **coins**: coin stacks grow. rows=[(label, value_text, number_of_coins max 12)]
- **stairs**: steps up to a goal with a flag. rows=[labels] 3 to 5
- **iceberg**: what people see / what is hidden. top, rows=[hidden labels] (at[0] = top, then one each)
- **funnel**: many -> few. rows=[(label, value_text)] 3 or 4
- **puzzle**: pieces of one answer lock together. rows=[4 labels]
- **tug**: tug of war. a, b names, win = -1..1 (right side wins = 1), ca, cb
- **torch**: light beams, the longer the more. title, rows=[(label, value_text, 0..1)], w
- **towers**: 3D block towers that grow. title, rows=[(label, value, color)], w
- **race**: race track. rows=[(name, finish 0..1, value_text)]
- **paper**: newspaper clipping with OUR summary line (never a real paper's name or a fake quote). top, rows=[big line, second line]
- **breaking**: news strip that slides in. head, text
- **split**: a 100-rupee style strip cut into parts. rows=[(label, percent, color)], text (whole value)
- **domino**: one thing knocks down the next. rows=[labels] 3 to 5: each falls on its anchor
- **clip**: clipboard check list. title, rows=[label or (label, True|False)]
- **cycle**: a loop that feeds itself. rows=[labels] 3 or 4, center
- **battery**: battery (energy, support, time left). value 0..1, frm, text, label
- **beforeafter**: old -> new with a sliding door. rows=[(year, value, label), (year, value, label)]
- **evidence**: detective board: notes joined with red string. rows=[(label, icon|None)] 3 to 5
- **podium**: winners stand. rows=[(name, value) 1st, 2nd, 3rd]; appears 3rd, 2nd, 1st
- **bubbles**: bubbles, bigger = more. rows=[(label, value, text)] 2 to 4
- **clock**: 24 hours or any whole cut into slices around a clock. rows=[(label, hours)], total (24), center
- **equation**: A + B = C with icons. rows=[(label, icon|text)], ops=['+', '='] 
- **tree**: one root, many branches. rows=[root, child, child, ...] up to 4 children
- **chat**: phone chat. name, rows=[(text, 'in'|'out')] up to 4 (imagined talk, never a real person's words)
- **bill**: shop bill that prints line by line. title, rows=[(item, amount text)], total (text)
- **target**: arrows hit the target. rows=[labels] up to 3, last one hits the centre
- **venn**: two groups and what they share. rows=[left, right, middle]
- **rocket**: growth with a rocket on the curve. a, b labels, frm, to texts
- **waffle**: 100 squares, n are coloured. n, text, label
- **road**: winding journey with milestones. rows=[(small, label)] 3 to 5
- **radar**: strength web. rows=[(label, 0..1)] 5 or 6

Map names: district names as in Census 2011 (Madurai, Tiruppur, Viluppuram, Tiruchirappalli, The Nilgiris, Kanniyakumari, Thoothukkudi, ...). Newer districts have no own border: use a pin. Towns ready for pins are in `TOWN` in `vid_info.py`; any other place can be a pair (longitude, latitude), which you look up first. For places in Tamil Nadu open `tn` directly. Keep a finished map on screen 3.5 seconds or more. Put "Map: DataMeet, CC BY 4.0" in the video description when a map is used.

### Board writing (counts as infographic)
**A pen writes every word and draws every picture live (user rule 2026-12-26): no letters that type themselves.** The engine shows the marker, or a chalk on dark boards, moving with the line; only the pen, never a hand. There is one pen, so it does one thing after the other. Use it for 15 to 25% of the video: explaining a calculation, steps, a list, or a "let me explain" moment. Change the board colour every time, never the same colour twice in one video before 5 others were used, and white at most twice.
Backgrounds: wb-white wb-yellow wb-sky wb-mint wb-pink wb-kraft wb-black wb-navy wb-green wb-maroon wb-purple wb-teal. It also works on `board` and `class` (chalk colours).
```
Sc(12, 'wb-yellow', [HS(250)], [('write', [
   ('text', 'ஒரு வீடு = எவ்வளவு?', (1150,150), 'S12', 'a', 84),      what, text, centre, anchor, marker colour a b c d (or hex), size[, seconds]
   ('draw', 'house', (760,430), 'T12.3', 'a', 280),                  size = width in px
   ('arrow', (1130,430), (930,430), 'S13', 'b'),                     to, from
   ('num', '₹32,00,000', (1250,690), 'S14', 'b', 120),
   ('under', 560, (1250,770), 'S14+1', 'b')], 'S12', None)])
```
Also: `('line', (x2,y2), (x,y), ...)`, `('circle', (rx,ry), centre, ...)`, `('box', (w,h), centre, ...)`, `('cross', (w,h), centre, ...)`.
Drawings: house person crowd bulb coin up down heart star tick x question bang sun rain tree car phone book vote crown clock pin factory cup chair mic flag cap bank lock plane temple bus.
Every op needs its own anchor, so the writing follows the voice. 3 to 5 things on a board, with enough time between two anchors for the pen to finish (about 1 to 2 s each); if they are closer the pen does the next one late. Use 2 or 3 marker colours per board, 1 big drawing or up to 3 smaller ones, and keep the host at x 250. Write inside x 480-1800, y 90-780. No `tag` on a board: write the heading by hand.

## 8. Sounds
Sounds are made by the engine, so there is no copyright. `SOUND['mode'] = 'auto'` (the default, do not ask), `'manual'` (only your `Snd('gavel','T12.3')` lines) or `'off'`. 42 names:
whoosh swish zip pop click tap ding chime sparkle harp flute pluck wood bubble bass slide (small ones) | stamp paper marker type shutter tick coins rise drum thud no (things) | crack glass gavel door ring horn truck thunder temple heart crowd cheer applause tada flap (story).
**Different sounds, never the same one again and again (user rule 2027-01-01: "every time the same sound" is annoying).** The engine gives every text, picture, flag, object and chart another sound from a list (`POOL`), and the same sound waits at least 75 s.
**Write 25 to 45 `Snd` lines by hand for a video of 12 minutes or more, from the story:** gavel for a court, ring for a phone, temple for a temple, crowd for shouting, thunder for a storm, glass or crack for a break, shutter for press photos, cheer for a win, heart for a tense question, tick for waiting, door for somebody leaving, drum before a vote or a shock, stamp for an official decision. The engine fills the gaps. The same name at most 4 times, 60 s or more apart. **Little clapping (user rule 2027-01-01: they clapped without a reason): `applause` at most once in a video, and the pose `clap` in at most 2 scenes, for one person, only where the line is about a win, praise or support.** Other people there stand (`down`), greet (`namaste`) or raise a hand (`up`).
Rules that are built in: about 7 in a minute, one at a time, at least 5 s apart, all equally loud, the voice always at least 14 dB louder; the tool measures it and stops if not. `python3 engine/sound.py` prints the plan: read it for repeats. No sound on sad lines: scenes with a sad or crying face, `rain` or `ribbon` stay silent. **Only the sounds must change? Change only the `Snd` lines and run `render.py video` again: no clip is rendered again, it takes 2 minutes.**

## 9. Check, then render
1. `python3 engine/analyze.py 0.5` must print `total errors 0`. It finds overlaps, text off screen, missing letters, tiny text, empty screens, wrong Tamil share, wrong mix, too many pictures, things that leave too quickly or stay too still, skipped or look-alike people, skipped places, repeated backgrounds and infographics, and a host, chart or picture that stays in the same place, TEXT TOO LOW, TEXT OVER A FACE, SCREEN TOO DARK, BACKGROUND DOES NOT FIT THE WORDS, HOOK (main people too late). The line `HOST on screen` shows the host's share. Fix warnings too, unless there is a reason.
2. `python3 engine/render.py sheet` and **look at every sheet**: wrong picture for the line, text hidden behind a character, dull scene, wrong party colour. Remake dull scenes.
3. Check every number on screen against the script, and 5 headings against `phrases.json`.
4. Default: no sample frames, go straight to the full video. Only if he asked for sample frames himself: `VID_STILLS=samples python3 engine/vid_main.py still S5+1 S20+1 S41+1`, send 3, and wait.
5. `python3 engine/render.py video /mnt/user-data/outputs/<name>.mp4` with a 300 s timeout. It uses all cores, stops before the limit and says `NOT FINISHED`: run the same command again until it says `DONE`. Finished clips are kept in `clips/` (10 s each).
   **Thank-you ending (every video, by itself):** `render.py video` adds 10 s after the voice ends: both hosts, girl and boy in the classic blue and gold dress, say நன்றி with folded hands, the people join, a golden key opens the lock, petals, "விடை Unlock | Thanks for Watching", with our own music (`thanks_music.flac`, 12 instruments made with code, no samples, no downloads).
   - The user checked and approved it: do not change the picture, words or music unless he asks. Do not build another ending scene with the same thanks in `scenes.py`.
   - It is the same in every video, Single or Double. The music is set 2 dB softer than the voice. The video is 10 s longer than the audio: that is correct.
   - `VID_THANKS=0` before the command leaves it out, only when he asks. To change it: `engine/thanks.py` (picture), `engine/thanks_music.py` (music), then send him the 10 s to check first.
   - Never put downloaded music in a video. In the chapters, the ending needs no chapter.
   **When the user asks for a change after the video is done: never render everything again.** Change only what he asked for in `scenes.py` (or the engine), keep the project folder with `clips/`, and run the same `render.py video` command with a new file name (`..._v2.mp4`). It finds the clips that look different, renders only those, puts them in the same place, joins all clips with his voice and gives the full video. Everything else stays exactly the same.
   - It prints which clips it renders (`9 of 11 clips are unchanged and kept, 2 to render: 1:10 1:20`). If that list has far more than the change needs, find out why before you go on.
   - `VID_REDO=77,98 python3 engine/render.py video ...` renders the clips of these scenes again in any case (for one run). Use it when a changed scene is not in the list, for example a change shorter than 1 second made in the engine.
   - Look at 1 or 2 stills of every changed scene, then always send the **full** video, not only the clip, and say which times changed.
   - A new voiceover or new timing changes every clip: tell the user that this one takes the full time.
6. Look at 5 frames of the final file and check 1920x1080, audio present, right length.
Speed: about 0.6 to 1 second of rendering per second of video on 2 cores.

## 10. Deliver
Tell the user at the start how many minutes the job should take, and at the end how many it took. Send the MP4. Say: length, the measured mix (infographics / pictures / cartoon, Tamil / English), where the sounds are, and any claim in the script you could not verify. Say that the timing comes from his own voice, and which tool made it (TinyASR or Whisper). 
**Always in the same reply, without asking: the things that did not come with the script (user rules 2026-12-26 and 2026-12-31):**
**Read sections 9 and 10 of `skills/script-writer/vidai-unlock-script-writer.md` in the repo FIRST, every time, and follow the template word for word (user rule 2027-01-02: each video came in another style).** Check before sending: titles 45 to 65 characters, number 1 and 2 in simple English starting with Why or A vs B, number 3 the Tamil + English backup; the first line has full name + party; 4 to 7 points; 6 to 9 chapters; exactly 5 hashtags in the fixed order; 10 to 12 tags.
1. **Titles:** 3, best marked. If the script pack of this video already has titles, use the same ones.
2. **Description** in one copy box, complete: real chapter times (from the first phrase of each part in `phrases.json`, first one 0:00, none for the thank-you ending), sources with links, hashtags. If the script was written in another chat, look the sources up again on the web; never invent a link. Never leave "[time]" in it. Add "Map: DataMeet, CC BY 4.0" when a map is used. The secret is never told in title, first lines, points or chapter names.
3. **Tags** and **pinned comment**, each in its own copy box.
4. **Thumbnail prompt: only if he did not get it with the script.** Text only, never a finished picture: one copy-ready image prompt in its own copy box in the chat. Follow section 9 of the script file exactly as it is written there. Do not change those thumbnail rules.
If the script file is not in the chat, read it in the repo: `skills/script-writer/vidai-unlock-script-writer.md`.

Only when he asks for a finished picture:
Thumbnail: `python3 engine/thumb.py /mnt/user-data/outputs/thumb.jpg girl shocked up sunburst "தங்கம்" "₹9,800!" "ஏன் இப்படி?"`. Same host as the video, big face with a strong emotion, 2 to 4 Tamil words and one number that is true in the video. Look at it, and make a second version with another face and background so he can choose.
