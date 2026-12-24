# Idea list and topic suggestions
Separate from the script file (user rule 2026-12-24): never put idea rules or idea titles into `vidai-unlock-script-writer.md`. This has nothing to do with making a video either: do not ask the questions of SKILL.md section 1.

**The list is only on GitHub:** `records/content-ideas.csv` in the public repo `disnw2aa/vq-mira-7284`. Columns: `Part` (**Done** = videos we made, **Not done yet** = ideas), `Title`, `Short description`, `Views`, `From` (channel). No scripts or personal details in it. Read it from there every time.

```
python3 tools/ideas.py list                                                    # highest views first
python3 tools/ideas.py add rows.json                                           # [["Not done yet", "title", "short brief", "view count", "channel"], ...]
python3 tools/ideas.py done "title in the list" "title of our video" "brief"
python3 tools/ideas.py views "title in the list" 583000
```
Saving needs `add_repo` (owner disnw2aa, repo vq-mira-7284, access `push`) first. Say "saved" only when it prints `uploaded to GitHub`.

## He sends a YouTube channel link
Open its Videos page in his connected browser, scroll to the end and read titles, views and descriptions as page text (JavaScript or page text, not screenshots: they cut the text). Take the exact view count from each video page.
1. Keep only videos with **more than 50,000 views**, or the limit he names. Never save the others.
2. Write a short brief of 1 or 2 lines in our own words.
3. Save them with view count and channel name. **The view count is always saved.**
4. A title that is already in the list: only bring its views up to date.
5. Show him a table with views and titles, and say how many were saved.

## He sends titles or ideas
Save all of them in Not done yet, or in Done if he says they are made. Keep his titles as he wrote them; no brief = write one short line. Views only if he gives them. Skip only an exact same title.

## He asks for ideas
1. Read the full list. See which people, questions and titles got the most views and what is already done. Our own videos count more than other channels.
2. Search the web with today's date (3 to 6 searches): what is happening in Tamil Nadu politics, coming anniversaries, which Tamil political videos get views now.
3. Give the best **10 new ideas** in a table: number, kind, title, one line about the story, main people, score. Three kinds: **old topic, new way** (from Done, with another person, question or turning point), **saved title made stronger** (our own title and angle, never a copy), **totally new**.
4. Score, 10 points: two people everybody in Tamil Nadu knows 3 | a clear win, loss, fall or comeback 2 | one simple "why?" a 15-year-old understands 2 | a true secret that explains the answer 2 | a fresh reason to watch now 1. **Only 7 or more.** Law and issue topics must start with a person.
5. Titles: start with Why or A vs B, a famous name in the first 3 or 4 words, a clear result word, simple English, 45 to 65 characters.
6. At most 4 of the 10 about the same leader, at least 3 that stay interesting for years. Mark the **top 3**, say in one line why the first one is best and which saved videos show that it works.
7. If an idea is close to a video in Done, say which one and what is different.
8. An idea is not a fact yet: write no unchecked number or claim as true. Never promise a view count. No support for or attack on any party or person.
9. He says "save": put those ideas in Not done yet. He picks one: he takes it to the script file as his own topic.

## Done list
- After the full video is delivered, save it in Done by yourself, with its title and one line about it. If it came from Not done yet, it moves.
- He says a script or video is done: the same.
- He tells the views of our own video: save them with `views`.
