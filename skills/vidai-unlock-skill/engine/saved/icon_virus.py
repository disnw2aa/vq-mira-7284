# icon | virus | cartoon virus
import math
def virus(d):
    for k in range(10):
        a = math.radians(k * 36); x, y = 150 + 118 * math.cos(a), 150 + 118 * math.sin(a); b = math.radians(k * 36 + 90); u, v = 8 * math.cos(b), 8 * math.sin(b)
        d.p([(150 + u, 150 + v), (x + u, y + v), (x - u, y - v), (150 - u, 150 - v)], '#4f8a4a'); d.e(x, y, 19, 19, '#d6504a')
    d.e(150, 150, 84, 84, '#79b65a'); [d.e(x, y, r, r, '#5a963f') for x, y, r in ((120, 126, 17), (178, 140, 14), (144, 184, 20))]
newicon('virus', virus)
