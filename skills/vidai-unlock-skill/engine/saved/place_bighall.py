# place | bighall | grand hall with one big open wooden door
import random
INK = '#2a1a16'
def bighall(c):
    K.wall(c, 'cream', '#e0c48a'); c.r(640, 120, 1280, 806, '#5a3a24', INK, 8, 10); c.r(690, 170, 1230, 806, '#fff3c4', INK, 5); c.glow(960, 460, 300, (255, 236, 150, 170))
    c.p([(690, 170), (500, 110), (500, 840), (690, 806)], '#8a5630'); c.p([(1230, 170), (1420, 110), (1420, 840), (1230, 806)], '#8a5630'); [c.p([(a, 230 + k * 280), (b, 200 + k * 290), (b, 430 + k * 300), (a, 440 + k * 280)], '#75461f', INK, 4) for a, b in ((665, 530), (1255, 1390)) for k in (0, 1)]
    c.e(656, 500, 11, 11, '#f7c948'); c.e(1264, 500, 11, 11, '#f7c948'); K.ground(c, 806, 'tile')
newbg('bighall', bighall, tex='grain')
