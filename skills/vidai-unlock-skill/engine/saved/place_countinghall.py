# place | countinghall | vote counting hall
def countinghall(c):
    K.wall(c, 'blue', '#b9cfe6'); K.window(c, 110, 170, 220, 220, bars=True); K.window(c, 1590, 170, 220, 220, bars=True); K.board(c, 960, 210, 620, 100, 'ஓட்டு எண்ணிக்கை', px=62); K.ground(c, 804, 'tile'); [(K.table(c, x, 830, 380, 130), c.r(x + 60, 620, x + 180, 702, '#e9eef2'), c.r(x + 210, 634, x + 320, 702, '#3f7fd0')) for x in (90, 560, 1030, 1480)]
newbg('countinghall', countinghall, tex='grain')
