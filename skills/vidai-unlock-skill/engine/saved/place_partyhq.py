# place | partyhq | big party head office in Chennai in daylight: white building, balcony, gate, trees, bunting (no real party emblem)
INK = '#2a1a16'
def partyhq(c):
    K.sky(c, 'day', (1640, 170)); [K.building(c, x, 800, 300, h, f, None, 3, r) for x, h, f, r in ((-60, 380, '#e9cfae', '#b9805a'), (1660, 420, '#d5dfe6', '#8795a3'))]
    K.tree(c, 330, 806, 1.15); K.tree(c, 1600, 806, 1.1)
    c.r(440, 250, 1480, 800, '#fbf7ec', INK, 6); c.r(410, 220, 1510, 268, '#e4d8bd', INK, 5); c.r(800, 150, 1120, 222, '#fbf7ec', INK, 5)
    [(c.r(x, y, x + 104, y + 104, '#8ec8ea', INK, 5, 4), c.l([(x + 52, y), (x + 52, y + 104)], INK, 3)) for x in (490, 640, 1176, 1326) for y in (310, 480)]
    c.r(800, 300, 1120, 440, '#bfe0ee', INK, 5); c.r(770, 440, 1150, 476, '#e4d8bd', INK, 5); [c.r(x, 400, x + 12, 442, '#c9b58c', INK, 2) for x in range(784, 1140, 30)]
    c.r(850, 560, 1070, 800, '#8a5a30', INK, 6, 6); c.l([(960, 560), (960, 800)], INK, 5)
    K.board(c, 960, 520, 420, 66, 'கட்சி அலுவலகம்', px=48)
    c.r(430, 730, 800, 806, '#e9dfc8', INK, 5); c.r(1120, 730, 1490, 806, '#e9dfc8', INK, 5); [c.r(x, 706, x + 46, 806, '#d9c9a4', INK, 4) for x in (770, 1104)]
    K.ground(c, 806, 'cement')
newbg('partyhq', partyhq, outdoor=True, tex='canvas')
