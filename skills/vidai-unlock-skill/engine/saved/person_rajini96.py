# person | rajini96 | cartoon Rajinikanth in the 1990s: thick black hair swept to the side, black moustache, cream shirt
def _rj(p, L, hs):
    y = -L['leg'] - L['tor'] - 74
    p.poly([(-66, y - 14), (-80, y - 44), (-66, y - 82), (-30, y - 100), (22, y - 104), (64, y - 84), (82, y - 44), (68, y - 10), (62, y - 34), (40, y - 34), (22, y - 58), (-6, y - 36), (-34, y - 24), (-58, y - 34)], '#1a1210')
    p.line([(-40, y - 62), (0, y - 84), (44, y - 76)], '#4a3a34', 5); p.line([(-10, y - 48), (20, y - 72), (58, y - 60)], '#4a3a34', 4)
man('rajini96', skin='#a9704a', style='short', hair='#1a1210', dress='shirt', c1='#f1e6c8', c2='#3a3a44', c3='#ffffff', stache=1, w=.95, watch=1, extra=_rj)
