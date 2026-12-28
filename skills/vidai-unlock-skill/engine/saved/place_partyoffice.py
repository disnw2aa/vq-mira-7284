# place | partyoffice | party office in Chennai at night with lamps and flowers
import random
INK = '#2a1a16'
def partyoffice(c):
    K.sky(c, 'night', (240, 170)); K.building(c, 520, 806, 900, 470, '#c9bfae', 'கட்சி அலுவலகம்', 3, '#5a4a4a'); K.tree(c, 330, 806, 1.1, '#2f5a3a'); K.tree(c, 1620, 806, 1.2, '#2f5a3a'); K.lamp(c, 440); K.lamp(c, 1510)
    r = random.Random(3); [c.e(x, 800 + r.randrange(-8, 10), 17, 20, r.choice(('#1e1826', '#2a2030', '#241c2c')), None) for x in range(0, 1920, 30)]; K.ground(c, 818, 'road')
newbg('partyoffice', partyoffice, outdoor=True, tex='canvas')
