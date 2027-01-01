# icon | umbrella | big black umbrella with a hook handle
import math
def umbrella(d):
    d.l([(150, 60), (150, 250)], '#5a3a24', 10) if hasattr(d, 'l') else d.r(145, 60, 155, 250, '#5a3a24')
    pts = [(20 + 260 * k / 24, 150 - 110 * math.sin(math.pi * k / 24)) for k in range(25)] + [(280 - 43.3 * (k + .5), 150 - (16 if k % 1 == 0 else 0)) if 0 else (280 - 43.3 * k, 150) for k in range(7)]
    d.p(pts, '#2b3a67')
    d.p([(150, 40), (107, 150), (193, 150)], '#3f559a')
    d.p([(150, 250), (160, 268), (180, 268), (188, 250), (180, 250), (174, 258), (164, 258), (158, 246)], '#5a3a24')
newicon('umbrella', umbrella)
