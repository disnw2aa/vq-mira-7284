# place | marriagehall | Tamil marriage hall stage with garlands, mic and rows of people
INK = '#2a1a16'
def marriagehall(c):
    K.wall(c, 'yellow', '#c98a4c'); c.r(300, 150, 1620, 660, '#8f2836'); [c.p([(300 + k * 110, 150), (410 + k * 110, 150), (355 + k * 110, 240)], '#f7c948' if k % 2 else '#fff1c8') for k in range(12)]
    [c.r(x, 120, x + 70, 806, '#d9a24a') for x in (230, 1620)]; [[c.e(x + 35, 170 + 52 * j, 20, 18, '#f08a2e' if j % 2 else '#f7c948', INK, 3) for j in range(10)] for x in (230, 1620)]
    [c.e(330 + 57 * k, 130 + 26 * abs(((k % 6) - 3)) , 17, 15, '#f08a2e' if k % 2 else '#fff1c8', INK, 3) for k in range(23)]
    c.r(260, 650, 1660, 720, '#a9713e'); K.ground(c, 716, 'carpet'); [K.heads(c, y) for y in ()]
newbg('marriagehall', marriagehall, tex='grain')
