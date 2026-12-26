# place | oldchennai | old Chennai street
def oldchennai(c):
    K.sky(c, 'evening', (420, 200)); K.building(c, 60, 806, 460, 380, '#e8d6b0', floors=2); K.tower(c, 700, 806, 430, '#7a6a5a'); [c.r(900 + k * 300, 440, 1130 + k * 300, 806, f) or c.p([(890 + k * 300, 440), (1015 + k * 300, 350), (1140 + k * 300, 440)], '#a8503a') for k, f in enumerate(('#f3d9b8', '#e0c0a0', '#f0e0c4'))]; [K.window(c, 970 + k * 300, 520, 90, 110) for k in range(3)]; K.lamp(c, 820); K.ground(c, 804, 'road')
newbg('oldchennai', oldchennai, outdoor=True, tex='brush')
