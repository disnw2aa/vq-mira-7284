# Example of people and places made fresh for one script. Copy the idea, not the drawing.
def petrol(c):
    K.sky(c, 'morning'); K.hills(c, 640, '#c9d9a8'); K.building(c, 1330, 806, 380, 330, '#f3f7fb', 'பெட்ரோல் பங்க்', 2, '#d63a4a'); K.tree(c, 160)
    K.ground(c, 804, 'cement'); K.pump(c, 760, 812); K.pump(c, 1000, 812, '#2f7fd0'); K.auto(c, 1240, 830, .9)
newbg('petrolbunk', petrol, outdoor=True, tex='halftone')

def umbrella(p, L, hs):                     # extra object in the right hand, drawn in body coordinates (feet y = 0, up is minus)
    x, y = hs[1]
    p.line([(x, y), (x, y - 150)], '#5a3a24', 8, False)
    p.poly([(x - 110, y - 140), (x - 60, y - 200), (x, y - 220), (x + 60, y - 200), (x + 110, y - 140), (x, y - 146)], '#2f3a8a')
man('fisherman', skin='#7f4a2b', style='curly', dress='lungi', c1='#f3ecd8', c2='#c8453a', c3='#ffe08a', stache=1, w=.94, extra=umbrella)
folk('nurse', skin='#b87c52', style='bun', dress='churidar', c1='#ffffff', c2='#7fc8e0', c3='#d63a4a', sc='#ffffff', watch=1)

PEOPLE_IN_SCRIPT.update({'மீனவர்': 'fisherman', 'நர்ஸ்': 'nurse'})
PLACES_IN_SCRIPT.update({'பெட்ரோல் பங்க்': 'petrolbunk'})
Sc(1, 'petrolbunk', [HS(300), ('fisherman', 1080, 'talkR', False, 'S1', {'slide': (2150, .9), 'face': 'worried', 'name': 'மீனவர்'}), ('nurse', 1480, 'phone', False, 'S2', {'name': 'நர்ஸ்'})],
   [('tag', 'விலை ஏறிடுச்சு!', 'S1', None), ('p', 'Petrol ₹100', (1080, 300), gold, 64, 'S2', None)])
