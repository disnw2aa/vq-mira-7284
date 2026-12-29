# person | rajini20 | cartoon Rajinikanth 2017-2026: thinning brown-grey side hair, white beard, glasses, white kurta
def _r2(p, L, hs):
    y = -L['leg'] - L['tor'] - 74
    [p.poly([(s * 46, y - 50), (s * 62, y - 54), (s * 74, y - 36), (s * 77, y - 12), (s * 70, y + 10), (s * 62, y - 4), (s * 57, y - 26)], '#8a7d76') for s in (-1, 1)]
    [p.line([(s * 57, y - 44), (s * 68, y - 26), (s * 69, y - 4)], '#c4bab4', 4) for s in (-1, 1)]
man('rajini20', skin='#a9704a', style='bald', hair='#8a7d76', dress='kurta', c1='#fbfaf4', c2='#fbf8ee', c3='#e6dfca', beard='#ececf0', stache='#ececf0', glasses='#2a2a30', w=.96, extra=_r2)
