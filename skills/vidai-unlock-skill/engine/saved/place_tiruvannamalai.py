# place | tiruvannamalai | Tiruvannamalai: big hill with a lamp on top and temple towers
INK = '#2a1a16'
def tiruvannamalai(c):
    K.sky(c, 'day', (300, 160)); c.p([(520, 802), (760, 430), (930, 260), (1040, 190), (1180, 280), (1400, 470), (1720, 802)], '#7f9a62', INK, 5); c.p([(1040, 190), (1180, 280), (1400, 470), (1720, 802), (1120, 802)], '#6b8752', None)
    c.glow(1040, 176, 90, (255, 210, 110, 190)); c.p([(1024, 192), (1040, 146), (1056, 192)], '#ff9a2e')
    for cx, n in ((300, 7), (1640, 5), (620, 4)):
        for j in range(n):
            w = 210 - j * 24; y = 800 - 56 * j; c.r(cx - w / 2, y - 56, cx + w / 2, y, ('#f0e2c0', '#e2cd9c')[j % 2], INK, 4); [c.r(cx - w / 2 + 14 + k * 36, y - 42, cx - w / 2 + 32 + k * 36, y - 14, '#a8743e', INK, 2) for k in range(int((w - 20) // 36))]
        c.r(cx - 30, 800 - 56 * n - 16, cx + 30, 800 - 56 * n, '#e0a33a', INK, 4)
    K.ground(c, 800, 'mud')
newbg('tiruvannamalai', tiruvannamalai, outdoor=True, tex='canvas')
