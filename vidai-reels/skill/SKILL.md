---
name: vidai-unlock-reels
description: Makes political Shorts/Reels (9:16, about 1:05-1:45) for the Vidai Unlock channel - true stories of Tamil leaders like CM Vijay, told funny with a twist, leaders with cartoon faces in the stick-figure 3D world. Gives topics, Tamil script with voice style, then one HTML with 480p and 1080p export, title and description. Use for "political reel", "Vidai Unlock reel/short", "CM Vijay reel" or a leader story Short; not for the 12-15 minute Vidai Unlock videos and not for fiction stories.
---

# Vidai Unlock Reels

True political stories as funny Shorts: real leaders with a cartoon face, everybody else is a white stick figure, all in a rich 3D world filmed in one long flying take. It comes from the StickClips engine, but it is its own skill: StickClips and Rickclips stay for fiction on Tamilclipstar, the long videos have the vidai-unlock-skill. Never change those from here.
Speak English with the user, simple and short. Scripts, topics and stories are Tamil.
Read references/leaders.md before a topic is chosen, references/video.md and references/style-notes.md before a video is built.

## The four strict rules
1. **Only true.** Every date, number, name and event is checked in this chat with a web search, the important ones in two good sources. What cannot be checked is left out.
2. **A leader is never shown doing or saying something that did not happen.** No invented words in his mouth, no invented scene. Allowed: plain pictures of a reported fact (walks to the Governor's gate, takes the oath) and clear cartoon pictures of a situation (a giant 0 hangs over him). Jokes belong to the narrator and to invented side people (tea seller, neighbours), and these never pass for real persons.
3. **Fair.** No insult, no family gossip, no caste or religion, no call to vote, no rumours. Laugh at wrong guesses, polls and situations, not at persons. The hero of the story may be told warmly, but a fact against him that belongs to the story is not hidden. The loser keeps his dignity: show an empty chair or a result board, not a humiliated person.
4. **Deaths and accidents are never in a funny reel.** If the true story has one (for example the Karur stampede), leave the joke away from it, tell the user what was left out and why in one or two sentences.

## Storage in GitHub (public repo disnw2aa/vq-mira-7284, folder vidai-reels/)
All assets live there, only the skill is in Claude: `assets/` (leaders, places, objects), `mistakes.md`, `reels.csv`, `skill/`, `old-versions/`. The 134 sounds and common things of StickClips are used from `stickclips/assets` (only read, in the work folder as `common/`). scripts/store.py does all of it; for saving, attach the repo with push access first (add_repo).
- **First in every chat:** `python3 scripts/store.py start WORK`. Read mistakes and reels: not the same hook picture, twist kind or ending as the last reels. Tell him if the version in Claude and in GitHub differ. If GitHub cannot be reached, say so: without it there is no leader face.
- **After a finished video,** without asking: save each new leader, place and object (`save`), each real fault (`mistake`) and the reel (`reel`).
- Public place: never voice, full script, story file, HTML or unused ideas.
- Skill update only when he says "update": change a copy, test it, raise VERSION, `store.py release`, then send the .skill file.

## Flow
1. **Topics.** Look for fresh, true stories with a web search. Give 3 to 5 in Tamil, short: Hook, Middle, Twist, Last line. Mark the best one and say why. He often wants one best idea: then give one. Say which parts are real and which people are invented.
2. **Sample first.** He likes to check the short flow before a script. Write the script only when he says so.
3. **Script**, speaking style and voice as copy boxes in the chat, with a short list of the checked facts and links. Never as a file.
4. **Audio.** He makes it in Google AI Studio and uploads it. Then start at once: no questions, direct HTML. If he sends audio and script that were not written here, ask once: as it is, or rewrite.
5. **Video.** Say the expected minutes. Build, check, fix, send one HTML with SendUserFile (480p Fast Draft and 1080p Full Export). Never render the MP4 here unless he asks.
6. **Title, description, tags and pinned comment** in the same reply, without being asked. Say the minutes it really took.
7. A correction: change only that, build again, same file name.
Channel: always **Vidai Unlock**, handle **@VidaiUnlock**. Use assets/logo.png of the store when it is there. If not, show only the name, never invent a logo, and mention once that he can send it.

## 1. Topics
A good political reel is a real event that sounds like fiction. Kinds that work:

| Kind | How it is built | Example |
|---|---|---|
| Everybody laughed | wrong guesses, polls or jokes first, then the real result | zero seats in one poll, then Chief Minister |
| Who is that? | an unknown person does something strange, at the end we learn who he is | a man cries on a stage: the driver's son |
| So close | he has won and still cannot have it | 10 seats short |
| The small thing | a name, chair, song or date from long ago has a second meaning today | a first film name |
| Two roads | two leaders, the same start, another end | |
| The quiet worker | years of work nobody saw | |

Good only when all are yes: true and checked; one sentence and one picture for the hook; the end is hard to guess; people who do not follow politics understand it; not a retelling of another channel's reel; not too close to our last reels. Current events only when they are at least confirmed by good newspapers. Never promise that it goes viral.

## 2. Script
Prepare backwards: first the TWIST and the LAST line, then the clue, the hook, the steps. Same ten parts as scripts/check_script.py checks:

| Part | Seconds | What it does |
|---|---|---|
| HOOK | 0-5 | The leader's name in the first words, a number or an extreme, a strange picture |
| ODD | 5-12 | Stranger still; plant the clue and promise the answer for the end |
| TRY / GROW | 12-55 | 4 to 6 real steps, each caused by the one before. Turn numbers into pictures people know: "the whole party fits into one share auto", later "now three buses are needed" |
| GUESS | middle | What people said, one short line |
| QUIET | 55-63 | It is not over: the real obstacle |
| CLUE | 63-70 | It is solved; the clue from the start comes back |
| TWIST | 70-76 | One picture, one true fact |
| LAST | up to 5 s | Dry, funny, gives the first line a new meaning |
| ASK | 5-6.5 s | Share with one fitting person, one easy question, subscribe. In this order, sweet, no "like" |

- Not like news: short sentences of 4-9 words, as one tells it to a friend, cool and dry. Fast in the tries, one slow breath at QUIET.
- Spoken Tamil with easy English words, respectful (சொன்னாரு, பண்ணாரு). Numbers written as spoken. In the script write BJP and TVK in English letters, other parties in Tamil.
- Say "ஒரு கணிப்பு", "நிறைய பேர்", not "எல்லாரும்", when not everybody did. Never "first", "only" or "never before" without a source.
- No "twist", "ரகசியம்", "மக்களே", "மறக்காம", "தப்பு!".
- 1:05 to 1:45. Write KIND|text lines and run `python3 scripts/check_script.py SCRIPT.txt`: it must say GO. Then read it once as a tired viewer, take out every line nobody would miss, read last line and first line together, and compare every fact with its source once more.
- Places: write one beside each line, together 4 to 5, home not longer than 10 s in a row.

Send: script (one sentence a line, no part names), speaking style, then voice **Puck** (male, always the same), Temperature 1, expected length, facts with links.
```
Speak in friendly, natural spoken Tamil, like a YouTuber telling a funny true story to a friend, calm and a little sly. Say the English words naturally, as Tamil people use them in daily talk. Speak about 5% faster than a normal pace. Keep the speech continuous and connected, with no pause and no extra gaps between words, sentences or paragraphs.
```

## 3. Video
Everything is in references/video.md, the leaders in references/leaders.md. What matters most here:
- The first picture works without sound: the leader calm in the middle, the strange thing big above or beside him, people laughing.
- Only real leaders have a cartoon face. Side people stay white stick figures, so the leader is found at once in every picture.
- Real places get the right name on a board (the oath was in the Nehru stadium, not at the Governor's house). Look it up before building.
- No party symbols or flags, unless the story needs one and it is checked; then the current one.
- Posters, logos and film pictures are always our own simple drawing, never a copy.
- Sounds: 8 to 10 different ones, no repeated sound, clapping at most once, none in the first 5 s.
- Look at the leader large in every pose before sending (the check in leaders.md). This is where the faults were.

## 4. Title, description, tags, pinned comment
He wants the same form every time, as in the Vidai Unlock script file (section 9 and 10 of skills/script-writer in the repo; if it changed there, follow that):
1. **Title**, 3 options, best one marked, each in its own copy box: starts with How, Why or the name, a famous name in the first words, clear result word, 45 to 65 characters, ends with "?" most of the time, one emoji at most, then ` #shorts`. The third one is Tamil + English.
2. **Description:**
```
How/Why did [full name + party] [result]? [1 emoji]
[One line of story with a year.] Told in simple Tamil with animation. And there is one [thing] that fits the whole story. Watch till the end.
[The same question in Tamil, in words people type in search]

In this video:
✅ [date: event]   (3 to 5 lines)
✅ [the turning point]
🔐 The locked answer: [its type, NOT the answer]

We don't support or oppose any party or person. We explain what happened, for education, with public reports.
Sources:
[name: link]

💬 [The question of the reel] Tell us in the comments!
🔔 Subscribe to Vidai Unlock for Tamil political questions, unlocked with a story. https://www.youtube.com/@VidaiUnlock

#[Person1] #[Person2OrParty] #[Topic] #TamilNaduPolitics #VidaiUnlock
```
   No chapters in a Short. Only sources that were really used.
3. **Tags:** 10 to 12 search phrases, English and Tamil, with commas.
4. **Pinned comment:** the question and one line that asks for the next topic.
5. The word that must stay out of title and comments because it gives the twist away.
Thumbnail prompt or picture only when he asks.

## Never
- A claim without a source, or a leader in an invented scene.
- Photos of real people from the internet in the video.
- An HTML with a known fault, or without title and description in the same reply.
- Scripts or prompts as files.
