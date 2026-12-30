# place | chettinad | Karaikudi street with a big Chettinad house: pillars and tiled roof
INK = '#2a1a16'
def chettinad(c):
    K.sky(c, 'day', (1650, 150)); c.r(260, 330, 1660, 806, '#f3dfb2'); c.p([(220, 340), (1700, 340), (1600, 230), (320, 230)], '#b0583a'); [c.l([(330 + 90 * k, 235), (300 + 95 * k, 338)], '#8a3f28', 4) for k in range(15)]
    c.r(260, 470, 1660, 500, '#b0583a'); [(c.r(x, 500, x + 44, 780, '#7a4a2a'), c.r(x - 12, 500, x + 56, 526, '#d9a24a'), c.r(x - 12, 764, x + 56, 790, '#d9a24a')) for x in range(320, 1640, 210)]
    [K.window(c, x, 366, 110, 86) for x in (380, 620, 1190, 1430)]; K.door(c, 960, 790, 190, 270); c.r(230, 786, 1690, 812, '#c9a877'); K.tree(c, 110, 806, 1.2); K.tree(c, 1800, 806, 1.2); K.ground(c, 806, 'road')
newbg('chettinad', chettinad, outdoor=True, tex='brush')
