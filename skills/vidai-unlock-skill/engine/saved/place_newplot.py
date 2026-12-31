# place | newplot | empty land with a small new house being built: foundation, bricks, open door
INK = '#2a1a16'
def newplot(c):
    K.sky(c, 'day', (1620, 160)); K.hills(c, 520, '#a9cfa2', 1); K.ground(c, 720, 'mud'); [K.palm(c, x, 730) for x in (120, 1800)]
    c.r(640, 700, 1300, 760, '#b9b4aa', INK, 6)
    for r in range(4):
        for k in range(10 - r): x = 660 + k * 62 + (r % 2) * 20; c.r(x, 660 - r * 38, x + 60, 698 - r * 38, ('#d9734a', '#c9623c')[(k + r) % 2], INK, 3)
    c.r(1120, 470, 1230, 700, '#8a5a34', INK, 5); c.r(1136, 486, 1214, 700, '#ffe9a8', None); [c.l([(x, 300), (x, 700)], '#8a6a3a', 9) for x in (650, 1290)]; c.l([(650, 420), (1290, 420)], '#8a6a3a', 8)
    [c.r(1420 + (k % 4) * 58, 730 - (k // 4) * 34, 1474 + (k % 4) * 58, 762 - (k // 4) * 34, '#d9734a', INK, 3) for k in range(10)]
newbg('newplot', newplot, outdoor=True, tex='canvas')
