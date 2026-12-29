# icon | videocall | phone with a video call: four small faces
def videocall(d):
    d.r(60, 8, 240, 292, '#23262e')
    for i, (x, y, b) in enumerate([(74, 34, '#f7c948'), (154, 34, '#7cc4ea'), (74, 146, '#f08aa8'), (154, 146, '#8fd08a')]):
        d.r(x, y, x + 72, y + 104, b); d.p([(x + 12, y + 103), (x + 22, y + 74), (x + 50, y + 74), (x + 60, y + 103)], '#fff7e0'); d.e(x + 36, y + 50, 20, 22, '#a4683e')
    d.e(150, 270, 12, 12, '#d63a4a')
newicon('videocall', videocall)
