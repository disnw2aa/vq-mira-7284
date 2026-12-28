# icon | bluevan | old blue campaign van with a loudspeaker
def bluevan(d):
    d.p([(20, 210), (20, 110), (250, 110), (282, 160), (282, 210)], '#2f6fc0'); d.r(36, 124, 96, 162, '#cfe9f6'); d.r(108, 124, 168, 162, '#cfe9f6'); d.p([(182, 124), (240, 124), (262, 162), (182, 162)], '#cfe9f6')
    d.p([(110, 92), (170, 62), (170, 108)], '#f7c948'); d.r(96, 82, 114, 104, '#8a94a0'); [d.e(x, 212, 28, 28, '#23262e') for x in (80, 222)]; [d.e(x, 212, 12, 12, '#c8ccd0') for x in (80, 222)]
newicon('bluevan', bluevan)
