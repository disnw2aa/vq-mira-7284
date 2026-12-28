# person | karunanidhi | cartoon Karunanidhi: dark glasses, yellow shawl, white shirt and veshti
INK = '#2a1a16'
def _mk(p, L, hs):
    y = -L['leg'] - L['tor'] - 74
    [p.el(s * 26, y + 5, 22, 18, '#23202a', INK, 4) for s in (-1, 1)]; p.line([(-7, y + 2), (0, y - 1), (7, y + 2)], '#23202a', 5)
man('karunanidhi', skin='#b87c52', hair='#8a8a92', style='bald', dress='veshti', c1='#fbfaf4', c2='#fbf8ee', c3='#d9a72e', shawl='#f7c948', w=1.05, old=1, extra=_mk)
