# place | rentstreet | street with a house for rent
def rentstreet(c):
    K.sky(c, 'morning', (300, 170)); K.tree(c, 130, 806, 1.1); K.building(c, 260, 806, 380, 360, '#e6d2f0', floors=2); K.shop(c, 700, sign='பால்', awn='#3f7fd0'); K.building(c, 1090, 806, 380, 420, '#d2eccd', 'வாடகைக்கு', floors=2); K.tree(c, 1590, 806, 1.2); K.lamp(c, 1760); K.ground(c, 804, 'road')
newbg('rentstreet', rentstreet, outdoor=True, tex='halftone')
