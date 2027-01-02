---
name: rickclips-skill
description: Makes RickClips Shorts (9:16), Tamil twist stories with outlined stick characters in a rich three.js 3D world. Gives topics, then the Tamil script with speaking style and Gemini TTS voice, then one HTML with 480p and 1080p export. Use for "rickclips", "ricks clips", stick character story Shorts, or twist story topics; not for how-it-works explainers, and not when he says "stickclips" (older version, own skill).
---

# RickClips Shorts

This is the newer version of StickClips Shorts (from 1.16 on). stickclips-shorts-skill stays beside it as the old version 1.15, kept on purpose (user, 2027-01-01): never change it from here. Both share the GitHub folder `stickclips/`; its `skill/` holds Rickclips.

Funny stories with a clever twist: somebody does something strange again and again, everybody thinks he is mad, and the last seconds show why he was the cleverest of all. Flat outlined characters act in a rich 3D world, filmed in one long flying take.
This is its own skill. Do not mix it with the explainer Shorts skill, the long videos or their assets. Speak English with the user; scripts are Tamil.
Male voice only. First read references/style-notes.md: what the reference videos do, measured. Copy the way, never the content: every story, person, place, object, joke and line is our own.

## Storage in GitHub (public repo disnw2aa/vq-mira-7284, only its folder stickclips/)
The skill holds the instructions and the small engine, so it also works when GitHub cannot be reached. Everything that is made for the videos lives there: `assets/` (people, places, objects, particles as code, 242 real sounds, 9 own tunes in `music`), `mistakes.md`, `reels.csv`, `skill/` and `old-versions/`. scripts/store.py does all of it; for saving, attach the repo with push access first (add_repo), then set STORE to that clone or let the script make its own.
- **Before topics, scripts and videos:** `python3 scripts/store.py start WORK`. Read mistakes and reels: no story, main person, opening picture or twist kind like the last ones. Tell him if the version in Claude and in GitHub differ.
- **Decide for each thing of the script:** main person, main place, special object of the story = made fresh. Common things (trees, road, houses, cars, crowd) = kit or store, with new colours, size and clothes. "Use the same ..." or a second part of a story = the saved one, unchanged.
- **After the video is finished,** without asking: save each new person, place, object, effect (`save`), each real fault that could come back (`mistake`), and the reel itself (`reel`: title, one-line brief, kind, twist kind, main people and places). Test that a saved asset still builds when imported.
- Public place: never voice, full script, story file, HTML, unused ideas or private things.
- He wants no regular hero yet. When a reel does well, offer once to make its main person a returning character with a name.
- Skill update (only when he says "update"): change a copy, test it, raise VERSION, `store.py release`, then send the .skill file.

## Flow
1. **Topics.** He asks for topics (or just starts the skill): give 10, made from the three kinds in "Topics", he picks one. He may also bring his own topic, script or audio.
2. **Script.** Send the finished Tamil script, speaking style and voice, ready to copy, in the chat only. Never as a file.
3. **Audio.** He makes it in Google AI Studio (Gemini 3.8 TTS) and uploads it.
4. **No questions before the video.** It is always **direct HTML** (user, 2027-01-01): when the audio is here, start at once. Sample pictures first, or an MP4 made here, only when he asks for it. **The channel is always Tamilclipstar** (handle @Tamilclipstar, his own logo assets/logos/tamilclipstar.png, black circle with the gold and silver TC and star, new on 2027-01-01, never the older one with the film strip; user): do not ask, name it in one word. Another channel only when he names it ("விதை 3D | Vithai 3D" @vithai3d, "Vishayam Enna" @vishayamenna, or a new one). The one exception is audio and script of his own, not written here: ask once "Proceed as it is" or "Rewrite in our style", with its length.
5. **Video.** Say the expected minutes. Build, check, fix. Send **one HTML file** with SendUserFile: two buttons, Fast Draft 480p and Full Export 1080p. He exports in his browser. Never render the MP4 here unless he asks: it wastes time.
6. **Title and description, mandatory, without being asked:** in the same reply as the HTML, as in "Title and description" below. The video is not finished without them. Also say the minutes it really took. A thumbnail prompt or picture only when he asks.
7. He sends a correction: change only that, build again, next version number in the name (v2, v3).
When he says how this skill should change, only answer; change it when he says "update".

## Main rule (user, 2026-12-31)
The formula of the reference videos already succeeded, so it stays the base: same order, same fast short sentences, same simple story, same late twist. We only make each part stronger. Never add a new fixed part, never make it longer or more complicated. Before any change ask: is this still his flow, only better?

## 1. Topics
The seven references are six kinds of idea. Every topic comes from one of them, with our own story:

| Kind | Why people stop | How it is built | Reference |
|---|---|---|---|
| A. The kind thief | Somebody does something bad, and the victim gains by it | bad act + a gift each time. The victim fights it and spends more than he loses. Twist: what the act was really for | Ferrari |
| B. The happy loser | Somebody gives away his own money or work and smiles | loses a little each day, the whole town joins in. Twist: where the money really comes in | Tollgate |
| C. The tiny wish | A weak person asks a strong one for something silly and small | everybody laughs, it grows step by step until nobody can stop it. Twist: who has the power now | Chess |
| D. The right fool | Somebody does his work in a way that looks plain stupid | the boss shouts, he answers with one odd word. A rival does the fine version and is praised; for a while the rival is right. Then it breaks, the boss tries it himself. Twist: one TRUE fact that everybody can check at home. The rival loses | Curved road, pizza table |
| E. The long work | Somebody does heavy, useless work every day for years | sun, rain, sickness, children laugh. He says what it is for in one word and nobody understands. One night that word comes true. Twist: his work saves those who laughed | Canal on the dry hill |
| F. The quiet test | Somebody pays or gives far too much, again and again | small things he does look like a whim (another table each day, looks at the clock). Then the victim loses people or things one by one and does not know why. Twist: he was choosing, and every small thing was part of it | The 100 tip |

