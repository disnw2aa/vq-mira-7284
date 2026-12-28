# place | smalltown | Virudhachalam: small Tamil town street with a temple tower
import random
INK = '#2a1a16'
def smalltown(c):
    K.sky(c, 'morning', (980, 180))
    for j in range(6): w = 260 - j * 38; c.r(1560 - w / 2, 806 - 84 * (j + 1), 1560 + w / 2, 806 - 84 * j, ('#e9c98a', '#c8743a', '#4f9a8f', '#d9a72e', '#b0547a', '#e9c98a')[j], INK, 5)
    K.shop(c, 60, 806, 330, 'டீ கடை'); K.building(c, 430, 806, 330, 330, '#f3d9b8', floors=2); K.building(c, 1020, 806, 320, 300, '#cfe3d2', floors=2); K.tree(c, 890); K.lamp(c, 1390); K.ground(c, 804, 'road')
newbg('smalltown', smalltown, outdoor=True, tex='canvas')
