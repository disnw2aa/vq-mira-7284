# icon | coin | gold rupee coins
def coin(d):
    for x, y in ((110, 200), (190, 190), (150, 120)):
        d.e(x, y, 78, 78, '#f7c948'); d.e(x, y, 58, 58, '#ffe08a')
        [d.l(q, '#8a5a10', 9) for q in ([(x - 24, y - 30), (x + 26, y - 30)], [(x - 24, y - 12), (x + 26, y - 12)], [(x - 4, y - 30), (x + 8, y - 12), (x - 12, y + 6), (x + 18, y + 36)])]
newicon('coin', coin)
