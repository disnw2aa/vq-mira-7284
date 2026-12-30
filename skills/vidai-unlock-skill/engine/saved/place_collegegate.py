# place | collegegate | college gate with a bus stop beside it
INK = '#2a1a16'
def collegegate(c):
    K.sky(c, 'evening', (420, 260)); K.building(c, 760, 806, 760, 380, '#e6cfa6', floors=2, roof='#a8543a'); K.tree(c, 640, 806, 1.2); K.tree(c, 1640, 806, 1.3)
    c.r(700, 660, 1580, 806, '#c9a877'); [c.r(x, 540, x + 56, 806, '#a8543a') for x in (900, 1320)]; c.r(880, 500, 1396, 560, '#7a3a2a'); [c.l([(x, 580), (x, 806)], '#3a4250', 7) for x in range(970, 1320, 36)]
    c.r(80, 380, 520, 420, '#3f7fb8'); [c.r(x, 420, x + 18, 806, '#5a6272') for x in (110, 470)]; c.r(150, 690, 450, 716, '#a9713e'); K.ground(c, 804, 'road')
newbg('collegegate', collegegate, outdoor=True, tex='brush')