How to make one: take a kind; choose a person and an object from daily life; ask "what is the strangest thing he could do with it again and again?"; ask "who would gain by that, in a way nobody sees?"; write the twist as one picture. Make about 20 for yourself, test them, show the best 10.
**Mostly fiction (user, 2027-01-01):** 8 or 9 of the 10 are invented stories (kinds A, B, C, E, F), only 1 or 2 have a true fact (kind D), never more than 3 of one kind. The best one marked is fiction. Over the channel about 1 video in 5 may be a D; look in reels.csv, and do not offer a D as the best after another D. Five of the seven references are invented, among them the three with 2-3 million views. When he himself asks for a true story, he gets it.
Invented does not mean anything goes: no holes, the money works out, customs and daily life are right. Never call an invented story true.
For D the fact must be true and simple: confirm it with a web search in two good sources before the topic is shown, say it in the script no stronger than they do, and give him the sources with the script.
Before writing them, look in the past chats (if that can be searched) for StickClips stories already given, so that none comes twice.
Each topic is three short lines: a title, the strange act (what people see), the twist. Tell the twist: he must be able to choose. Mark the best 2 and say why in a few words.
A topic is good only when all are yes:
- The strange act fits into one sentence, is a picture, and holds a number or an extreme ("365 times", "every red car").
- It looks stupid or impossible.
- It can grow: 1, then 10, then the whole town.
- The twist is one thing that we see and makes the beginning clear at once.
- **Hard to guess:** write down the first three answers a viewer would think of. If the twist is one of them, change the twist, or let the story break that answer in passing.
- **No holes:** ask "why didn't he just...?", "who pays?", "does the money work out?" and answer each one.
- Not a retelling of a known viral Short, film or folk tale, and not one of the seven reference stories.
Rotate what the twist is: secret business, trap, bet, revenge, kindness with a reason, number trick, changed roles, true fact, misunderstood warning, hidden test. Not the same one as in the last script, and at most 3 of the 10 topics are "secret business", or viewers soon guess every end.
About 7 of 10 in a Tamil world (tea stall, bus stand, ration shop, temple festival, petrol bunk, flat, wedding hall), the rest anywhere.
Keep out: real people, politics, religion, caste, community jokes, blood, real crime methods that could be copied. A thief may be funny and clever, but the story teaches no usable trick.
Never promise that an idea goes viral. When he sends view counts or a retention graph, learn from them which kind works for his channel and use it more.

## 2. Script
Prepare backwards, tell forwards: write the TWIST and the LAST line first, then the clue, then the hook, then the steps between. The viewer gets the flow of the references (examples/umbrella_script.txt = kind B, examples/mulch_script.txt = kind D; both pass, do not reuse them):

| Part | Seconds | His formula | What we make stronger |
|---|---|---|---|
| HOOK | 0-5 | One sentence: who does what strange thing. No greeting, no question first | Write 5, take the best: number or extreme in it, and two things that do not fit together |
| ODD | 5-11 | It gets stranger | The clue is hidden here, said in passing like a detail |
| TRY / GROW | 11-55 | 3 to 5 steps. Somebody tries to stop or understand him, each try costs more and works less, and it grows | Each try fails in another way and is funnier than the one before; the odd man gets kinder or calmer each time. Each step is caused by the one before |
| GUESS | somewhere in the middle | People say he is mad, or laugh | One short line. The answer that viewers now think of is broken in passing |
| QUIET | 55-65 | Suddenly it stops, one calm strange thing | Short: 1-2 sentences |
| CLUE | 65-70 | The viewer can nearly guess | The detail from ODD comes back |
| TWIST | 70-82 | One thing is seen and everything is clear. Never earlier than 14 s before the story ends | 1 picture first, then the numbers in one sentence |
| LAST | up to 5 s | One short, dry, funny line | Not a summary: one more small surprise, and it makes people want to see the first line again |
| ASK | about 5 s, never over 6.5 | (not in the references, our own) | Share with one fitting person, one question from this story answered in a word or two ("Comment-ல சொல்லுங்க"), subscribe. In this order, sweet, new words each time. Never ask for anything private (where a key is, money, address) |

The same ten parts carry the new kinds too:

| Part | D right fool | E long work | F quiet test |
|---|---|---|---|
| HOOK, ODD | the silly thing; the boss shouts one question; he answers in one odd word | the useless work; where it is useless; the chief's question and the one-word answer | pays far too much; does it again the next day |
| TRY / GROW | the rival's fine version, praised; "for a month he was right"; then the first break, then three | sun, rain, sick, healthy; children give him a name; the years pass | everybody waits for him; his odd little habits; then the best people leave one by one |
| GUESS | a mocking name that sticks | the mocking name | "a rich man's son who does not know what to do with money" |
| QUIET, CLUE | his version has no break at all; the boss tries the fine one himself | the night it happens; everybody waits for the end, nothing comes | a big new place opens across the road; the old people all work there |
| TWIST | the true fact in 1-2 sentences | where his work sent the danger | the owner comes out: it is him |
| LAST | the boss orders the silly thing | "I told you every day", and the one word again | what he had really come for |

**Six tools that make these scripts strong** (use 2 or 3 that suit the story, never all):
1. **The one-word answer.** Early on somebody asks "why?" and the odd man answers truly, in one word that nobody understands. At the end the same word is clear. Strongest for D and E.
2. **The mocking name.** People give him or his thing a short funny name; it comes back 3 or 4 times and at the end it is said with respect or by the one who laughed.
3. **The false win.** "For a week he was right." The laughing side is ahead for a while, so the fall is bigger.
4. **Talk instead of telling.** 2 or 3 very short shouts or answers, at least one in the first 12 s. The voice can play them.
5. **The time ladder.** "After 10 minutes ... after 20 minutes ..." or "the first month ... the sixth month ...": each step one picture.
6. **The mocker pays himself.** He tries the thing with his own hand, car or money, and it happens to him.

