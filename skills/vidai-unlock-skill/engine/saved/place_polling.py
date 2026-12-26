# place | polling | school polling booth
def polling(c):
    K.sky(c, 'morning', (1700, 140)); K.building(c, 240, 806, 1440, 460, '#f6e6c0', 'அரசு பள்ளி', floors=2); K.tree(c, 110, 806, 1.2); K.tree(c, 1810, 806, 1.2); K.ground(c, 804, 'mud')
newbg('polling', polling, outdoor=True, tex='canvas')
