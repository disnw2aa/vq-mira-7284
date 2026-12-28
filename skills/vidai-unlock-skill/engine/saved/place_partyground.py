# place | partyground | big party ground outside Madurai with a sea of people and a temple tower
import random
INK = '#2a1a16'
def partyground(c):
    K.sky(c, 'day', (1500, 170)); K.hills(c, 560, '#a9cfa2', 1)
    for j in range(5):
        w = 180 - j * 32; c.r(320 - w / 2, 560 - 62 * (j + 1), 320 + w / 2, 560 - 62 * j, ('#e0873a', '#3f7fd0', '#d63a4a', '#4f9a5f', '#f7c948')[j], INK, 4)
    r = random.Random(7)
    for j in range(7):
        y = 590 + j * 34; [c.e(x + r.randrange(-8, 8), y, 15 + j * 1.6, 17 + j * 1.6, r.choice(('#3a2a22', '#5a3a28', '#2a2020', '#7a4c30')), None) for x in range(10 + 14 * (j % 2), 1920, 40 - 0 * j)]
        [c.r(x - 13, y + 14, x + 13, y + 36, r.choice(('#f3ead2', '#e0563f', '#f7c948', '#6fb5e0', '#ffffff', '#4f9a5f')), None, rad=6) for x in range(10 + 14 * (j % 2), 1920, 40)]
    K.ground(c, 822, 'mud')
newbg('partyground', partyground, outdoor=True, tex='canvas')
