# place | rameswaram | Rameswaram: temple tower beside the sea
INK = '#2a1a16'
def rameswaram(c):
    K.sky(c, 'day', (1560, 170)); K.sea(c, 560, 830); K.boat(c, 1250, 640) if hasattr(K, 'boat') else None
    for j in range(8):
        w = 330 - j * 34; y = 770 - 74 * j; c.r(520 - w / 2, y - 74, 520 + w / 2, y, ('#efd9a8', '#e6c98c')[j % 2], INK, 4); [c.r(520 - w / 2 + 18 + k * 44, y - 56, 520 - w / 2 + 40 + k * 44, y - 18, '#b5763a', INK, 2) for k in range(int((w - 30) // 44))]
    c.p([(480, 178), (520, 130), (560, 178)], '#e0a33a'); K.ground(c, 800, 'sand' )
newbg('rameswaram', rameswaram, outdoor=True, tex='canvas')
