# Video: plan, build, sound, check
Read all of it before building. The leaders come first: read leaders.md too.

### Setup (once a chat)
```
K=<this skill folder>; mkdir -p ~/reels/NAME && cd ~/reels && npm init -y && npm i three@0.170 esbuild mediabunny @fontsource/baloo-thambi-2 @fontsource/anek-tamil
pip install --break-system-packages soundfile faster-whisper scipy
```
Work in ~/reels/NAME. If the store has assets/logo.png, copy it there as logo.png; if not, only the name @VidaiUnlock is shown.

### Voice and times
1. `python3 $K/scripts/cut_voice.py raw.wav voice.wav`: .1 s gap in front, first 5 s untouched, long gaps shorter. Speed and volume are never changed. No loudness tool, ever.
2. `python3 $K/scripts/transcribe_words.py` (reads voice.wav and script.txt, writes words.json). TinyASR is the main tool and needs seconds; if it fails or has a big gap, Whisper, the old tool, does it by itself: that runs about as long as the audio plays.
3. `python3 $K/scripts/align.py script.txt words.json lines.json`: time of every line and word. All story times come from here: import lines.json in story.js and use its numbers, never guess.
4. DUR = end of the voice + .6 s.

### Plan (short, for yourself)
Write a table with one row for each camera stop: time, spoken words, place, who does what, what stands on a real thing, camera in, size. About one stop for every 2 s. Then test it:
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
Write story.js. examples/umbrella.js is a small complete one, examples/gallery.js shows every ready person and object. Read kit/world.js and kit/actor.js for the exact options.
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
- **Words and numbers** only on real things: `sign`, `picture`, `screen`, `PROPS.board`, bills, cheques, maps, price tags. Tamil + easy English, 1-5 words, on the spoken word, big enough for a phone for at least 1.2 s. No subtitles, no floating titles. Amounts are shown as piles that grow (`grow`). Wrong guesses get a red cross. Real dates, seats and votes stand exactly as in the sources.
- **Camera:** `shots`, one long take. `whip` fly there, `pan` fast turn into another place, `sky` up and down into a new day, `zoom` dive into a map or screen, `glide` slow big reveal, `flash` memory, `cut` nearly never. Mix them, never the same three times in a row except whip. Vary close, middle, wide, low and high. Close stops 3-4.5 m, two people 5-6.5 m, place 9-16 m. Use `hits` (small zoom) on a punch word, `shake` on a crash, `lift` to fly over things, `follow` to ride along in a chase. Nothing solid may stand between camera and subject, except on purpose as a quick pass.
- **Light:** `moods` morning, day, evening, night, darknight, storm, room, dream, or an own list of values. Changes may run in the middle of a move.
- **Dark scenes:** as dark as the script wants. `night` is a bright moonlit blue, `darknight` is for a really dark or scary moment. In both the face and the action must be seen at once on a phone: a lamp, torch, window or moon edge on the person.
- **Night:** `lampLight` at each lamp, `lightPatch` in front of lit doors, `torchBeam` for a torch, `glow` for windows. Never plain black.
- **Close things** get `worn(texture, .3-1)`: scratches, stains, dust. New things stay clean.
- **Effects:** `burst` money, coins, confetti, dust, rice (once, at a high point); `stream` smoke, steam, fire, water, sparkle, leaves, snow, sparks (as long as needed); `rain`. Smoke, steam and dust are soft clouds now (`softPuffs`): one cup size .3-.45, a kettle .6, smoke .6-1.5, and `X.puff` for a thing that lands. What the script needs and the kit lacks is built fresh in the same way and saved.
- **Marks:** small logo + handle at the top left (`marks`), `sub:` the time of the spoken word "subscribe" for the bar at the end. During the ASK the story goes on with 2 or 3 living shots; the comment question may stand on a board that somebody holds. The handle may stand small on an object in 1 or 2 shots, never in a close one.
- Everything comes from the time t alone: no Math.random, no counters kept between frames.

### Sound
Every reel gets sound effects: they entertain, but never too much and never annoying (user, 2027-01-01).
- **How:** events.py, recorded ones first: `put(8.2, real('unlock_1'), .2)`, `steps('step_stone', 5, .6)` for sneaking (names: `store.py list sounds`; long ones need `cut`). Work in the WORK folder, where assets is linked. Then `python3 $K/scripts/sfx.py voice.wav cues.json events.py mix.wav` (cues.json = [[0,0],[LENGTH,LENGTH]]).
- **Which:** only for something that is seen (lock, door, steps, coins, till, dog, rooster, snore, crash, rain start, crowd gasp), on the exact moment it happens. About 5 to 8 a minute, spread over the whole story, best in the small gaps. Short ones, mostly under 1 s.
- **Where it entertains most:** the strange act, each failed try, one funny reaction (snore, dog, crowd gasp), and the twist, which always gets one clear sound that fits it (lock click, till, door).
- **Never annoying:** one at a time; the same sound at most 3 times; no shrill, long or shocking sounds; none in the quiet moment before the clue, except one soft real one; no funny sound under a sad or serious line.
- **Loudness** is set by sfx.py: up to 22% of the voice while it speaks, up to 45% in pauses, so that a phone plays it and the voice still wins. None in the first 5 s. No music and no sound for camera moves, text or cuts. He says too loud or too soft: change only UNDER and GAP in sfx.py.
Read what sfx.py prints (too many, same sound too often, too soft) and fix it. Then `check_sound.py raw.wav voice.wav NAME.html` must say OK four times.

### Check, then send
1. `node $K/scripts/build.mjs . NAME`
2. `node $K/scripts/stills.mjs NAME.html all .5` and look at **every** sheet. Then faces, hands, things in the hand, words and joins large: `S=1 node ... NAME.html 3.2 17.5 ...`.
3. Look for: people cut off or hidden, faces covered by hands, things floating or inside others, words cut or too small, empty ground or wall filling the picture, the same-looking picture for more than about 8 s (one place at most 8 to 10 s in a row, see "4 to 5 places"), a stop whose light does not fit the script or hides the face or action, a door or furniture in front of a face, somebody who vanishes between two keys, the action not matching the spoken words. Write the list with times, fix all of it, look again.
4. `node $K/scripts/check_story.mjs NAME.html` must say GO.
   Its WARN lines are for judging, not for blind fixing: dark stops are right when the script wants them; people who hold one pose get more actions unless it is planned.
   "feelings" should be under 1.8 s over all. Look at a close picture of the main person every .25 s for 3 s: can the story be read from the face alone, without words?
5. Mouths: one large sheet of the talking and laughing people (`S=1`). Clean outline round the whole mouth, nothing round inside it but tongue and teeth.
6. Put about 10 of our stops beside style-notes: as rich, clear and alive as there? Are there 4 to 5 places with one home place that changes, the theme in the world, a near thing, a landmark, no empty lower half? What is weaker is made better before sending, not after he complains.
7. Watch the first 5 s at .25 s steps. The hook must be understood without sound.
8. Look at the 3 best moments (`big`) again, large: is the laugh really funny without sound, is the twist clear in one picture? Then name the 3 weakest stops and make them better.
9. `node $K/scripts/zoom_leader.mjs NAME.html`: see leaders.md, look at every picture.
10. Test one short draft export in the page if something in the player was changed.
Then send the HTML. Tell him: make the Fast Draft first, note the times that need a fix, then the Full Export; Chrome on a computer is best. Say what was not checked: sound by ear, and playing on his own device.
Source: the story is kept inside the HTML (script tag id "source"), so a later chat can go on from that file.