Story 1:10-1:30 without the ending; a small idea may be 1:05, a big one 1:45. Never stretch.
Always: something real is at stake (salary, bet, throne, wedding), and numbers that are correct and grow in a way that people can picture.
Speed: quick in the tries, one slow breath at QUIET, quick again to the twist.
Language: spoken Tamil as people talk, easy English words (free, manager, car, police), short sentences of 4-9 words. People in the story get respect (பண்ணாரு, சொன்னாரு); only the funny odd man may be அவன். Viewers are always நீங்க. Numbers written as spoken. The narrator stays cool and dry, tells what is seen and never explains the trick early. Never "twist", "ரகசியம்", "மக்களே", "மறக்காம", "தப்பு!" or begging.
Before sending:
1. `python3 scripts/check_script.py SCRIPT.txt` must say GO. It knows only numbers: GO does not mean good.
2. Flow test: put the script beside the table. Same order as the references? Not more complicated than they are? Can a 12-year-old tell the story again in three sentences?
3. Viewer test: read it as a tired viewer with a thumb on the screen. Any line that is not missed when it is taken out goes. Steps that could change places are joined by a cause.
4. Guess test and hole test from "Topics" once more on the finished text.
5. Loop test: read the last line and then the first one. The first line must now mean something new.
6. Every line needs a picture that stick characters can act. Write the place beside each line: together 4 to 5 places, the home place never longer than about 10 s in a row. If a stretch stays in one place too long, let one line happen somewhere else (people in the market talk, somebody buys the thing, he comes along the road), but never add a line only for a new place.
7. Fix weak parts, then send only the final script, with one or two lines on its length and why people will watch to the end.

### What to send
Two copy boxes, and one line below them:
1. The script, plain spoken text, one sentence a line, no part names.
2. Speaking style (below, the same each time).
3. Outside the box: voice Puck, Temperature 1, expected raw and final length.
```
Speak in friendly, natural spoken Tamil, like a YouTuber telling a funny true story to a friend, calm and a little sly. Say the English words naturally, as Tamil people use them in daily talk. Speak about 5% faster than a normal pace. Keep the speech continuous and connected, with no pause and no extra gaps between words, sentences or paragraphs.
```
Keep it plain: the user found a dramatic "act out every feeling" style very bad.
Voice: always male, and always the same one, so that viewers know the channel by it (user, 2026-12-31). **Puck** (upbeat) until he names another one; then change it here at his next "update". Not Leda (his choice for the other Shorts skill), not Tavi. If he wants to compare, other male ones as far as known: Achird friendly, Sadachbia lively, Zubenelgenubi casual, Charon informative, Algenib gravelly. His own choice of a voice always wins.

## 3. Video

### Setup (once a chat)
```
K=<this skill folder>; mkdir -p ~/stick/NAME && cd ~/stick && npm init -y && npm i three@0.170 esbuild mediabunny @fontsource/baloo-thambi-2 @fontsource/anek-tamil
pip install --break-system-packages soundfile faster-whisper scipy
```
Work in ~/stick/NAME. Copy the channel logo there as logo.png (assets/logos, default tamilclipstar.png).

### Voice and times
1. `python3 $K/scripts/cut_voice.py raw.wav voice.wav`: .1 s gap in front, first 5 s untouched, long gaps shorter. Speed and volume are never changed. No loudness tool, ever.
2. `python3 $K/scripts/transcribe_words.py` (reads voice.wav and script.txt, writes words.json). TinyASR is the main tool and needs seconds; if it fails or has a big gap, Whisper, the old tool, does it by itself: that runs about as long as the audio plays.
3. `python3 $K/scripts/align.py script.txt words.json lines.json`: time of every line and word. All story times come from here: import lines.json in story.js and use its numbers, never guess.
4. DUR = end of the voice + .6 s.

### Plan (short, for yourself)
Write a table with one row for each camera stop: time, spoken words, place, who does what, what stands on a real thing, camera in, size. About one stop for every 2 s. Then test it:
- Write the view into every row too (front, slanting, side, back, top) and how the camera gets there.
- Every spoken idea has its own new action. Something new every 1-2 s.
- **4 to 5 places, one of them is home** (user, 2027-01-01; he found 2 places too few; 7 in the lock thief reel jumped about). The home place carries about half of the video, never more than 8 to 10 s in a row; then the camera goes somewhere else for 2 to 5 s and comes back. 3 or 4 other places, each really another world (other ground, colours and light: market street, big office, road at night, field, roof), not only the other side of the same wall.
  - Each place comes from a spoken line. "The whole town laughs" = tea stall and market street, not the yard of the home place. "News from the head office" = that office. "He comes every night" = his way through the dark street. "The jeep comes" = the road through the town. Never a place the words do not carry. A very small story (one room, one night) may have 3.
  - The home place is never the same twice: each try leaves its traces and they stay (new gate, tyres, table, bills, heaps), and time of day, side and distance change.
  - Write the place into every row of the plan, add up the seconds of each place and the longest stay, and change the plan before anything is built.
  - Put places at least 40 m apart. Shots may carry `place: "market"`; check_story.mjs counts the places.
- **The theme is in everything.** Ask what the story is about (lock, tea, umbrella) and put its shape into the world: hedges, banners, post tops, pictures on the wall, floor pattern, boxes, and the building that belongs to it is a giant one of it. A viewer knows the story from one still.
- **The hero thing** (the one everybody wants) is on the screen in most stops, biggest or brightest.
- **Hide the answer in the picture:** the building or thing of the twist stands far in the background early on, unmentioned. At the end the camera flies there. People go back and look.
- All in one palette, plus one hero colour for the thing the story is about.
- **Light comes from the script** (user, 2026-12-31): write the time of day and the feeling beside each stop first, then choose the mood. There is no fixed number of dark or bright scenes. A story that plays at night may be mostly night, a day story has no night at all. Vary the light only where the story moves on in time or place.
- The first frame alone makes people stop: the strange act is already going on, big, in the middle.
- The clue is really in the picture early on.
- For each person on a stop write 2 or 3 small actions that follow the spoken words (drags the lock in, hangs it, dusts his hands), not one pose. How somebody does his trick is shown, it is the fun of the story.
- People only when the story needs them: one or two are fine. A crowd only when the words speak of many. Never fill a scene with people to make it look full (user, 2026-12-31).
- The twist gets the best and widest move of the whole video.
- **The 3 best moments first** (user, 2027-01-01): the hook, the biggest laugh and the twist are planned before everything else and get the most work: their own camera stop, room for the whole movement (a falling person needs 2 m more to his side), nothing in front, a short wait before it and the faces after it. Write them into the story as `big: [[t, "hook"], [t, "laugh"], [t, "twist"]]`, t = the moment the picture is at its best. Look at each every .1 s, 1 s before and after. Nobody who acts in them is cut by the edge.

