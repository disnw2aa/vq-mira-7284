# place | poesgarden | leafy Chennai street with two big houses side by side
INK = '#2a1a16'
def poesgarden(c):
    K.sky(c, 'day', (960, 150)); K.building(c, 160, 806, 640, 400, '#f3e3bd', floors=3, roof='#4f8f6a'); K.building(c, 1120, 806, 640, 400, '#e6d3e6', floors=3, roof='#b0583a')
    c.r(60, 690, 860, 806, '#d9c7a0'); c.r(1060, 690, 1860, 806, '#cfc0d8'); [c.r(x, 660, x + 34, 806, '#a98a5a') for x in (60, 440, 826, 1060, 1440, 1826)]
    K.tree(c, 960, 806, 1.5); K.tree(c, 60, 806, 1.1); K.tree(c, 1870, 806, 1.1); K.ground(c, 804, 'road')
newbg('poesgarden', poesgarden, outdoor=True, tex='brush')
