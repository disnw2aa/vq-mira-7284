Vidai Unlock engine v2 (Python + Pillow + numpy + ffmpeg; OpenCV and fontTools optional but wanted)
render.py prep | sheet | video   one command for audio, contact sheet, parallel resumable render + sounds + mux; after a change only the changed 10 s clips are rendered again
align.py      script to audio timing        analyze.py   quality gate (errors must be 0)      sound.py  small own-made sounds
vid_main.py   scene engine                  vid_core.py  text, pills, voice                  cut_tiles.py  cuts picture sets
vid_bg*.py    51 backgrounds + textures     vid_info*.py 49 infographics + colour themes      vid_people.py 38 people, faces, poses, walking, sitting   vid_kit.py  drawing kit for fresh backgrounds
vid_board.py 12 coloured boards + handwriting + 34 drawings
vid_fx.py  envelope, stamp, fort, flags...
Fonts: Kavivanar (handwriting) and Mukta Malar ExtraBold by Ek Type, SIL Open Font License (fonts/OFL*.txt). Map outlines: DataMeet India community, CC BY 4.0

vid_flags.py  flags (country drawings: flag-icons 7.9.0 by Panayiotis Lipiridis, MIT, see LICENSE-flag-icons.txt; all flags are cut from the sheet flags.png with flags.json)
vid_place.py  picture styles, turned scenes (side='R'), host shots, entries, news desk
vid_mystery.py  the secret object that runs through the video (box envelope photo door jigsaw)
vid_symbols.py  party election symbols (our own drawings), CHECKED = date of the last web check, newsym() for new ones
thanks.py       the 10 s thank-you ending, added by render.py; thanks_music.flac = its music (our own, made by thanks_music.py)
vid_dress.py    dresses of the two hosts, chosen by the place and mood of the scene
saved/          people, places, icons, flags, symbols and dresses made for earlier videos, one file each, loaded by themselves
join.py         Double mode: checks, cuts and joins two voices with the join map -> voiceover.wav script.txt phrases.json turns.json
