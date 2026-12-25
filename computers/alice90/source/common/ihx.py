# ihx.py : reads what the linker wrote
def read(name):
    m={}
    for l in open(name):
        r=bytes.fromhex(l.strip()[1:])
        if r[3]==0:
            for i,v in enumerate(r[4:4+r[0]]): m[(r[1]<<8|r[2])+i]=v
    return m
def flat(m,a,b,fill=255): assert min(m)>=a and max(m)<b,(hex(min(m)),hex(max(m))); print("program",max(m)+1-a,"of",b-a); return bytes(m.get(i,fill) for i in range(a,b))
