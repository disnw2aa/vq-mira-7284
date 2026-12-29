# icon | letter | folded letter with lines (no readable words)
def letter(d):
    d.r(50, 20, 250, 284, '#fff8e4'); d.p([(200, 20), (250, 70), (200, 70)], '#e2d3a6'); [d.r(76, y, w, y + 9, '#8a94a0') for y, w in ((66, 170), (96, 224), (122, 212), (148, 226), (174, 206), (200, 222), (226, 150))]
newicon('letter', letter)
