# xvart.py : what only this console has: slices of wall, the room's colours line by line, sounds
from art import *
import numpy as np
from colours import code
from systems import pal
def more(g):
    arr,define,data,D,O=(g[k] for k in ("arr","define","data","DATA","O"))
    def part(name): o=[l for l in O if l.startswith(f"#define {name} ")][0].split()[2].split(","); at=int(o[1][:-2]); return bytes(D[at:at+int(o[2])])
    for n in range(3): data(f"TILES{n}",part(f"BG{n}")+part(f"BGX{n}")) # both layers take their squares from one place
    def whole(name,b): # inside of 65536 bytes
        if len(D)%65536+len(b)+256>65536: D.extend(bytes(-len(D)%65536))
        data(name,b)
    for n in range(4): whole(f"THINGS{n}",part(f"FG{n}"))
    # ---- walls: slices four points wide in squares of 8 by 16, whose right half is empty. Several heights, 32 places on the wall, three kinds
    R=random.Random(4); T=[]
    for k in range(3):
        bh,bw=((16,16),(32,32),(16,32))[k]; tone={}; t=[[0]*64 for _ in range(64)]
        for y in range(64):
            for x in range(64):
                rw=y//bh; q=(x+(rw%2)*bw//2)%64; c=q//bw; yy=y%bh; xx=q%bw; v=9+tone.setdefault((rw,c),R.randrange(-2,3))+R.choice((-1,0,0,0,1))
                if yy<2: v+=3
                if xx<2: v+=2
                if yy>=bh-2 or xx>=bw-2: v=3
                if k==2 and 16<=y<48 and 16<=x<48: v=2 if y in (16,47) or x in (16,47) else 15 if y//4%2 and R.random()<.45 else 5
                t[y][x]=min(15,max(1,v))
        T.append(np.array(t))
    mix=lambda a,b,t:tuple(a[i]+(b[i]-a[i])*t for i in range(3)); PAIR=(((224,112,84),(34,12,14)),((112,190,120),(12,28,20)),((124,156,224),(14,18,42))); P=b""
    for hi,lo in PAIR:
        for dark in range(4): P+=pal([(0,0,0)]+[mix(lo,hi,max(0,v-dark*2.4)/15) for v in range(1,16)])
    data("PALW",P)
    HS=[]; h=4.; scale=.5*g["W"]/2/g["f"]*2 # the height of a wall one field away, times 256 / distance
    top=scale*256/40
    while h<top: HS.append(round(h)); h+=max(3,h*.075)
    HS.append(round(top)); B=bytearray(part("BG3")[:1024]).ljust(1024,b"\0"); num=16; first=[]; rows=[]
    for h in HS:
        n=min(14,max(2,-(-h//32)*2)); rows.append(n); first.append(num); ys=np.arange(n*16)+.5-n*8; v=(ys+h/2)*64/h; ok=(v>=0)&(v<64); vi=np.clip(v.astype(int),0,63)
        for k in range(3):
            for u in range(32):
                a=T[k][vi,u*2+(1 if u*2%16 not in (14,0) else 0)]; b=T[k][vi,u*2]; c=np.where(ok,a if h>=60 else (a+b+1)//2,0); o=np.zeros((n*16,4),np.uint8); o[:,0]=o[:,1]=c*17; B+=o.tobytes(); num+=n
    assert num<65536; print("heights",len(HS),"squares of wall",num); data("SLICES_",B); arr("wallat","u16",first); arr("wallrows","u8",rows)
    near=[min(range(len(HS)),key=lambda i:abs(HS[i]-min(top,scale*256/(q*4+2)))) for q in range(1024)]; arr("wallh","u8",near)
    # ---- the room behind the walls: a colour for every line
    M=108; room=[mix((14,16,34),(66,82,140),1-(y+.5)/M) if y<M else mix((16,14,12),(150,124,92),min(1,(y+.5-M)/M)) for y in range(216)]; L=[(0,0)]*16+[code(c) for c in room]+[(0,0)]*24; arr("room_a","u8",[a for a,_ in L]); arr("room_b","u8",[b for _,b in L])
    # ---- sounds, 8 bits, 128 is their end. The chip counts only inside of 65536 bytes
    def sound(name,v):
        b=bytes(int(max(-127,min(127,round(x))))&255 for x in v)+b"\x80"
        whole(name,b)
    def wave(per,n,tau,f): return [f(i%per/per)*math.exp(-i/per/tau)*min(1,i/12) for i in range(per*n)]
    sq=lambda w,b:lambda x:b*sum(math.sin(2*math.pi*k*x)*math.sin(math.pi*k*w)/k for k in range(1,9))
    sound("LEAD",wave(32,240,60,sq(.25,72))); sound("SECOND",wave(32,240,80,sq(.5,84))); sound("BASS",wave(64,110,34,lambda x:112*(math.sin(2*math.pi*x)+.35*math.sin(4*math.pi*x)+.15*math.sin(6*math.pi*x))/1.25))
    R=random.Random(3); lo=0; b=[]
    for i in range(9000): lo+=(R.uniform(-1,1)-lo)*.45; b.append(lo*230*math.exp(-i/2600))
    sound("BOOM",b); sound("TICK",[R.uniform(-1,1)*105*math.exp(-i/330) for i in range(1600)]); sound("DRUM",[(math.sin(2*math.pi*(i*.0125-i*i*1.1e-6))*100+R.uniform(-1,1)*24)*math.exp(-i/900) for i in range(3600)])
