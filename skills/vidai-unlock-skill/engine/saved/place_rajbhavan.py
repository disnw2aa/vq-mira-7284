# place | rajbhavan | Governor's house: white mansion with pillars, gate and lawn
INK = '#2a1a16'
def rajbhavan(c):
    K.sky(c, 'day', (320, 160)); [K.tree(c, x, 760) for x in (110, 250, 1690, 1820)]; c.r(380, 360, 1540, 740, '#fbf8f0', INK, 6); c.r(350, 330, 1570, 376, '#e9e2d0', INK, 5); c.p([(720, 340), (960, 210), (1200, 340)], '#fbf8f0', INK, 6)
    for k in range(6): x = 740 + k * 82; c.r(x, 380, x + 32, 740, '#ffffff', INK, 4)
    for x in (430, 550, 1270, 1390): c.r(x, 440, x + 80, 560, '#7fb2d6', INK, 5); c.r(x, 610, x + 80, 730, '#7fb2d6', INK, 5)
    K.ground(c, 750, 'grass'); c.p([(860, 750), (1060, 750), (1260, 1080), (660, 1080)], '#e2cfa8', INK, 4)
newbg('rajbhavan', rajbhavan, outdoor=True, tex='canvas')
