# place | teashop | roadside tea shop in the morning
import random
INK = '#2a1a16'
def teashop(c):
    K.sky(c, 'morning', (1640, 170)); K.palm(c, 1780, 806) if False else K.tree(c, 1740, 806, 1.25)
    c.r(180, 330, 1180, 806, '#e9c79a'); c.r(230, 440, 1130, 640, '#4a3020'); [c.p([(150 + k * 132, 300), (282 + k * 132, 300), (282 + k * 132, 410), (150 + k * 132, 410)], '#d63a4a' if k % 2 else '#fff4dc') for k in range(8)]
    K.board(c, 665, 240, 520, 96, 'டீ கடை', px=66); c.r(200, 640, 1160, 806, '#a9713e'); c.r(300, 540, 420, 640, '#c8ccd0'); c.e(360, 540, 60, 16, '#e6eaee'); [c.r(520 + k * 60, 596, 556 + k * 60, 640, '#c8743a', INK, 3) for k in range(6)]; c.r(960, 530, 1090, 640, '#7a4c28'); c.e(1025, 585, 34, 34, '#e9d9a8')
    c.r(1280, 720, 1640, 746, '#8a5a30'); [c.r(x, 746, x + 20, 806, '#6a4226') for x in (1300, 1600)]; K.ground(c, 804, 'mud')
newbg('teashop', teashop, outdoor=True, tex='brush')
