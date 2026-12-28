# lcd.py : where the 32 by 16 points are in the display memory, and a picture as the few instructions that change the one before
def addr(x,h):
    """address inside page E of the byte for column x, half h (0 top, 1 bottom)"""
    a=2*x if x<8 else 2*x+2 if x<16 else 40+2*(31-x) if x>=24 else 58+2*(23-x)
    return a+128*h
def cells(f):
    return {addr(x,h):sum(int(f[h*8+y,x])<<y for y in range(8)) for x in range(32) for h in (0,1)}
def delta(prev,now,state=None):
    o=[]; at=None
    for a in sorted(now):
        if prev is None or prev[a]!=now[a]:
            if at!=a: o.append(f"\tld x,#{a}")
            o.append(f"\tlbpx {now[a]}"); at=(a+2)&255
    return o
