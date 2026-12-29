# place | filmset | film studio with camera, lights and a painted set wall
INK = '#2a1a16'
def filmset(c):
    K.wall(c, 'grey'); c.r(520, 150, 1500, 806, '#e9d3a6'); K.window(c, 640, 260, 240, 240); K.door(c, 1180, 806, 200, 400); c.l([(520, 806), (420, 806), (520, 420)], '#7a5232', 14)
    c.r(0, 40, 1920, 66, '#5a6272'); 
    for x in (260, 960, 1640): c.r(x - 60, 66, x + 60, 130, '#23262e'); c.e(x, 134, 54, 18, '#fff3c4'); c.glow(x, 170, 130, (255, 240, 180, 120))
    c.l([(1720, 600), (1630, 880)], INK, 12); c.l([(1720, 600), (1810, 880)], INK, 12); c.r(1610, 480, 1830, 610, '#3a4250'); c.r(1560, 510, 1612, 580, '#23262e'); c.e(1670, 450, 46, 46, '#4a5262'); c.e(1770, 450, 46, 46, '#4a5262')
    K.ground(c, 804, 'cement')
newbg('filmset', filmset, tex='grain')
