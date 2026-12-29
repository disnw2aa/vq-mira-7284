# place | emptystreet | lockdown: empty street, all shops shut
INK = '#2a1a16'
def emptystreet(c):
    K.sky(c, 'cloudy')
    for k in range(5):
        x = 20 + k * 384; f = ('#d8c8a8', '#c8b4a4', '#c0c8b4', '#d0bcc0', '#c4c4cc')[k]; c.r(x, 330 - 40 * (k % 2), x + 360, 806, f); c.r(x + 20, 370, x + 340, 440, ('#8a5a6a', '#5a7a8a')[k % 2]); c.r(x + 30, 480, x + 330, 806, '#9aa4ae'); [c.l([(x + 34, 510 + 32 * j), (x + 326, 510 + 32 * j)], '#717b86', 4) for j in range(9)]; c.e(x + 180, 775, 12, 12, '#f7c948', INK, 3)
    K.lamp(c, 392); K.lamp(c, 1545); K.ground(c, 804, 'road')
newbg('emptystreet', emptystreet, outdoor=True, tex='canvas')
