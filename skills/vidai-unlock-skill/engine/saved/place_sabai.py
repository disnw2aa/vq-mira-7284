# place | sabai | Tamil Nadu Assembly hall inside: Speaker's high chair, green seats, wooden desks with mics
INK = '#2a1a16'
def sabai(c):
    K.fill(c, '#f6e3bd', '#e4c48c')
    c.r(0, 0, 1920, 70, '#a8683a', INK, 5); [c.r(x, 70, x + 46, 560, '#fbf1da', INK, 4) for x in range(40, 1920, 264)]
    [c.r(x, 54, x + 78, 92, '#e0bd80', INK, 4) for x in range(24, 1920, 264)]
    [(c.r(x, 130, x + 150, 330, '#bfe0ee', INK, 4, 60), c.l([(x + 75, 130), (x + 75, 330)], INK, 3)) for x in (110, 374, 1430, 1694)]
    c.r(640, 120, 1280, 640, '#8a4f2a', INK, 6, 14); c.p([(620, 130), (960, 20), (1300, 130)], '#a8683a', INK, 6); c.r(690, 170, 1230, 640, '#2f6b4a', INK, 5); [c.l([(x, 176), (x, 636)], '#24553a', 6) for x in range(740, 1230, 54)]
    c.r(880, 300, 1040, 560, '#8a4f2a', INK, 6, 30); c.r(900, 325, 1020, 540, '#3f9a66', INK, 4, 22); c.e(960, 296, 26, 26, '#f7c948', INK, 4)
    c.r(760, 520, 1160, 660, '#a8683a', INK, 6, 8); c.r(790, 548, 1130, 636, '#8a4f2a', INK, 4)
    c.r(0, 640, 1920, 1080, '#3f8a5c', None); c.p([(800, 640), (1120, 640), (1420, 1080), (500, 1080)], '#4fa06d', None)
    for j, y in enumerate((660, 750)):
        for x in range(0, 9):
            a = 20 + x * 92 - j * 40
            if a < 690 - j * 90:
                for b in (a, 1920 - a - 80): c.r(b, y - 34, b + 70, y + 20, '#2f7a50', INK, 4, 10)
        for a, b in ((-10, 700 - j * 80), (1220 + j * 80, 1930)):
            c.r(a, y + 4, b, y + 62, '#b9743e', INK, 5, 4); c.r(a, y - 6, b, y + 12, '#cf8a50', INK, 4, 4)
            for m in range(int(a) + 90, int(b) - 30, 190): c.l([(m, y - 4), (m + 14, y - 40)], INK, 6); c.e(m + 16, y - 46, 9, 11, '#26262e', None)
newbg('sabai', sabai, outdoor=False, tex='grain')