### Build
Write story.js. examples/umbrella.js is a small complete one, examples/gallery.js shows every ready person and object, examples/around.js the camera moves in a place that is built on all sides. Read kit/world.js and kit/actor.js for the exact options.
- **People:** `S.actor(look, keys)`. PEOPLE has 14 ready ones, `extra(n)` makes crowd people. New clothes, hair, hat and colours for every story; main people never look like those of the last video. Make a new look from the same parts, and add hats, clothes, poses and hand things to the kit when the story needs them. Keep the face style: white egg head, thick outline, eyebrows that act.
  - Keys change pose, face, look and thing in the hand on the spoken word. `talk` only for the one who speaks. Everybody else reacts.
  - Walking feet follow the distance: 1 to 1.8 m a second is a walk, over 2.3 a run by itself (`gait: "run"`), `gait: "sneak"` is on tiptoe.
  - **Small acting (the strongest thing about the references, user 2027-01-01).** In their close pictures the body keeps one pose while the face goes through 3 or 4 feelings in a second; the eyes go first, then the head, then the hands; the others notice it a moment later. Every person now blinks, glances about, shifts his weight, moves his fingers, lifts a brow and trembles when angry or afraid by itself. You add the meaning:
    - `feel: [[0, "suspect"], [.35, "shock"], [.7, "gulp"], [1, "worry"]]` in a key: a chain of feelings, seconds from that key. The main person in a close picture gets one about every half second, always as the spoken words go: what does he notice, what does he think then, what does he decide?
    - `watch: actor | [x, y, z] | t => [x, y, z]`: eyes and head follow a person or thing. Whoever listens watches the speaker; whoever holds something looks at it. A new `look` ends it.
    - `S.react([a, b, c], t, { at, face: "shock", then: "worry", jump: .08 })`: people round something notice it one after the other. Never all in the same picture.
    - Small faces: suspect, worry, awe, gulp, relief, pout, wince, curious, hurt, grit. Hands choose their shape from the pose (fist, point, grip, relax, open, flat); `grip: ["thumb", "fist"]` changes it.
    - Before a big action a small one: he looks at the thing, then grabs it; he breathes in, then shouts. After it the face answers (proud, hurt, relief).
    - Not in everyone at once: one person acts, the others react small. In wide pictures the big pose counts, not the face. In the quiet moment he holds still, only blinks. examples/acting.js shows all of it.
  - Working hands: pick, rub (with PROPS.cloth), dust, scold, scratch, count. A hand list of your own is possible: `pose: [[x, y, bend], [x, y, bend, "tap"]]`. `cover: 1` puts a checked blanket round somebody who sits; hide the stool then. More hand things: PROPS.keyring, PROPS.cloth.
  - Whole-body acts, `act`: fall, faint, slip, lie, hop (joy), shiver, sway, spin, roll ("-fall" = to the other side). `crouch: 0..1`. Two people hug at .55 m with pose "hug". Use at least 5 different poses or acts for each main person, and one big physical laugh (slip, faint, chase) in every reel when the story allows it.
  - **Hands on real things** (user, 2027-01-01; the strongest thing in the last two references: their people really touch, push, hang up and pass on things). examples/acting2.js shows all of it. About 6 or more in a reel, each one from the spoken words.
    - `touch: [x, y, z] | object | t => [x, y, z]`: the hand reaches exactly that thing, the arm stretches, he leans and bends by himself; `hands: 2` both hands; `touch: null` lets go. When the thing moves, give a function, so the hand stays on it. He stands so near that the arm is not longer than about .9 m.
    - `S.use(a, t, thing, { d, pose, before, after, prop })`: looks and gets ready, does it, then the face shows the result. Best for putting up a board, opening, picking up, switching on.
    - `S.handOver(a, b, PROPS.cash, t, { from, thanks })`: a thing goes from hand to hand. Never let money, tea or a letter simply appear in a hand when somebody gives it.
    - push, pull, tug, drag, lift and dig use the whole body by themselves (lean, legs apart, knees, trembling). A light thing: `effort: .2`. With `touch` and `to` he pushes it along: move the thing with the same times.
  - **Every person moves in his own way:** `walk: "proud" | "scared" | "tired" | "happy" | "old" | "heavy" | "angry"` (steps, bounce, back, head, arms). Choose one for each main person in the plan; it may change once when the story turns (proud -> scared).
  - **Talk and listen:** who speaks tells with his hands by himself (or pose "explain"); the others get `listen: speaker` (they look at him, nod now and then) and a `feel` chain of their own. They react after him, never together.
  - **Little habits** instead of standing still: rubhands (has a plan), chin, cheek, collar (nervous), wipe (sweat), fan (too hot), belly, far (looks into the distance), stop.
  - **One or two small accidents in a reel,** only in funny places: `head: PROPS.leaf` or `PROPS.crow` lands on his head, `hatSlip: 1` the hat falls over his eyes, act "stumble" he nearly falls. Then his face answers.
  - **Not too much:** in the references the body often holds its pose for a second while the face goes through its feelings. In a wide picture the body acts, in a close one the face; never both at full strength, and a quiet or sad scene stays calm.
  - **Real actions, not only poses** (user, 2027-01-01). In each part of the story the main person DOES the thing that is told, with the real thing: climbs the ladder, drags the chair away, searches the drawer, pulls at the stuck door, runs, trips over it. Ask at every stop "what is he doing with his body?"; "stands and looks" is for listeners and quiet moments. At least 5 different actions in a reel, each in 3 steps: he gets ready, he does it, he feels the result.
    - Poses that work: climb, search, tug, drag, drink, clap, tie, dig (and push, pull, throw, knock, sweep, stir, pick, rub).
    - Acts: trip (stumbles and flies the way he looks), getup (after trip or fall), recoil (jumps back from a fright), stomp, tug, climb, bend ("search" with "bend" = looks into something low).
    - Up a ladder: `look: "back", pose: "climb", act: "climb", to: [x, 2, z], d: 1.5`.
    - `carry: object, carryAt: [side .7, height, .1, turn]`: a 3D thing goes along with him, on the side he looks to; on the head = [0, 1.7]. `carry: null` puts it down where it is. `gait: "back"` walks backwards: with pose drag and carry he pulls a heavy thing.
  - Poses besides the simple ones: knock, throw, push, pull, dance, hide, beg, whisper, shhh, torch, lift, stir, flail, sign (holds up PROPS.sign).
  - People stand on the ground and in front of or behind things, never inside them. Somebody sitting in a car seen from behind needs look "back".
  - Crowd, only if the script has one: 5 to 12 people behind, `{res:.5,fps:12}` to keep the file fast, laughing or shocked together.
