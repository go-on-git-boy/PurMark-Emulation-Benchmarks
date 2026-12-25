# game.py : the benchmark game for computers with rare processors. It is written in the small part of Python that tiny.py understands:
# every name is one byte, tables are lists, and the words clear, show, check, hfill, dot, sprite, mark, pace, rate belong to each computer.
# So the same file runs on a PC and gives the check number that the computer has to show.
NAMES="FLIGHTRACE  CROWD BATTLE"
FONT="0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ.-:"
G={'0':"75557",'1':"26227",'2':"71747",'3':"71717",'4':"55711",'5':"74717",'6':"74757",'7':"71122",'8':"75757",'9':"75717",
'A':"25755",'B':"65656",'C':"34443",'D':"65556",'E':"74647",'F':"74644",'G':"34553",'H':"55755",'I':"72227",'J':"11152",'K':"55655",'L':"44447",'M':"57755",'N':"65555",'O':"25552",'P':"65644",'Q':"25573",'R':"65655",'S':"34216",'T':"72222",'U':"55557",'V':"55552",'W':"55775",'X':"55255",'Y':"55222",'Z':"71247",'.':"00002",'-':"00700",':':"02020"}
def S(t): return [0 if c==" " else FONT.index(c)+1 for c in t]
def B(*r): return [int(x.replace(".","0").replace("#","1"),2) for x in r]
T=dict(
 GLYPH=[0]*5+[int(c)<<1 for k in FONT for c in G[k]],
 NAME=S(NAMES),
 T1=[], T2=S("FOUR SCENES 42 S"), T3=S("PLAYS BY ITSELF "), T4=S("VERSION 1       "), T5=S("OK "), T6=S("BAD"),
 STX=[3,14,22,31,40,47,55,60], STY=[7,10,6,9,7,11,6,9],
 LINE=[121,123,126,128,130,133,135], BANK=[0,0,1,1,1,0,0,255,255,255,0,0,1,0,255,0],
 DEEP=[16,16,16,17,17,17,18,18,19,20,21,22,24,26,28,31],
 BEND=[0,0,0,1,1,1,1,0,0,0,0,255,255,255,255,0],
 FX=[2,9,17,25,34,41,50,58,5,29,45,61], FY=[21,20,22,21,20,22,21,20,8,9,8,10], FV=[1,255,1,1,255,1,255,255,1,255,1,1],
 WALL=[3,3,4,4,5,5,6,6,7,8,9,10,10,10,10,9,8,7,6,6,5,5,4,4,4,4,5,5,4,4,3,3], WCOL=[0]*0,
 SPR=B("..####..",".######.","########","#.####.#", "...##...","..####..",".######.","########",        # 0 hill, 4 hill
  "...##...","...##...",".######.","#.####.#","..####..","..#..#..",".#....#.",                         # 8 figure
  "...##...","...##...",".######.",".#.##.#.","..####..","...##...","...##...",                         # 15 figure, other step
  "..######",".#....#.","########","#.####.#","#.######","##......","##......",                         # 22 car, left half
  "######..",".#....#.","########","#.####.#","######.#","......##","......##",                         # 29 car, right half
  "...#....","..###...","#######.",".#.#.#..",                                                          # 36 aeroplane
  "..####..",".######.",".#.##.#.",".######.","..#..#..","########","#.####.#","#.####.#","..####..","..#..#..",".##..##.",  # 40 enemy
  "...##...","..####..",".######."),                                                                      # 51 weapon, 54 empty car small
)
def text():             # tl signs from table position ti of LET, to column tx, line ty
    while tl != 0:
        letter()
        ti = ti + 1
        tx = tx + 1
        tl = tl - 1
def letter():
    c = LET[ti]
    c = c + (c << 2)
    q = (ty << 3) + (tx >> 1)
    for j in range(5):
        w = GLYPH[c]
        if (tx & 1) == 0:
            w = w << 4
        buf[q] |= w
        c = c + 1
        q = q + 8
def flight():
    for i in range(8):
        px = (STX[i] + n) & 63
        py = STY[i]
        dot()
    for i in range(4):
        px = ((i << 4) - (n >> 1)) & 63
        py = 12
        ps = (i & 1) << 2
        ph = 4
        sprite()
    px = 0
    pb = 63
    pat = 255
    for i in range(4):
        py = DEEP[((i << 2) + n) & 15]
        hfill()
    b = BANK[(n >> 2) & 15]
    for i in range(7):
        s = LINE[i] + b
        s = s - 128
        a = 128
        for py in range(16, 32):
            px = a >> 2
            dot()
            a = a + s
    px = 28 + (b << 2)
    py = 23 - b
    ps = 36
    ph = 4
    sprite()
