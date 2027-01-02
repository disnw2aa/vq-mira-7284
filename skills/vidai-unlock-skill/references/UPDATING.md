# Updating the skill or the script file
**Only when he says "update".** You may suggest at any time: show a short numbered plan first and wait. All fixes of one chat are one version.

1. `add_repo` (disnw2aa/vq-mira-7284, access `push`). Start from the GitHub copy: `skills/vidai-unlock-skill/` or `skills/script-writer/vidai-unlock-script-writer.md`. Copy it to a work folder with the same name and edit that copy; the saved skill in Claude is read-only. If Claude and GitHub have different numbers, ask him first which one to start from.
2. Test what was changed.
3. `python3 tools/release.py diff NEW` and READ it. Fill the record from what really changed, never from memory. A rule that disappeared by mistake is put back.
4. `python3 tools/release.py publish NEW /mnt/user-data/outputs --added "..." --changed "..." --removed "..." --why "..."` in short plain English. It saves the old version in `old-versions/`, gives the next number, adds the row to the record sheet, uploads and builds the file.
5. Send the file with SendUserFile. Say the number, what was added, changed and removed, and that Claude keeps using the old one until he saves the new file.

Old backups and old rows are never changed or deleted.
**Going back:** he names a version. Send him `old-versions/video-skill/video-skill-<number>.skill` or `old-versions/script-writer/script-writer-<number>.md`. To make it the newest on GitHub too, publish it as the next number with the reason "back to <number>".
**At most 200 files and no zip inside:** Claude refuses another skill file. The saved drawings (`engine/saved/`) are on GitHub only and are left out of his file; `publish` prints the number of files.
**Face pictures (`engine/heads/`)** are in the .skill file for him only. Before you build it, `publish` takes them from the saved skill by itself; look at the line `face pictures:` and check that no leader is missing.
**The repo is public:** never upload his face sheets, voices, videos, full scripts, uploaded photos, passwords or personal details.
