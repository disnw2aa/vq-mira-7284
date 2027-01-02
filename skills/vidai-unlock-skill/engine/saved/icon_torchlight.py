# icon | torchlight | red battery torch with light
def torchlight(d):
    d.p([(250, 70), (290, 20), (290, 280), (250, 230)], '#ffe89a'); d.r(20, 116, 170, 184, '#d23a3a'); [d.r(x, 116, x + 10, 184, '#8e1f26') for x in (44, 68, 92)]; d.p([(170, 116), (226, 84), (226, 216), (170, 184)], '#c9d0d8'); d.r(226, 78, 250, 222, '#fff3c4')
newicon('torchlight', torchlight)