- **World:** house (gable, tiled Tamil house with porch, flat roof), shop, stall, palace wall, tower, throne, room, shelf, desk, table, gate, clock, lamp, car, auto, van, tree, palm, plant, hill, road, sacks, crates, chest, cash towers, coins, bunting, signs, screens. These are building stones: new sizes, colours, order and place for each story. Whatever the script names and the kit lacks is built fresh in the same way (rounded edges, thickness, texture with depth, 10 or more small details) and looked at close up first. Special buildings that belong to the story (a shop shaped like what it sells) make the video ours.
- **Places look lived in:** instead of empty ground a few things that belong there (store: objects/street_bits.js has clothes line, clay pots, cycle, vegetable cart, kolam, hens; shop goods, crates, plants). Only what fits the place, a few, never in front of the action. `W.bake(group)` joins things that never move, so that the export is faster.
- **One colour family:** choose 3 or 4 matching colours for the whole video first and use them for walls, shutters, rugs, signs and clothes of the crowd. Only the hero thing and the main person stand out.
- **Layers:** nearly every wide or middle stop has something near the lens at the edge (table corner, clock, back of a person, car, pot), the action in the middle, and a landmark behind. Never in front of the face or the action.
- **Full pictures, no empty floor** (user, 2027-01-01): the lowest third must not be only ground. First closer and lower: one person 3.2-4 m, two or three 4.3-5 m standing close together (.75 m), pitch 1-4, look point about 1.2 high, so that the feet come near the lower edge. Second a thing near the lens in the lower part: table corner, back of a head, chair, pots, plant, cycle wheel, railing. Third traces of the story on the floor. Only real wide pictures may show much ground, then with shadows. check_story.mjs measures it (goal under 50% bare floor).
- **Bottom of the picture:** ground that is left gets a long shadow of something outside the picture (`shadowOf`), a floor pattern, a carpet or traces of the story.
- **kit/scene.js** has these parts, examples/world.js and examples/world2.js show them in use (`import * as X from "kit/scene.js"`): `street` with a landmark at its end, `giant` (shop shaped like a thing, shutter opens; shapes in SHAPES, add the shape of the story), `hedge`, `banner`, `shadowOf`, `snackTable` (enemies sit down together), `bill` (rolls longer and longer; hang it below the chin), `mound` (hill that grows and buries the place), `pile` (wall of the same thing), `balance`, `portraits` (wall full of the same face or thing), `chandelier`. Use what the script needs, not all of them. Never build his pictures again: no paint tin shop, no chess palace, no red sports car, no toll booth, no golden mayor with top hat, no pizza with table, no canal under a volcano, no 100 note beside a soup.
- **Growth is seen three ways:** the thing piles up beside the person, then it is higher than he is, then a wide or high view shows the whole place full of it.
- **Two sides, two worlds:** when two people or shops compete, each side has its own two colours everywhere (walls, counter, awning, clothes, lamps) and they face each other, so that one is seen through the door or window of the other. `hall` and `counter` with a and b.
- **Rooms with life** (user, 2027-01-01): no bare wall and no big ceiling. `W.wallBits` (tube light, framed picture, switch board with wire, poster, crack, lizard), `W.fan` with .spin(t), `W.sunbeam` from window or door (day warm, night "#9db8ff" with a lamp near the person), shelf, calendar, hooks with clothes. The ceiling fills at most the top sixth, except when the story is up there. At night inside: less sun, lamps at half power, one warm pool of light where the action is.
- **Inside is a real inside:** the camera goes in through the door or window, the street is seen from inside and the people inside from the street.
- **Places that can be seen from every side** (user, 2027-01-01): the home place has no empty back. `X.square` = streets or a square with houses on all four sides (`skip` leaves a slot free for the hero house, `.slot(side, n)` gives its place); single houses there with `all: true` (windows on the sides, back door). A room that the camera enters or looks back out of gets its front wall with `X.fourth` (`.door(k)`, `.live(S.cam, keep)`). Before building write down which sides the camera will see; only those are built. Every side has one thing of its own (shop, tree, lamp, parked cycle), so viewers know where they are.
- **The hero thing changes with the story:** `X.states([clean, wet, broken, golden])`, one new state at each step, each with its trace (leaves, puddle, sleeping dog, spider web, price tag).
- **One home place, always new:** weather and time go on with the story (sun, rain, sunset, night with lit windows, fresh morning). When view and light change like this, the camera may stay there up to 16 s.
- **Small jokes at the back:** in 3 or 4 wide stops somebody or something does a small funny thing far from the action (a hen on the stairs, a cat on the roof, faces in the windows, a neighbour who copies him). Silent, small, never in front of the action.
- **A wish or wrong idea is seen for a second on the real thing** (the thief sees a golden one, then it is the old one again).
- **Things build themselves:** a road rolls out (`rollRoad`), fences and lamps `pop` up one by one with a `puff`, a cloth falls from the new house. Never "suddenly it is there".
- **Time in one picture:** pages fly off the `calendar`; or the same frame again and again: sun, rain, sick, older face with grey hair, the ditch deeper each time.
- **Show the reason, do not only say it.** The sentence with the fact gets its own picture: dive into the thing until a crumb is as big as a house, or the reason becomes a small person (`buddy` with BODY.brain, heart, ball or any own group: awake, asleep with cap, angry, shocked). One such moment in a reel, at the TWIST of kind D.
- **A thought becomes a place:** what somebody wrongly believes is played for 2-3 s in the same room (mood `gold`, throne, money in the air) and then it is gone.
- **The great event changes all light:** lava or a big fire lights land and faces itself (`flow`, mood `fire`), the next morning is quiet and pale (`ash`) and shows from high up what is left. Only when the story has such an event. `flow` is also water, tea, paint or oil.
- **The big entrance:** the one behind it all comes out of a bright door on `grandStairs`, first as a dark shape (`actor.tint = "#1a1230"`), then a step into the light, then the thing we know him by (the same note, cap or cup).
- **From above without a roof:** one high view of the whole room or village when something happens in many places at once.
- **Over the shoulder:** in a talk the back of one person is big at the edge and the other one is small and clear; change sides with the answer.
- **The last picture answers the first one:** the same place, thing and angle as at the start, now with the other meaning.
- **Ground:** `land` with one height function for hills, ditches and rocks; `hut` for a round village; `statue` for a proud big man.
- **Groups by clothes:** police, guards, staff: one strong colour for each group, so that nobody has to be explained.
- **Three faces in one frame:** when the victim reads or sees something, hold the frame and let the face go through two or three feelings on the words (angry, proud smile, shock).
- **Words and numbers** only on real things: `sign`, `picture`, `screen`, `PROPS.board`, bills, cheques, maps, price tags. Tamil + easy English, 1-5 words, on the spoken word, big enough for a phone for at least 1.2 s. No subtitles, no floating titles. Amounts are shown as piles that grow (`grow`). Wrong guesses get a red cross.
- **Camera:** `shots`, one long take. `whip` fly there, `pan` fast turn into another place, `sky` up and down into a new day, `zoom` dive into a map or screen, `glide` slow big reveal, `flash` memory, `cut` nearly never. Mix them, never the same three times in a row except whip. Vary close, middle, wide, low and high. Close stops 3-4.5 m, two people 5-6.5 m, place 9-16 m. Use `hits` (small zoom) on a punch word, `shake` on a crash, `lift` to fly over things, `follow` to ride along in a chase. Nothing solid may stand between camera and subject, except on purpose as a quick pass.
- **The camera lives inside the world** (user, 2027-01-01: ours only went from side to side in front of a stage). Do what the references do, no full circle round a person: the same thing is seen from the front, slanting, from the side, from behind and from above, and the way from one view to the next is a curve or a flight. examples/around.js shows every move.
  - `arc` curves round the thing that both shots look at: `{ t, tr: "arc", way: 1 | -1, a: fr(0, 1.2, 0, 5, 150, 6), b: ... }` (yaw 0 front, ±90 sides, 180 behind; pitch 70 from above). A slow move inside a shot from one yaw to another bends by itself.
  - `through` flies along points and looks where it goes: `{ t, tr: "through", d: 1.2, via: [[x, y, z], ...], turn: .7 }`: in at a door, out of a window, close past a lamp, tree or back of a person, over a wall. `turn` = when it starts to look at the new thing (.5 early, .8 late; late for a door).
  - **Top view: not too much** (user, 2027-01-01). Only when the words need it (how many, how big, how alone, a plan seen from above): none to two in a reel, 1 to 2 s each, together under about 8%. `arc` to pitch 65 to 78, then down again on another side.
  - Into a phone, pipe, mind or app: `zoom` into the screen, 0.9 s in `X.tunnel`, `zoom` out into the other world. At most once or twice a reel.
  - **Every view only when it is needed** (user, 2027-01-01): first ask what this line must show (his face = front or slanting; what he sees = from behind him; two against each other = side; where he goes = follow or fly along; how many = high), then choose. No view is there to fill a list. When it is right, a reel is straight from the front about half of the time or less, and has a curve or flight about every 10 to 15 s; a small story in one room may have less. The fast move every 2 s stays, then a slow drift. In a close picture with a feeling the camera stays calm. Every move has a reason in the words (who speaks, where he goes, what is behind it).
  - People: give `dir` (where he faces in the world: degrees, a point, or another person) in every stop that is seen from the side or from behind; then his front, side and back turn by themselves. Who must show his face gets a `dir` towards that camera or a shot from his front.
  - check_story.mjs measures the views and says where the camera goes through a wall, roof or sign. Fix it with `via`, `way` or a shorter distance, never leave it.
