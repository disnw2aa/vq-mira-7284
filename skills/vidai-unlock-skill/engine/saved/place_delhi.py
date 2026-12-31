# place | delhi | Delhi: big round building with pillars, wide lawn (own simple drawing)
INK = '#2a1a16'
def delhi(c):
    K.sky(c, 'day', (1600, 150)); c.e(960, 330, 230, 70, '#c98a5a', INK, 5); c.r(420, 330, 1500, 720, '#e6bd8a', INK, 6); c.r(390, 300, 1530, 352, '#c98a5a', INK, 5); c.r(390, 700, 1530, 760, '#b5764a', INK, 5)
    for k in range(17): x = 450 + k * 63; c.r(x, 360, x + 30, 700, '#fbe6c6', INK, 4); c.r(x + 32, 372, x + 60, 700, '#8a5636', None)
    [K.tree(c, x, 790) for x in (170, 300, 1640, 1790)]; K.ground(c, 780, 'grass')
newbg('delhi', delhi, outdoor=True, tex='canvas')
