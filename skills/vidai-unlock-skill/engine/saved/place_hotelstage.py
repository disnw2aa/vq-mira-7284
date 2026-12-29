# place | hotelstage | hotel hall with a podium and TV cameras (press meet)
INK = '#2a1a16'
def hotelstage(c):
    K.wall(c, 'dark'); [c.p([(x, 0), (x + 150, 0), (x + 120, 806), (x + 30, 806)], '#4a3a6a' if k % 2 else '#3e3160', None) for k, x in enumerate(range(-20, 1920, 150))]
    c.glow(960, 260, 360, (255, 230, 170, 90)); c.r(0, 0, 1920, 60, '#c9902a'); [c.e(200 + 380 * k, 90, 46, 20, '#fff1c8') for k in range(5)]
    K.ground(c, 780, 'carpet')
    for x in (90, 1830):
        c.l([(x, 640), (x - 60, 880)], INK, 10); c.l([(x, 640), (x + 60, 880)], INK, 10); c.r(x - 70, 560, x + 60, 650, '#3a4250'); s = 1 if x < 900 else -1; c.r(x + s * 60 - 25, 580, x + s * 60 + 25, 630, '#23262e'); c.e(x - 40, 575, 9, 9, '#d63a4a', INK, 3)
newbg('hotelstage', hotelstage, tex='grain')
