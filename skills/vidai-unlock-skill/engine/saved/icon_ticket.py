# icon | ticket | a cinema ticket
def ticket(d):
    d.r(14, 84, 286, 216, '#f7c948'); d.r(34, 102, 206, 198, '#fff1c8'); [d.r(222, y, 230, y + 14, '#8a5a30') for y in (96, 122, 148, 174)]
    d.p([(104, 122), (104, 178), (152, 150)], '#d63a4a'); [d.e(x, 150, 16, 16, '#8a5a30') for x in (14, 286)]
newicon('ticket', ticket)
