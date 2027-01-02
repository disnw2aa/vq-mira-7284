# symbol | mnm | MNM election symbol battery torch (named in the script), own simple drawing; flag = white cloth with a plain ring and star, the party emblem itself is left out
def mnmtorch(p):
    p.poly([(28, 84), (104, 84), (104, 116), (28, 116)], '#d23a3a'); [p.line([(x, 86), (x, 114)], '#8e1f26', 4) for x in (42, 54, 66)]; p.poly([(104, 84), (138, 64), (138, 136), (104, 116)], '#c9d0d8'); p.poly([(138, 62), (150, 62), (150, 138), (138, 138)], '#ffe27a')
    for a, b in (((158, 76), (178, 62)), ((160, 100), (184, 100)), ((158, 124), (178, 138))): p.line([a, b], '#f0a520', 7)
newsym('MNM', mnmtorch, '2027-01-02')
def mnmflag(d):
    d.r(0, 0, 600, 400, '#fbfaf4')
    for i in range(6):
        for j in range(12): a = math.radians(i * 60 + 5 + j * 4.5); d.e(300 + 118 * math.cos(a), 200 + 118 * math.sin(a), 17, '#d8232f' if i % 2 else '#1c1c22')
    d.star(300, 200, 62, '#1c1c22')
newflag('MNM', None, fn=mnmflag)
