# person | mgr | cartoon MGR: white fur cap, dark glasses, white shirt and veshti
INK = '#2a1a16'
def _mgr(p, L, hs):
    y = -L['leg'] - L['tor'] - 74
    p.poly([(-62, y - 26), (-58, y - 74), (0, y - 90), (58, y - 74), (62, y - 26), (0, y - 40)], '#f6f2e8'); p.line([(-60, y - 34), (0, y - 48), (60, y - 34)], '#cfc8b8', 6)
    [p.el(s * 26, y + 5, 21, 17, '#1c1a22', INK, 4) for s in (-1, 1)]; p.line([(-7, y + 2), (0, y - 1), (7, y + 2)], '#1c1a22', 5)
man('mgr', skin='#dca67c', style='short', dress='veshti', c1='#fbfaf4', c2='#fbf8ee', c3='#d9a72e', w=1.05, shawl='#f3ead2', extra=_mgr)
