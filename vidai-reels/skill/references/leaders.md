# Leaders: faces, clothes, hands

## CM Vijay (C. Joseph Vijay, Tamil actor and politician, TVK)
User rule, 2027-01-02: in **every** reel he is in, always this face: `assets/people/cm_vijay.js`. Only he, no other Vijay. **Only two dresses:**

| Look | When |
|---|---|
| `cmLook` black coat, white shirt, black pants | when he is Chief Minister: from the oath on 10 May 2026 |
| `hero` white shirt, brown pants | everything else: before that, as actor, in the campaign |

Never another colour. Never the head with closed eyes (number 3). Seen as a young man (1992): only from behind, `look: "back"`.
```js
import { hero, cmLook, ready } from "assets/people/cm_vijay.js";
export default { ready, DUR: ..., moods, shots, build(S) { const V = S.actor(hero, [...keys], { res: 1.3 }); ... } };   // ready is needed, or the faces are empty
```
A change of dress in one story = two actors: the first gets `hide: true` at the moment the second one appears.

## A new leader
1. Look in the store first (`store.py list NAME`). Use a saved face as it is.
2. Not there: look up on the web how he really looks today (hair, beard, glasses, usual dress), then give the user one copy-ready picture prompt. He makes the picture and sends it. Never take a photo from the web into the video.
```
One image, plain flat green background (#00FF00), 2 rows with 3 heads each, big gaps between them. The same man six times: [NAME], Tamil politician, [age, hair, beard or moustache, glasses], drawn as a friendly 2D cartoon with thick black outlines and soft shading, respectful, not ugly. Only the head, cut off cleanly under the chin, NO neck, NO shoulders. Every head looks straight at us, completely upright, not tilted, all the same size. Eyes open in all six. Feelings in this order: 1 calm small smile, 2 happy with teeth, 3 surprised with open mouth, 4 worried, 5 thinking, 6 serious and calm. No text, no shadow, no other objects.
```
3. `python3 scripts/cut_face.py PICTURE.png name "smile:0 happy:1 laugh:1 proud:0 shock:2 awe:2 curious:4 think:4 worry:3 gulp:3 sad:3 rest:5" --skin "#c98a5a" --hair "#1a1a1a"`. Skin = the real colour of the face in the picture. Heads tilted: `--tilt`. Heads with a neck: `--jaw` with points along the line under the beard, read from NAME_grid.jpg.
4. In NAME.js set the clothes he really wears (shirt and veshti, coat, party towel as `towel`), build and height. Look at him in a still from the front, side, behind and close, then save him: `store.py save people NAME.js "who, and which dress when"`.
The names of feelings are those of FACE in kit/actor.js; what the map does not name uses `rest`.

## Body and hands (the faults of the first reel)
- Head a little big, but in proportion: about as in the saved ones. The picture never brings its own neck; the kit draws neck, collar and lapels.
- Hands have the colour of the skin. Good poses: cross, hips, think, pray (vanakkam), wave, point, reach, hold (paper), idle with arms that swing while walking.
- `think` needs `look` between -.5 and .5, or the hand is hidden behind the head.
- Before `point` or `reach` the key before already has the same `look`, or the arm points to the wrong side for a moment.
- Holding a pole, rope or door: give a pose with numbers (`pose: [[x, y, bend, "climb"], [...]]`, 289 units are one metre) and stand 25 cm in front of it. Never a pulling pose into the air.
- Behind a podium: a small podium (scale .8) and he stands a little higher, so that the dress is seen.

## Check before sending
`node scripts/zoom_leader.mjs NAME.html` shows every leader large at each change of pose, just after it and in the middle (leader_1.jpg, leader_2.jpg ...; or give times). Look at every picture for: gap or line between head and neck, collar, skin where none belongs, hand in the collar or behind the head, hand inside the body, arm on the wrong side, face that does not fit the moment. Then look for things in front of him.
