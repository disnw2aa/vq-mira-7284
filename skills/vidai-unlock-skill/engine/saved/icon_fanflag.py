# icon | fanflag | a fan's plain yellow flag with a white star, no party
import math
def fanflag(d):
    d.r(50, 14, 68, 292, '#8a5a30'); d.p([(68, 24), (140, 40), (200, 22), (274, 40), (274, 168), (200, 150), (140, 170), (68, 152)], '#f7b92e')
    d.p([(172 + (44 if k % 2 == 0 else 18) * math.sin(k * math.pi / 5), 98 - (44 if k % 2 == 0 else 18) * math.cos(k * math.pi / 5)) for k in range(10)], '#ffffff')
newicon('fanflag', fanflag)
