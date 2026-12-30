# icon | bluebus | quiet blue and cream bus
def bluebus(d):
    d.r(14, 74, 286, 222, '#f3e6c4'); d.r(14, 160, 286, 194, '#3f7fd0'); [d.r(x, 92, x + 40, 146, '#bfe3f4') for x in (30, 80, 130, 180)]; d.r(234, 92, 278, 150, '#bfe3f4'); d.r(14, 212, 286, 226, '#3a4250'); [(d.e(x, 230, 27, 27, '#23262e'), d.e(x, 230, 11, 11, '#c8ccd0')) for x in (76, 226)]
newicon('bluebus', bluebus)
