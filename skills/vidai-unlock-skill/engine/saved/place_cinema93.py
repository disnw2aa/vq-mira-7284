# place | cinema93 | old Tamil cinema theatre from outside in the evening
import random
INK = '#2a1a16'
def cinema93(c):
    K.sky(c, 'evening', (260, 190)); K.building(c, 1380, 806, 420, 300, '#d8b890', floors=2)
    c.r(420, 230, 1300, 806, '#e8c89a'); c.r(390, 200, 1330, 250, '#a3323e'); c.r(520, 300, 1200, 500, '#5a2a4a'); [c.e(540 + k * 40, 300 + j * 200, 9, 9, '#ffe08a', None) for k in range(17) for j in (0, 1)]
    c.p([(640, 480), (720, 350), (800, 480)], '#f0a52e'); c.e(720, 352, 34, 38, '#a86a42'); c.p([(900, 480), (980, 360), (1060, 480)], '#6fb5e0'); c.e(980, 362, 34, 38, '#c08a60')
    c.r(560, 590, 740, 806, '#7a4c28'); c.r(980, 590, 1160, 806, '#7a4c28'); c.r(790, 610, 930, 740, '#3a2a30'); K.board(c, 860, 560, 260, 62, 'டிக்கெட்', px=44)
    K.palm(c, 200) if False else K.tree(c, 180, 806, 1.2); K.lamp(c, 1360); K.ground(c, 804, 'road')
newbg('cinema93', cinema93, outdoor=True, tex='brush')