def race():
    for i in range(8):
        px = ((i << 3) + (n >> 2)) & 63
        py = 7 + (i & 1)
        ps = (i & 2) << 1
        ph = 4
        sprite()
    b = BEND[(n >> 3) & 15]
    a = 128
    s = 0
    py = 32
    while py != 12:
        py = py - 1
        if (py & 3) == 3:
            s = s + b
        a = a + s
        c = a >> 2
        MID[py] = c
        w = py - 9
        pat = 85
        if ((py + n) & 4) == 0:
            pat = 170
        px = 0
        pb = c - w
        hfill()
        px = c + w
        pb = 63
        hfill()
        if ((py + n) & 2) == 0:
            px = c
            dot()
    for i in range(3):
        py = 12 + (((n >> i) + (i << 2)) & 15)
        px = MID[py] - 4 + (i << 1)
        ps = 22 + ((i & 1) << 4)
        ph = 6
        sprite()
    b = b << 1
    px = 24 + b
    py = 24
    ps = 22
    ph = 7
    sprite()
    px = 32 + b
    ps = 29
    sprite()
def crowd():
    px = 0
    pb = 63
    pat = 255
    py = 28
    hfill()
    for py in range(29, 32):
        pat = 85
        if ((py + n) & 1) == 0:
            pat = 170
        hfill()
    pat = 255
    px = 8
    pb = 30
    py = 16
    hfill()
    px = 38
    pb = 60
    hfill()
    if n == 0:
        for i in range(12):
            XS[i] = FX[i]
    for i in range(12):
        XS[i] = (XS[i] + FV[i]) & 63
        px = XS[i]
        py = FY[i]
        ps = 8
        if ((n + i) & 1) == 0:
            ps = 15
        ph = 7
        sprite()
        if ((n + i) & 7) == 0:
            pb = px
            px = 0
            py = py + 3
            hfill()
def battle():
    for i in range(16):
        w = WALL[(i + n) & 31]
        s = 16 - w
        c = 255
        if w < 8:
            c = 85
        if w < 5:
            c = 17
        a = 240
        if (i & 1) != 0:
            a = 15
        q = (s << 3) + (i >> 1)
        j = w << 1
        while j != 0:
            buf[q] |= c & a
            if w < 8:
                c = c ^ 255
            q = q + 8
            j = j - 1
    px = (n + 20) & 63
    py = 11 + BANK[n & 15]
    ps = 40
    ph = 11
    sprite()
    px = (40 - n) & 63
    py = 13
    sprite()
    px = 28
    py = 29
    ps = 51
    ph = 3
    sprite()
def scene():
    n = 0
    r = STEPS[k]
    mark()
    while n != r:
        clear()
        if k == 0:
            flight()
        if k == 1:
            race()
        if k == 2:
            crowd()
        if k == 3:
            battle()
        ty = 0
        name()
        px = 30
        pb = 30 + (n >> GAUGE)
        py = 2
        pat = 255
        hfill()
        check()
        show()
        n = n + 1
        pace()
def number():           # v tenths, to column tx of line ty
    w = 0
    while v >= 100:
        v = v - 100
        w = w + 1
    d = 0
    while v >= 10:
        v = v - 10
        d = d + 1
    if w != 0:
        LET[0] = w + 1
        ti = 0
        tl = 1
        text()
    else:
        tx = tx + 1
    LET[0] = d + 1
    LET[1] = 37
    LET[2] = v + 1
    ti = 0
    tl = 3
    text()
def hexa():             # v as two signs
    LET[0] = (v >> 4) + 1
    LET[1] = (v & 15) + 1
    ti = 0
    tl = 2
    text()
def name():
    ti = NAME_AT + (k << 2) + (k << 1)
    tx = 0
    tl = 6
    text()
def main():
    clear()
    for k in range(4):
        ti = T1_AT + (k << 4)
        ty = k << 3
        tx = 0
        tl = 16
        text()
    show()
    second()
    for k in range(4):
        scene()
        rate()
        FPS[k] = v
    clear()
    for k in range(4):
        ty = (k << 2) + (k << 1)
        name()
        v = FPS[k]
        tx = 10
        number()
    ti = T5_AT
    for k in range(4):
        v = CK[k]
        if v != EXPECT[k]:
            ti = T6_AT
    tx = 0
    ty = 26
    tl = 3
    text()
    tx = 4
    for k in range(4):
        v = CK[k]
        hexa()
    show()
    while 1:
        pass
