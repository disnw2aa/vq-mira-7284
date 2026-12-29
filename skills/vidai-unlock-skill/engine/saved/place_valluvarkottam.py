# place | valluvarkottam | Valluvar Kottam in Chennai: the big stone temple chariot
INK = '#2a1a16'
def valluvarkottam(c):
    K.sky(c, 'morning', (330, 190)); K.tree(c, 150, 806, 1.3); K.tree(c, 1790, 806, 1.3); K.tree(c, 1590, 806, .9)
    S = '#cdb48c'; D = '#b0966c'
    c.r(700, 590, 1220, 740, S); c.r(670, 566, 1250, 600, D); [c.r(724 + 82 * k, 616, 776 + 82 * k, 720, D, INK, 4) for k in range(6)]
    [(c.e(x, 740, 72, 72, D), c.e(x, 740, 50, 50, S, INK, 4), [c.l([(x, 740), (x + dx, 740 + dy)], INK, 5) for dx, dy in ((48, 0), (-48, 0), (0, 48), (0, -48), (34, 34), (-34, -34), (34, -34), (-34, 34))], c.e(x, 740, 13, 13, INK)) for x in (770, 1150)]
    c.r(780, 430, 1140, 570, S); [c.r(806 + 84 * k, 450, 846 + 84 * k, 566, D, INK, 4) for k in range(4)]; c.r(750, 404, 1170, 436, D)
    for k in range(5): w = 180 - 32 * k; c.p([(960 - w, 404 - 46 * k), (960 + w, 404 - 46 * k), (960 + w - 30, 358 - 46 * k), (960 - w + 30, 358 - 46 * k)], S if k % 2 else D)
    c.e(960, 156, 30, 26, '#d9a72e'); c.p([(952, 134), (968, 134), (960, 96)], '#d9a72e'); K.ground(c, 804, 'grass')
newbg('valluvarkottam', valluvarkottam, outdoor=True, tex='brush')
