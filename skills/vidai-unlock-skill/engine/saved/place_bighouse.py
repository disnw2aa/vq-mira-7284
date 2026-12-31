# place | bighouse | very big old family house with a closed gate
INK = '#2a1a16'
def bighouse(c):
    K.sky(c, 'day', (240, 150)); c.r(420, 330, 1500, 780, '#f4dcae', INK, 6); c.p([(370, 340), (560, 190), (1360, 190), (1550, 340)], '#b8503a', INK, 6); c.r(760, 210, 1160, 330, '#f8e8c6', INK, 5); c.p([(730, 220), (960, 110), (1190, 220)], '#b8503a', INK, 6)
    for k in range(8): x = 450 + k * 135; c.r(x, 400, x + 80, 520, '#7fb2d6', INK, 5); c.l([(x + 40, 400), (x + 40, 520)], INK, 4)
    for k in range(9): x = 440 + k * 127; c.r(x, 560, x + 26, 780, '#fff6e0', INK, 4)
    c.r(860, 590, 1060, 780, '#7a4226', INK, 6); c.e(1030, 690, 8, 8, '#f7c948', INK, 3); K.ground(c, 780, 'mud')
    [c.r(x, 720, x + 16, 850, '#5a4636', INK, 3) for x in list(range(20, 380, 44)) + list(range(1560, 1910, 44))]; c.r(0, 742, 390, 758, '#5a4636', INK, 3); c.r(1545, 742, 1920, 758, '#5a4636', INK, 3)
newbg('bighouse', bighouse, outdoor=True, tex='canvas')
