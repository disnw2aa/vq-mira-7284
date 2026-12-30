# icon | evm | voting machine with blank rows and blue buttons, no party symbols
def evm(d):
    d.r(40, 14, 260, 288, '#e8ecf0'); d.r(40, 14, 260, 48, '#8a94a0'); [(d.r(58, y, 190, y + 34, '#ffffff'), d.e(224, y + 17, 15, 13, '#3f7fd0')) for y in (62, 106, 150, 194, 238)]; d.e(80, 31, 8, 8, '#d63a4a')
newicon('evm', evm)
