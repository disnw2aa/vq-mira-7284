# place | pressmeet | outdoor press meet: trees, a table with many mics, cameras
INK = '#2a1a16'
def pressmeet(c):
    K.sky(c, 'day'); K.building(c, 1180, 806, 600, 360, '#e0d2ba', floors=2, roof='#7a8aa0'); [K.tree(c, x, 806, s) for x, s in ((120, 1.3), (560, 1.0), (980, 1.3), (1830, 1.2))]; K.ground(c, 800, 'grass')
    for x in (90, 1840):
        c.l([(x, 640), (x - 60, 880)], INK, 10); c.l([(x, 640), (x + 60, 880)], INK, 10); c.r(x - 70, 560, x + 60, 650, '#3a4250'); c.e(x - 40, 575, 9, 9, '#d63a4a', INK, 3)
newbg('pressmeet', pressmeet, outdoor=True, tex='canvas')
