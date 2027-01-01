# place | podhukuzhu | party general council hall: wide stage, long table, chairs, flowers
INK = '#2a1a16'
def podhukuzhu(c):
    K.wall(c, 'yellow'); c.r(0, 0, 1920, 60, '#b04a3a', INK, 5); [c.p([(x, 60), (x + 160, 60), (x + 80, 120)], ('#f7c948', '#ffffff', '#e0604a')[(x // 160) % 3], INK, 4) for x in range(0, 1920, 160)]
    c.r(300, 170, 1620, 560, '#fff7e0', INK, 7, 10); c.r(322, 192, 1598, 538, '#ffe9b4', INK, 3)
    c.r(160, 660, 1760, 820, '#a9613a', INK, 6); [c.r(x, 560, x + 90, 660, '#7f2230', INK, 4, 16) for x in range(390, 1500, 150)]; c.r(340, 622, 1580, 700, '#ffffff', INK, 5, 6); [c.e(x, 622, 24, 18, q, INK, 3) for x, q in ((430, '#e0604a'), (700, '#f7c948'), (960, '#e0604a'), (1220, '#f7c948'), (1480, '#e0604a'))]
    K.ground(c, 818, 'carpet')
newbg('podhukuzhu', podhukuzhu, outdoor=False, tex='canvas')