- **Light:** `moods` morning, day, evening, night, darknight, storm, room, dream, or an own list of values. Changes may run in the middle of a move.
- **Dark scenes:** as dark as the script wants. `night` is a bright moonlit blue, `darknight` is for a really dark or scary moment. In both the face and the action must be seen at once on a phone: a lamp, torch, window or moon edge on the person.
- **Night:** `lampLight` at each lamp, `lightPatch` in front of lit doors, `torchBeam` for a torch, `glow` for windows. Never plain black.
- **Close things** get `worn(texture, .3-1)`: scratches, stains, dust. New things stay clean.
- **Effects:** `burst` money, coins, confetti, dust, rice (once, at a high point); `stream` smoke, steam, fire, water, sparkle, leaves, snow, sparks (as long as needed); `rain`. Smoke, steam and dust are soft clouds now (`softPuffs`): one cup size .3-.45, a kettle .6, smoke .6-1.5, and `X.puff` for a thing that lands. What the script needs and the kit lacks is built fresh in the same way and saved.
- **Marks:** small logo + handle at the top left (`marks`), `sub:` the time of the spoken word "subscribe" for the bar at the end. During the ASK the story goes on with 2 or 3 living shots; the comment question may stand on a board that somebody holds. The handle may stand small on an object in 1 or 2 shots, never in a close one.
- Everything comes from the time t alone: no Math.random, no counters kept between frames.

