# person | kamalface | Kamal Haasan cartoon with his own face: swept-back hair with a silver streak, big curled moustache, navy blazer
def _kface(p, L, mouth, blink, face):
    y0 = -L['leg'] - L['tor']; h = L['head']; hy = y0 - 76 * h; X = lambda x: x * h; Y = lambda y: hy + y * h; P = lambda q: [(X(a), Y(b)) for a, b in q]
    sk = L['skin']; sh = VP.mul(sk, .84); ln = VP.mul(sk, .55); K = '#2a2a30'; G = '#8d8f98'; W = '#d9dbe0'; INK = VP.INK
    p.poly([(-17, y0 + 12), (-17, y0 - 22), (17, y0 - 22), (17, y0 + 12), (0, y0 + 20)], sk, INK, 4); p.over(lambda l: l.poly([(-17, y0 - 24), (17, y0 - 24), (16, y0 - 4), (-16, y0 - 6)], (60, 20, 20, 70), None))
    # hair behind: wide, combed back, grey at the sides
    p.poly(P([(-62, 14), (-71, -14), (-69, -50), (-48, -84), (-10, -99), (30, -97), (60, -76), (72, -44), (70, -10), (62, 14), (50, -20), (0, -50), (-50, -20)]), K)
    for s in (-1, 1): p.el(X(s * 63), Y(8), X(9), X(15), sk, INK, 4); p.line(P([(s * 64, 2), (s * 66, 9), (s * 62, 15)]), ln, 2.2)
    # face: broad forehead, full cheeks, soft strong chin
    p.poly(P([(-58, -24), (-52, -56), (-26, -70), (4, -73), (32, -68), (54, -52), (59, -22), (59, 12), (54, 40), (38, 64), (18, 76), (0, 78), (-18, 76), (-38, 64), (-54, 40), (-59, 12)]), sk)
    p.over(lambda l: [l.poly(P([(40, -50), (59, -22), (59, 14), (54, 42), (36, 66), (16, 77), (34, 50), (44, 20), (46, -14)]), (90, 40, 20, 46), None), l.el(X(-36), Y(28), X(15), X(10), (240, 110, 90, 50), None), l.el(X(36), Y(28), X(13), X(9), (240, 110, 90, 40), None)])
    # side hair in grey, top swept back with the silver streak
    for s in (-1, 1): p.poly(P([(s * 61, 10), (s * 68, -16), (s * 66, -46), (s * 54, -56), (s * 52, -34), (s * 56, -14)]), G, INK, 3.2); [p.line(P([(s * (66 - 3 * j), -42 + 7 * j), (s * (64 - 2.4 * j), -24 + 8 * j), (s * (62 - .6 * j), -4 + 3 * j)]), W if j % 2 else K, 1.9) for j in range(3)]
    p.poly(P([(-58, -40), (-66, -62), (-44, -90), (-8, -103), (32, -100), (62, -76), (64, -40), (54, -50), (36, -58), (10, -57), (-8, -62), (-32, -53), (-50, -42)]), K)
    p.poly(P([(3, -60), (7, -82), (20, -99), (31, -98), (22, -82), (13, -60)]), W, None)
    for a, b, c in [((-38, -58), (-38, -78), (-18, -95)), ((-22, -62), (-18, -82), (0, -98)), ((20, -60), (30, -80), (40, -94)), ((30, -60), (42, -76), (48, -88))]: p.line(P([a, b, c]), '#9a9ca6', 1.7)
    for a, b, c in [((-46, -56), (-46, -76), (-26, -92)), ((-30, -64), (-28, -82), (-8, -97)), ((-16, -70), (-10, -86), (8, -99)), ((36, -69), (44, -82), (38, -95)), ((48, -62), (57, -72), (54, -84))]: p.line(P([a, b, c]), '#6e707a', 2.6)
    p.line(P([(8, -62), (13, -82), (25, -97)]), '#a4a7b0', 2)
    # forehead lines
    p.line(P([(-22, -40), (0, -42.5), (22, -40)]), sh, 2.2)
    # brows
    d = {'sad': (-5, 4), 'worried': (-6, 4), 'crying': (-6, 4), 'angry': (6, -3), 'shocked': (-6, -7), 'happy': (-3, -3)}.get(face, (0, 0))
    for s in (-1, 1): p.poly(P([(s * 9, -23 + d[0]), (s * 24, -27 + d[1]), (s * 41, -26 + d[1]), (s * 51, -14 + d[1]), (s * 40, -19 + d[1]), (s * 24, -19.5 + d[1]), (s * 10, -15 + d[0])]), '#33333a', INK, 1.6)
    # eyes: deep, a little sleepy, heavy lids
    for s in (-1, 1):
        cx = s * 27
        if blink: p.line(P([(cx - 14, 1), (cx, 5), (cx + 14, 1)]), INK, 4)
        else:
            o = 2.5 if face == 'shocked' else 0
            p.poly(P([(cx - 15, 2), (cx - 7, -6 - o), (cx + 5, -7 - o), (cx + 15, 1), (cx + 7, 8), (cx - 6, 8)]), '#fffaf2', INK, 2.2); p.el(X(cx), Y(.5), X(7.2), X(7.6), '#3a2015', None); p.el(X(cx), Y(.5), X(3.6), X(4), '#120a08', None); p.el(X(cx - 2.4), Y(-2.4), X(2.3), X(2.5), '#ffffff', None)
            p.line(P([(cx - 16, 2), (cx - 7, -6.4 - o), (cx + 5, -7.2 - o), (cx + 16, 1.4)]), INK, 4.2)
        p.line(P([(cx - 13, -9), (cx, -13), (cx + 13, -9)]), ln, 2); p.line(P([(cx - 11, 14), (cx, 17), (cx + 11, 14)]), sh, 2.6)
        p.line(P([(s * 47, 6), (s * 53, 4)]), sh, 2); p.line(P([(s * 47, 10), (s * 53, 12)]), sh, 2)
    # nose: strong, round tip
    p.line(P([(-6, -6), (-8, 10), (-12, 19), (-8, 24), (0, 26), (8, 24), (12, 19), (9, 14)]), ln, 3); p.over(lambda l: l.poly(P([(2, -8), (8, 14), (11, 21), (2, 25)]), (90, 40, 20, 40), None))
    # cheek folds
    for s in (-1, 1): p.line(P([(s * 15, 22), (s * 30, 32), (s * 37, 46)]), sh, 2.8)
    # mouth under the moustache
    my = Y(50)
    if mouth or face in ('happy', 'shocked'): VP.teeth_mouth(p, my - 1, X, .55 + .2 * min(mouth, 2), INK)
    elif face in ('sad', 'worried', 'crying', 'angry'): p.line([(X(-13), my + 6), (0, my + 2), (X(13), my + 6)], '#7a3328', 4)
    else: p.line([(X(-14), my + 1), (0, my + 5), (X(14), my + 1)], '#7a3328', 4)
    p.line(P([(-8, 64), (0, 66), (8, 64)]), sh, 2.6)
    # the big curled moustache
    for s in (-1, 1):
        p.poly(P([(0, 30), (s * 12, 28), (s * 27, 35), (s * 40, 39), (s * 50, 32), (s * 51, 22), (s * 57, 28), (s * 54, 41), (s * 42, 50), (s * 26, 49), (s * 12, 43), (0, 41)]), '#3a3b42', INK, 2.6)
        for j in range(4): p.line(P([(s * (4 + 7 * j), 32 + 1.6 * j), (s * (14 + 7 * j), 37 + 2 * j), (s * (25 + 6.6 * j), 43 - .5 * j)]), '#a9abb4' if j % 2 else '#74767f', 1.8)
    if L.get('bindi'): p.el(0, Y(-23), 4, 4, '#c8202f', None)
man('kamalface', skin='#dda377', style='none', hair='#2a2a30', dress='blazer', c1='#25305c', c2='#1f2848', c3='#f7f7f7', sleeve='long', sc='#25305c', w=1.06, head=1.1, headfn=_kface)
