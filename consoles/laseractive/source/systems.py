# systems.py : what each console's screen can take
def planes4(t): return b"".join(bytes(sum((t[y*8+x]>>k&1)<<(7-x) for x in range(8)) for k in range(4)) for y in range(8))
def tall(t): return planes4(t[:64])+planes4(t[64:])
le=lambda v:bytes((v&255,v>>8))
SMS=dict(table=1,name="MASTER SYSTEM",title=("MASTER","SYSTEM"),W=256,H=192,LAND=96,LH=88,bgcol=16,bgpal=2,flip=1,sprcol=16,sprpal="shared",sprflip=0,cell=(8,16),maxbg=256,maxfg=64,period=128,wallplain=1,bank=16384,landrow=12,bands=(40,88,152),floors=(70,98,126,150),
    enc=dict(tile=planes4,sprite=tall,ent=lambda n,f,p:n|((f&1)<<9)|((f&2)<<9)|p<<11,entb=le,pal=lambda p:bytes(((c[0]+42)//85|(c[1]+42)//85<<2|(c[2]+42)//85<<4) for c in (list(p)+[(0,0,0)]*16)[:16])),
    freq=lambda f:3579545/32/(f*2),freqmax=1023)
def ggp(p): return b"".join(le((c[0]+8)//17|(c[1]+8)//17<<4|(c[2]+8)//17<<8) for c in (list(p)+[(0,0,0)]*16)[:16])
GG=dict(SMS,name="GAME GEAR",title=("GAME GEAR","BENCHMARK"),W=160,H=144,LAND=72,LH=64,landrow=9,bands=(32,64,112),floors=(48,70,92,110),enc=dict(SMS["enc"],pal=ggp))
SYS=dict(sms=SMS,gg=GG)
def planes22(t): p=[bytes(sum((t[y*8+x]>>k&1)<<(7-x) for x in range(8)) for y in range(8)) for k in range(4)]; return b"".join(bytes((p[a][y],p[a+1][y])) for a in (0,2) for y in range(8))
def spr16(t): # 16 by 16, four planes of 16 words, the left half in the high byte
    return b"".join(le(sum((t[y*16+x]>>k&1)<<(15-x) for x in range(16))) for k in range(4) for y in range(16))
q3=lambda v:(v*7+127)//255
pcep=lambda p:b"".join(le(q3(c[1])<<6|q3(c[0])<<3|q3(c[2])) for c in (list(p)+[(0,0,0)]*16)[:16])
SYS["pce"]=dict(squares=1,detail=512,name="TURBOGRAFX-16",title=("TURBOGRAFX","BENCHMARK"),W=256,H=224,LAND=112,LH=104,bgcol=16,bgpal=16,flip=0,sprcol=16,sprpal="one",sprflip=1,cell=(16,16),maxbg=768,maxfg=240,bank=8192,landrow=14,bands=(48,104,176),floors=(82,116,146,174),wallplain=1,
    enc=dict(tile=planes22,sprite=spr16,ent=lambda n,f,p:(n+256)|p<<12,entb=le,pal=pcep),freq=lambda f:3579545/32/f,freqmax=4095)
SYS["sgx"]=dict(SYS["pce"],name="SUPERGRAFX",title=("SUPERGRAFX","BENCHMARK"),front=1)

# WonderSwan Color: four planes, one byte with four points a row (packed); WonderSwan: two planes, greys
def packed4(t): return bytes(t[i]<<4|t[i+1] for i in range(0,64,2))
def planes2(t): return b"".join(bytes(sum((t[y*8+x]>>k&1)<<(7-x) for x in range(8)) for k in range(2)) for y in range(8))
wspal=lambda p:b"".join(le((c[0]+8)//17<<8|(c[1]+8)//17<<4|(c[2]+8)//17) for c in (list(p)+[(0,0,0)]*16)[:16])
grey=lambda c:15-min(15,int((c[0]*3+c[1]*6+c[2])/10*16/256)) # 0 is white
greys=lambda p:(lambda g:bytes((g[0]|g[1]<<4,g[2]|g[3]<<4)))([grey(c)//2 for c in (list(p)+[(0,0,0)]*4)[:4]])
SYS["wsc"]=dict(name="WS COLOR",title=("WS COLOR","BENCHMARK"),W=224,H=144,LAND=72,LH=64,bgcol=16,bgpal=14,flip=1,sprcol=16,sprpal="class",sprflip=1,cell=(8,8),maxbg=512,maxfg=400,landrow=9,bands=(32,64,112),floors=(48,70,92,110),wallplain=1,front=1,frontafter=1,frontpal=7,bank=65536,
    enc=dict(tile=packed4,sprite=packed4,ent=lambda n,f,p:n|p<<9|1<<13|((f&1)<<14)|((f&2)<<14),entb=le,pal=wspal),freq=lambda f:2048-3072000/32/f,freqmax=2047)
SYS["ws"]=dict(SYS["wsc"],name="WONDERSWAN",title=("WONDERSWAN","BENCHMARK"),wallplain=0,greys=lambda c:grey(c)//2,bgcol=4,bgpal=12,sprcol=4,front=0,maxbg=400,maxfg=112,
    enc=dict(tile=planes2,sprite=planes2,ent=lambda n,f,p:n|p<<9|((f&1)<<14)|((f&2)<<14),entb=le,pal=greys))
# Virtual Boy: two planes in words, black and three reds
def vbt(t): return b"".join(le(sum(t[y*8+x]<<(2*x) for x in range(8))) for y in range(8))
red4=lambda c:min(3,int((c[0]*3+c[1]*6+c[2])/10*4/225))
vbp=lambda p:le(sum(red4(c)<<(2*i) for i,c in enumerate((list(p)+[(0,0,0)]*4)[:4]) if i)|red4(p[0])<<8)
SYS["vb"]=dict(name="VIRTUAL BOY",title=("VIRTUAL","BOY"),W=256,H=224,LAND=112,LH=104,greys=red4,levels=(("0100210022113?03".replace("?","0"),"0112"),("0133211132103003","0122"),("0012311103020003",),("0001121331111003",)),bgcol=4,bgpal=4,flip=1,sprcol=4,sprpal="class",sprflip=1,cell=(8,8),maxbg=1000,maxfg=1000,landrow=14,bands=(48,104,176),floors=(82,116,146,174),
    enc=dict(tile=vbt,sprite=vbt,ent=lambda n,f,p:n|p<<14|((f&1)<<13)|((f&2)<<11),entb=le,pal=vbp),freq=lambda f:2048-5000000/32/f,freqmax=2047)
# Atari Lynx: no squares, a chip that copies pictures, any size (lynxart.py). Sound: how long in microseconds, below 256, and the clock's divider above
def lyf(f):
    t=1e6/(2*f); n=0
    while t/2**n>255: n+=1
    return round(t/2**n)-1|(0x18|n)<<8
SYS["lynx"]=dict(name="ATARI LYNX",align=1024,title=(),own="lynxart",W=160,H=102,LAND=48,LH=46,half=47,tallmax=94,rays=40,bands=(22,44,76),floors=(34,48,62,73),bgcol=16,bgpal=1,flip=0,sprcol=16,sprpal="",sprflip=1,cell=(8,8),enc={},freq=lyf,freqmax=65535)
# Watara Supervision: nothing but a picture in memory (svart.py)
SYS["sv"]=dict(name="SUPERVISION",title=(),own="svart",squares=1,W=160,H=144,LAND=72,LH=64,half=68,rays=40,period=128,bands=(36,72,112),floors=(52,72,90,108),bgcol=16,bgpal=1,flip=0,sprcol=16,sprpal="",sprflip=1,cell=(8,8),enc={},freq=lambda f:125000/f,freqmax=2047)
# Neo Geo CD: columns of 16 by 16 squares, each made smaller by the chip, and letters in front of all (neoart.py). 320 points wide; the game counts 256 across
def fixt(t): return bytes(t[y*8+x]|t[y*8+x+1]<<4 for x in (4,6,0,2) for y in range(8))
be=lambda v:bytes((v>>8,v&255))
def neoc(c): r,g,b=((v*31+127)//255 for v in c); return (r&1)<<14|(g&1)<<13|(b&1)<<12|(r>>1)<<8|(g>>1)<<4|b>>1
SYS["neocd"]=dict(name="NEO GEO CD",title=("NEO GEO CD","BENCHMARK"),own="neoart",pages=1,W=256,H=224,LAND=112,LH=104,rays=64,tallmax=127,half=104,bands=(48,104,176),floors=(82,116,146,174),bgcol=16,bgpal=1,flip=0,sprcol=16,sprpal="",sprflip=1,cell=(8,8),
    enc=dict(tile=fixt,pal=lambda p:b"".join(be(neoc(c)) for c in p)),freq=lambda f:125000/f,freqmax=4095)

# Neo Geo Pocket Color: two bits a point, 16 lists of three colours for each picture and for the things; Neo Geo Pocket: 2 lists of three greys
def ngt(t): return b"".join(le(sum(t[y*8+x]<<(14-2*x) for x in range(8))) for y in range(8))
ngpal=lambda p:b"".join(le((c[2]+8)//17<<8|(c[1]+8)//17<<4|(c[0]+8)//17) for c in (list(p)+[(0,0,0)]*4)[:4])
SYS["ngpc"]=dict(fewer=1,name="POCKET COLOR",title=("NEO GEO","POCKET"),subtitle="COLOR BENCHMARK",W=160,H=152,LAND=80,LH=64,bgcol=4,bgpal=16,flip=1,sprcol=4,sprpal="class",sprflip=1,cell=(8,8),maxbg=512,maxfg=512,landrow=10,bands=(40,72,120),floors=(56,78,100,118),wallplain=0,front=1,frontafter=1,frontpal=0,bank=65536,
    enc=dict(tile=ngt,sprite=ngt,ent=lambda n,f,p:n|p<<9|((f&1)<<15)|((f&2)<<13),entb=le,pal=ngpal),freq=lambda f:3072000/32/f,freqmax=1023)
SYS["ngp"]=dict(SYS["ngpc"],fewer=0,plain=(1,),name="NEO GEO POCKET",subtitle="BENCHMARK",wallplain=0,greys=lambda c:grey(c)//2,bgpal=2,sprpal="one",
    enc=dict(tile=ngt,sprite=ngt,ent=lambda n,f,p:n|p<<13|((f&1)<<15)|((f&2)<<13),entb=le,pal=lambda p:bytes(grey(c)//2 for c in (list(p)+[(0,0,0)]*4)[:4])))
# Super A'can: four planes packed in nibbles; one turnable layer whose lines can each lie elsewhere, things of any size out of squares
be=lambda v:bytes((v>>8,v&255))
def nib(t): return bytes(t[i]<<4|t[i+1] for i in range(0,64,2))
SYS["acan"]=dict(name="SUPER A'CAN",title=("SUPER","A'CAN"),W=256,H=224,LAND=112,LH=104,bgcol=16,bgpal=8,flip=1,sprcol=16,sprpal="class",sprflip=1,cell=(8,8),maxbg=1000,maxfg=1000,detail=900,landrow=14,bands=(48,104,176),floors=(82,116,146,174),wallplain=1,
    enc=dict(tile=nib,sprite=nib,ent=lambda n,f,p:n|p<<12|(f&1)<<10|(f&2)<<10,entb=be,pal=lambda p:b"".join(be(int(c[2]*31/255+.5)<<10|int(c[1]*31/255+.5)<<5|int(c[0]*31/255+.5)) for c in (list(p)+[(0,0,0)]*16)[:16])),freq=lambda f:f*64*1024/44744.3,freqmax=65535)
# Gamate: nothing but two planes of points (gamart.py)
SYS["gam"]=dict(name="GAMATE",title=(),own="gamart",squares=1,W=160,H=144,LAND=72,LH=64,half=68,rays=40,period=128,bands=(40,72,112),floors=(52,72,90,108),bgcol=16,bgpal=1,flip=0,sprcol=16,sprpal="",sprflip=1,cell=(8,8),enc={},freq=lambda f:4433000/4/16/f,freqmax=4095)
# Casio Loopy: a picture of bytes made by the program, large things, one layer of squares in front (loopyart.py)
SYS["loopy"]=dict(name="CASIO LOOPY",title=("CASIO","LOOPY"),own="loopyart",pages=1,pagecol=3,align=4,front=1,frontpal=0,W=256,H=224,LAND=112,LH=104,rays=64,tallmax=250,half=108,bands=(48,104,176),floors=(82,116,146,174),bgcol=16,bgpal=1,flip=1,sprcol=16,sprpal="",sprflip=1,cell=(8,8),maxbg=9999,maxfg=9999,
    enc=dict(tile=nib,ent=lambda n,f,p:n+256|p<<12|(f&1)<<14|(f&2)<<14,entb=be,pal=lambda p:b"".join(be(int(c[0]*31/255+.5)<<10|int(c[1]*31/255+.5)<<5|int(c[2]*31/255+.5)) for c in (list(p)+[(0,0,0)]*16)[:16])))
# Casio PV-1000: squares out of the cartridge and nothing else (pvart.py)
SYS["pv"]=dict(notall=1,name="PV-1000",title=(),own="pvart",W=224,H=192,LAND=88,LH=96,rays=28,half=92,period=256,bands=(52,96,152),floors=(70,98,126,150),bgcol=16,bgpal=1,flip=0,sprcol=16,sprpal="",sprflip=1,cell=(8,8),enc={},freq=lambda f:17897725/5/1024/f/2,freqmax=63)
# GameKing: 48 by 32 points, one point is four steps of the game (gkart.py)
SYS["gk"]=dict(notall=1,squares=1,name="GAMEKING",title=(),own="gkart",W=192,H=136,LAND=64,LH=64,rays=48,half=64,period=256,bands=(36,72,108),floors=(52,72,90,106),bgcol=16,bgpal=1,flip=0,sprcol=16,sprpal="",sprflip=1,cell=(8,8),enc={},freq=lambda f:f*65536/6000,freqmax=65535)
# consoles whose program paints a picture of 320 by 240 points of 16 bits (rgbart.py, fb/fb.h)
SYS["hs"]=dict(name="HYPERSCAN",title=(),own="rgbart",align=4,W=256,H=240,LAND=120,LH=112,rays=160,tallmax=250,half=116,bands=(52,112,192),floors=(88,124,156,188),bgcol=16,bgpal=1,flip=0,sprcol=16,sprpal="",sprflip=1,cell=(8,8),maxbg=9999,maxfg=9999,enc={},freq=lambda f:f*65536/22076.5,freqmax=65535)
SYS["sp"]=dict(SYS["hs"],name="SPMP8000",key=0xF81F)
SYS["nu"]=dict(SYS["hs"],name="NUON",bits="ycc",big=1,freq=lambda f:f*65536/32000)
SYS["pip"]=dict(SYS["hs"],name="PIPPIN",bits=555,big=1,freq=lambda f:f*65536/22050)
# V.Smile (vsm/vsart.py)
SYS["vsm"]=dict(SYS["hs"],name="V.SMILE",own="vsart",rays=80,freq=lambda f:f*32*(1<<19)/281250/2)

# LaserActive: the PC Engine, with a film behind
SYS["la"]=dict(SYS["pce"],name="LASERACTIVE",title=("LASERACTIVE","BENCHMARK"),film=1)