### Sound
Sound effects and music entertain, but never cover the voice and never annoy (user, 2027-01-01: the earlier effects were too few and too soft to notice; he wants more of them, and lively music of different kinds with many instruments, only where it is needed, not through the full video; 2027-01-02: still far too few sounds, he wants more of them and always different ones).
- **How:** events.py, recorded ones first: `put(8.2, real('unlock_1'), .2)`, `steps('step_stone', 5, .6)` for sneaking (names: `store.py list sounds`; long ones need `cut`). Work in the WORK folder, where assets is linked. Then `python3 $K/scripts/sfx.py voice.wav cues.json events.py mix.wav` (cues.json = [[0,0],[LENGTH,LENGTH]]).
- **Which:** only for something that is seen (lock, door, steps, coins, till, dog, rooster, snore, crash, rain start, crowd gasp), on the exact moment it happens. **About 16 to 22 a minute** (one every 3 s or so), spread over the whole story, no stretch of more than 6 s without one except the quiet moment; best in the small gaps. Short ones, mostly under 1 s. Every action of a main person that makes a noise in real life is looked at first: put down, pull, open, sit, run, write, tear.
- **Different sounds** (user, 2027-01-02): at least 12 different kinds in a reel, never the same few. Before events.py go through the plan row by row and write beside each stop every sound that its picture would make, then choose the one that is most fun or least expected and not used yet. Write `real('dog')` without a number: each call takes another recording. Ideas by scene (`store.py list sounds` has all):
  - People: gasp, laugh, breath, snore, clap, slap, burp, eat, drink, steps (stone, wood, soft, grass).
  - Tea stall, kitchen: pour, dishes, porcelain, pot, cooking, frying_sizzle, chop_food, knife, matchstick, bubbles.
  - House, office: latch, unlock, creak, door_open, door_close, doorbell, phone_ring, typewriter, typing, pencil, page_turn, book_close, paper, scissors, camera, clock_tick, toilet_flush.
  - Street, shop: bicycle_bell, bicycle_horn, car_horn, car_start, tire_skid, coins, cash, plastic, zipper, bag_grab, steam_whistle.
  - Work: hammer, sawing, drill, dig, wood_chop, chain, lever, metal_hit, clang, spray.
  - Animals: dog, cat, cow, sheep, pig, horse, duck, chicken, rooster, crow, frog, monkey, owl, bee.
  - Nature: leaves, twig_snap, splash, swim, drip, thunder, ice. Funny: spring, pop, squish, whip, tambourine, drumroll, trumpet.
- **Place sounds, the soft layer behind:** every new place gets what it sounds like for its first 3 to 6 s: `place('crowd', 12.0, 16.5)`. Market, wedding = crowd; road = traffic; morning = bird; night = crickets, owl; village, field = forest, wind; kitchen, hotel = cooking, frying_sizzle; sea = ocean_wave; room = clock_tick, fridge; workshop = sawing. 3 to 5 of them, each another one, together under about 45% of the reel, none in the first 5 s, in the quiet moment or together with music (sfx.py takes it out there). They lie far under the voice (7%, in pauses 16%) and under the effects.
- **Where it entertains most:** the strange act, each failed try, one funny reaction (snore, dog, crowd gasp), and the twist, which always gets one clear sound that fits it (lock click, till, door).
- **Never annoying:** one effect at a time (the place sound may go on softly behind it); the same recording at most 2 times; no shrill, long or shocking sounds; none in the quiet moment before the clue, except one soft real one; no funny sound under a sad or serious line.
- **Loudness** is set by sfx.py: up to 32% of the voice while it speaks, up to 63% in pauses, so that a phone plays it and the voice still wins. No effects in the first 5 s (the voice itself is never changed anywhere). No sound for camera moves, text or cuts. He says too loud or too soft: change only UNDER and GAP (effects), AUNDER and AGAP (place sounds) or MUNDER and MGAP (music) in sfx.py.

**Music: only where the story needs it, and only a tune that matches the scene perfectly** (user, 2027-01-01: lower, and never irrelevant). In events.py: `music('comedy', 12.0, 21.5, 'build', feel='funny', scene='he sells air for the third time')` = tune, from, to, part, the one feeling of this scene, what is seen and said there. sfx.py refuses a tune that does not fit the feeling. All tunes are our own, composed in code (`scripts/compose.py`) and played with recorded instruments of an open licence, so there is no song of anybody in them.

| Tune | Feeling | Instruments | Use it for |
|---|---|---|---|
| kuthu | street dance, very lively | parai-like drums, nadaswaram, brass, accordion | celebration, crowd, big win |
| comedy | silly walk | tuba, clarinet, xylophone, banjo | strange act, failed tries |
| heist | sly and cool | slap bass, muted guitar, vibraphone, sax, brass | thief, plan, trick |
| festival | bright feast | trumpet, accordion, fiddle, flute, claps | town joins in, things grow |
| chase | fast run | strings, xylophone, timpani, brass | running, hurry, search |
| suspense | something is wrong | ticking wood, low strings, harp, oboe | night, doubt, before the clue |
| feeling | warm, touching | piano, flute, fiddle, cello | a kind act, sad or true moment |
| victory | proud and big | brass, timpani, strings, bells | twist, last picture |
| village | green and light | flute, sitar, hand drums, guitar | morning, daily life |

