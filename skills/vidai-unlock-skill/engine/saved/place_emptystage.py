# place | emptystage | empty open-air stage at dusk with empty chairs
import random
INK = '#2a1a16'
def emptystage(c):
    K.sky(c, 'evening', (1640, 260)); K.hills(c, 640, '#7a6a80', 1); c.r(420, 200, 1500, 240, '#5a4a4a'); [c.r(x, 220, x + 26, 720, '#6a5a50') for x in (430, 1464)]; c.r(456, 240, 1464, 640, '#7a4a5a'); c.r(360, 690, 1560, 806, '#8a5a38'); K.lamp(c, 200); K.ground(c, 804, 'mud')
    [(c.r(x, 838, x + 84, 850, '#b0384a', INK, 4), c.r(x + 4, 772, x + 80, 838, '#c8485a', INK, 4, rad=8)) for x in list(range(40, 380, 110)) + list(range(1560, 1880, 110))]
newbg('emptystage', emptystage, outdoor=True, tex='brush')
