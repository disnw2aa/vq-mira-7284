# place | kolathur | Chennai shop street
def kolathur(c):
    K.sky(c, 'day', (1650, 150)); K.building(c, 40, 806, 330, 470, '#f0c8b4'); K.shop(c, 400, sign='டீ கடை', awn='#3f8f8a'); K.building(c, 780, 806, 360, 400, '#cfe0f0'); K.shop(c, 1170, sign='கடை', awn='#e0701f'); K.building(c, 1545, 806, 340, 500, '#f6e3a8'); K.ground(c, 804, 'road'); K.auto(c, 1420, 850, .9)
newbg('kolathur', kolathur, outdoor=True, tex='canvas')