- **Match first, then place.** Before events.py write a small table: lines of the script, what is seen, what the viewer should feel there (one word), tune or "no music". Rules for it:
  - The feeling comes from the scene itself, not from the whole story: a funny story has sad, tense and proud scenes too.
  - No clear feeling, or two at once = no music. An explaining line, a question, a number that must be understood = no music.
  - The speed fits what is seen: people run = chase, somebody sneaks = heist, he sits and waits = suspense or nothing. Never a fast tune over a still picture.
  - The feeling changes = the music ends there. It never runs on into the next scene. The next piece is another tune or silence.
  - The twist gets `victory` only when somebody really wins; a funny twist gets `comedy` or only its sound effect, a touching one `feeling`.
  - At the end ask for each piece: if it were taken out, would the scene lose something? If not, take it out.
- **Where:** 2 to 4 pieces, together about 20 to 40% of the reel: the places where the feeling is strongest (often the growing tries and the twist). Every piece starts and ends at a turn of the story, at the start of a sentence or an action, never in the middle of a word. Silence is part of it: no music in the QUIET moment, just before the twist, and under a line that must be understood well.
- **Kinds:** 2 or 3 different tunes that fit the feeling of their scene, never one for everything, and not the same main tune as the last reel. A sad or serious scene never gets a funny tune.
- **Parts:** `build` (light, then groove, then all: best for the growing tries), `groove` (drums, bass, chords: best under many words), `light`, `tune` (melody in front), `full` (short, for a big moment). `start=8` begins with the second half of the tune, which has other instruments.
- It lies low: about 10% of the voice while it speaks, up to about 19% in pauses and after the last word, and goes down by itself under a sound effect. It is felt more than heard; the sound effects stay clearly above it.
- A tune is missing (store not reached): comedy and suspense are in this skill. A new kind is needed: write it in compose.py like the others, run it, look at it with the clash test (long notes one half tone beside the chord), save the folder in assets/music.
Read what sfx.py prints (too many, too few, too alike, long without an effect, too soft, share of music and place sounds) and fix it. Then `check_sound.py raw.wav voice.wav NAME.html` must say OK four times (it takes fx.wav, which sfx.py writes, out of the mix and proves that the voice is unchanged).

### Check, then send
1. `node $K/scripts/build.mjs . NAME`
2. `node $K/scripts/stills.mjs NAME.html all .5` and look at **every** sheet. Then faces, hands, things in the hand, words and joins large: `S=1 node ... NAME.html 3.2 17.5 ...`.
3. Look for: people cut off or hidden, faces covered by hands, things floating or inside others, words cut or too small, empty ground or wall filling the picture, the same-looking picture for more than about 8 s (one place at most 8 to 10 s in a row, see "4 to 5 places"), a stop whose light does not fit the script or hides the face or action, a door or furniture in front of a face, somebody who vanishes between two keys, the action not matching the spoken words. Write the list with times, fix all of it, look again.
4. `node $K/scripts/check_story.mjs NAME.html` must say GO. It takes 3 to 8 minutes for a full reel: start it in the background and look at the sheets meanwhile.
   Its WARN lines are for judging, not for blind fixing: dark stops are right when the script wants them; people who hold one pose get more actions unless it is planned.
   "feelings" should be under 1.8 s over all. Look at a close picture of the main person every .25 s for 3 s: can the story be read from the face alone, without words?
5. Mouths: one large sheet of the talking and laughing people (`S=1`). Clean outline round the whole mouth, nothing round inside it but tongue and teeth.
6. Put about 10 of our stops beside style-notes: as rich, clear and alive as there? Are there 4 to 5 places with one home place that changes, the theme in the world, a near thing, a landmark, no empty lower half? What is weaker is made better before sending, not after he complains.
7. Watch the first 5 s at .25 s steps. The hook must be understood without sound.
8. Look at the 3 best moments (`big`) again, large: is the laugh really funny without sound, is the twist clear in one picture? Then name the 3 weakest stops and make them better.
9. Test one short draft export in the page if something in the player was changed.
Then send the HTML. Tell him: make the Fast Draft first, note the times that need a fix, then the Full Export; Chrome on a computer is best. Say what was not checked: sound by ear, and playing on his own device.
Source: the story is kept inside the HTML (script tag id "source"), so a later chat can go on from that file.

### Title and description (always with the HTML; user, 2027-01-01)
Read the script again first: every fact comes from it. Everything is in Tamil | English mix, each text in its own copy block, in this order:
1. **Title**, the best one: `Tamil hook | Short English line #shorts`. Tamil first, because a phone cuts the end. The Tamil part is the strange act of the hook, with its number, and leaves one open question. At most 100 characters with everything, one emoji.
2. **Description:**
   - Tamil hook in 1-2 sentences that ends in the open question, then the same in one English line (these are seen before "more").
   - Watch till the end, Tamil | English.
   - The ask of this story, the same as in the video: share with the kind of friend from the script, then the comment question, each Tamil | English.
   - `இது ஒரு கற்பனை கதை. | This is a fictional story.`
   - Subscribe line with the name of the channel of this video.
   - 4-5 hashtags: #shorts #tamilstory #tamilshorts #twiststory and one of the topic or #tamil.
3. **Two other titles** from another side of the story (the thing, a funny side person), same form.
4. **Pinned comment:** one line, Tamil | English, the comment question in a playful way.
5. One sentence why the first title is best, and the word that must stay out of title and comment because it gives the twist away.

Rules: never tell or hint the twist, its place or who did it. No false promise, no "viral", no claim that it really happened. Respectful form (பாருங்க, அனுப்புங்க). Tamil as people speak, English easy. Not the same opening words as the last reels in reels.csv. Count the title length with code. Save the chosen title with `store.py reel`.

Example (lock thief): `50 வீட்டு பூட்டை உடைச்சான், ஒரு ரூபா கூட எடுக்கல! 😳 | The Strangest Thief #shorts`; kept out: "locker".

## Never
- Copying a story, character, shot or line of another channel, or using known cartoon characters, real brands or real logos.
- An HTML with a known fault.
- An HTML without title and description in the same reply.
- Prompts or scripts as files.
