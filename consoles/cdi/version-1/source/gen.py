#!/usr/bin/env python3
"""gen.py: draws every picture, writes the tune and packs all of it for the CD-i benchmark. Everything is made here by formula.
out: data.bin (packed parts), data.h (where they are), music.bin"""
import sys,os,struct,numpy as np
sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))+'/common',os.path.dirname(os.path.abspath(__file__))+'/../common']
import art,tune
from art import *
from PIL import Image
OUT=sys.argv[1] if len(sys.argv)>1 else '.'
BE=lambda f,*a:struct.pack('>'+f,*a)
# ---------- packing: groups of (literal count, bytes, distance, length), like LZ4 but big end first
def pack(d):
    n=len(d); o=bytearray(BE('I',n)); tab={}; i=lit=0
    def num(v):
        while v>=255: o.append(255); v-=255
        o.append(v)
    while i<n:
        k=d[i:i+4]; best=0; bd=0
        if len(k)==4:
            for c in tab.get(k,())[-24:]:
                if i-c>65535: continue
                l=4; m=min(n-i,8000)
                while l<m and d[c+l]==d[i+l]: l+=1
                if l>=best: best=l; bd=i-c
        if best>=5:
            a=i-lit; o.append(min(a,15)<<4|min(best-4,15))
            if a>=15: num(a-15)
            o+=d[lit:i]; o+=BE('H',bd)
            if best-4>=15: num(best-19)
            for q in range(i,min(i+best,n-3),1 if best<64 else 7): tab.setdefault(d[q:q+4],[]).append(q)
            i+=best; lit=i
        else:
            if len(k)==4: tab.setdefault(k,[]).append(i)
            i+=1
    a=n-lit; o.append(min(a,15)<<4)
    if a>=15: num(a-15)
    o+=d[lit:n]+b'\0\0'; return bytes(o)
# ---------- colours
def quant(px,n):
    px=np.clip(np.asarray(px).reshape(-1,3),16,252).astype(np.uint8)
    if len(px)>400000: px=px[::len(px)//400000+1]
    im=Image.fromarray(px[None]); q=im.quantize(n,method=Image.Quantize.MEDIANCUT,kmeans=2,dither=Image.Dither.NONE); p=np.array(q.getpalette()[:n*3]).reshape(-1,3)&0xfc
    return np.concatenate([p,np.zeros((n-len(p),3),int)])
def near(rgb,pal,dither=0):
    s=np.asarray(rgb,float).copy()
    if dither: y,x=np.mgrid[0:s.shape[0],0:s.shape[1]]; b=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47; s+=(b[y&3,x&3]*dither)[...,None]
    f=s.reshape(-1,3); o=np.zeros(len(f),int); P=pal.astype(float)
    for i in range(0,len(f),65536): o[i:i+65536]=((f[i:i+65536,None]-P[None])**2).sum(-1).argmin(1)
    return o.reshape(s.shape[:2])
KEY=(252,0,252)
def words(p): return b''.join(BE('BBBB',0,*map(int,c)) for c in p)
# ---------- sprites
def crop(p):
    rgb,m=p; ys=np.where(m.any(1))[0]; xs=np.where(m.any(0))[0]; return rgb,m,xs[0]&~1,ys[0],((xs[-1]+2)&~1),ys[-1]+1
def enc(ix,m,ox,oy):
    h,w=ix.shape; rows=[]; d=b''
    for y in range(h):
        rows.append(len(d)); x=0; r=b''
        while x<w:
            if x&1==0 and x+1<w and m[y,x] and m[y,x+1]:
                e=x
                while e+1<w and m[y,e] and m[y,e+1]: e+=2
                n=(e-x)//2; L=n//2; B=bytes(ix[y,x:e].astype(np.uint8))
                if L: r+=BE('HH',x,4+(33-L)*2)+B[:L*4]
                if n&1: r+=BE('HH',x+L*4,0)+B[L*4:]
                x=e
            else:
                if m[y,x]: r+=BE('HBB',x,0x80,ix[y,x])
                x+=1
        d+=r+b'\xff\xff'
    return BE('hhhh',w,h,ox,oy)+b''.join(BE('H',v) for v in rows)+d
class Pack:
    def __init__(s): s.p=[]; s.names={}
    def add(s,name,p,foot=None,mid=False):
        """foot: the picture row that stands on the ground"""
        rgb,m,x0,y0,x1,y1=crop(p); h,w=m.shape; s.names.setdefault(name,len(s.p)); assert x1-x0<=128,(name,x1-x0)
        s.p.append((rgb[y0:y1,x0:x1],m[y0:y1,x0:x1],(x0-w//2)&~1,y0-(h//2 if mid else (h if foot is None else foot))))
    def write(s):
        pal=np.concatenate([[KEY],quant(np.concatenate([p[0][p[1]] for p in s.p]),126),[(16,16,16)]]); t=b''; d=b''; base=4*len(s.p)
        for rgb,m,ox,oy in s.p:
            t+=BE('I',base+len(d)); ix=near(rgb,pal[1:])+1; b=enc(ix,m,ox,oy); d+=b+b'\0'*(len(b)&1)
        return pal,t+d
def label(t,col,s=2,sh=(16,16,24)):
    im=np.zeros((9*s+2,6*s*len(t)+4,3)); K=(1,2,3); im[:]=K; text(im,1,1,t,col,s,sh); m=(im!=np.array(K)).any(-1); return im,m
def ringpic(R0,w):
    y,x=np.mgrid[0:w*3,0:w*3]; c=w*1.5-.5; X=(x-c)/3; Y=(y-c)/3; d=np.hypot(X,Y); th=max(1.3,R0*.17); u=(d-R0)/th; m=abs(u)<1; z=np.sqrt(np.clip(1-u*u,0,1)); lit=np.clip(.35+.6*z+.35*u*(X+-Y*-1*-1)/np.maximum(d,1)*-1,.2,1.25); rgb=np.array((250,190,50))*lit[...,None]+90*np.clip(lit-1,0,1)[...,None]
    g=lambda a:a.reshape(w,3,w,3,-1).mean((1,3)); f=g(m[...,None]*1.); return g(rgb*m[...,None])/np.maximum(f,1e-3),f[...,0]>.45
HUD=[('n%d'%i,str(i)) for i in range(10)]+[('slash','/')]
def hud(P,name):
    P.add('name',label(name,(255,240,150),2),foot=0)
    for n,t in HUD: P.add(n,label(t,(240,240,250),1),foot=0)
parts={}; H=[]
def scene(tag,P,b,*bs):
    """b: a list of (name, rgb picture, dither): behind pictures, one set of 128 colours"""
    pal,d=P.write(); B=quant(np.concatenate([np.asarray(p).reshape(-1,3) for _,p,_ in b]),128)
    parts[tag+'_pal']=words(pal)+words(B); parts[tag+'_spr']=pack(d); print(tag,'sprites',len(d),'->',len(parts[tag+'_spr']))
    for n,p,q in b:
        r=near(p,B,q).astype(np.uint8).tobytes(); parts[tag+'_'+n]=pack(r); print(' ',n,len(r),'->',len(parts[tag+'_'+n]))
    for n,i in P.names.items(): H.append('#define %s_%s %d'%(tag.upper(),n.upper(),i))
SZ=[.10,.14,.20,.28,.40,.56,.78,1.08]; H.append('#define SIZES %d'%len(SZ))
def sized(P,name,m,w,h,top,**k):
    for z in SZ:
        s=z*top; W=max(6,int(w*s+3)&~1); hh=max(5,int(h*s+2)); P.add(name,art.pic(m,W,hh,scale=s,**k))
def road_rows(n,w):
    """n rows, nearest last, two sets of stripes. one square stands for two on the screen"""
    o=np.zeros((2*n,w,3)); nz=noise(w,n,8,4,3)
    for ph in(0,1):
        for j in range(n):
            s=(j+3)/(n+2); x=(np.arange(w)+.5-w/2)/(s*74); a=abs(x); g=np.array((70,150,66) if ph else (58,132,58)); c=np.tile(g,(w,1)).astype(float)
            c[a<1.16]=(196,60,50) if ph else (228,226,220); c[a<1.0]=(104,104,114) if ph else (98,98,108); c[(a<.95)&(a>.90)]=(222,222,214)
            if ph: c[(abs(a-.32)<.022)]=(226,224,206)
            o[ph*n+j]=c*(.88+.24*nz[j])[:,None]*(.80+.2*s)
    return o
def main():
    # title and result page
    P=Pack(); W=lambda n,t,c,s: P.add(n,label(t,c,s),foot=0)
    P.add('ship',art.pic(art.ship('blue',1),124,60,yaw=.7,scale=1.75,foot=34,pitch=.35),mid=True); P.add('car',art.pic(art.car('red'),116,58,yaw=.75,scale=1.5,pitch=.25,foot=50),mid=True); P.add('robot',art.pic(art.robot(.1),64,84,yaw=.5,scale=1.1,foot=78),mid=True)
    for i in range(64):
        c=chr(32+i)
        if c==' ': c='.'
        P.add('font',label(c,(236,240,250),1),foot=0)
    for i in range(64):
        c=chr(32+i)
        if c==' ': c='.'
        P.add('big',label(c,(255,226,120),2),foot=0)
    sk=np.zeros((240,384,3)); sk[:138]=np.asarray(art.sky(384,138,7,1.0)); f=noise(256,256,32,6,4); y,x=np.mgrid[0:102,0:384]; z=9000/(y+6); u=((x-192)*z/150).astype(int)&255; v=(z*1.6).astype(int)&255
    sk[138:]=mix((44,96,50),(120,164,78),np.clip(f[v,u]*1.5-.25,0,1))*(.72+.28*np.clip(y/60,0,1))[...,None]
    scene('title',P,[('back',sk*.66,10)])
    # FLIGHT
    P=Pack(); hud(P,'FLIGHT')
    for z in SZ:
        r=34*z*1.3; w=int(r*2.5+4)&~1; P.add('ring',ringpic(r,w),mid=True)
    sized(P,'saucer',moved(art.saucer(.1),t=(0,0,10)),64,34,1.45,pitch=.25)
    sized(P,'tree',art.tree(0),64,92,.95)
    for r in(-.45,0,.45): P.add('player',art.pic(moved(art.ship('red',1),art.rot(r,0,0)),84,52,yaw=pi,scale=1.35,foot=28,pitch=.42),mid=True)
    n=noise(128,128,32,5,4); f=noise(128,128,8,9,3); y,x=np.mgrid[0:128,0:128]; g=mix((52,120,56),(120,168,74),np.clip(n*1.5-.25,0,1))*(.8+.4*f)[...,None]; river=abs(((x-64-14*np.sin(y*2*pi/128))))<9; g=np.where(river[...,None],np.array((56,120,200))*(.85+.3*f)[...,None],g); fld=(x//32+y//32*3)%5==0; g=np.where((fld&~river)[...,None],np.array((206,180,86))*(.84+.12*((y>>1)&1)+.1*f)[...,None],g)
    m1=(g+np.roll(g,1,0)+np.roll(g,1,1)+np.roll(g,(1,1),(0,1)))/4
    m2=sum(np.roll(m1,(a,b),(0,1)) for a in(0,2,4,6) for b in(0,2,4,6))/16
    pan=np.asarray(art.sky(768,112,3,1.02))
    scene('flight',P,[('pan',pan,9),('tex',np.concatenate([g,m1,m2]),6)])
    # RACE
    P=Pack(); hud(P,'RACE')
    for c in('blue','gold','green'): sized(P,'car_'+c,art.car(c),46,34,1.62,yaw=pi/2*2,pitch=.2)
    sized(P,'tree',art.tree(1),64,92,1.02); sized(P,'pine',art.tree(5),64,92,.8); sized(P,'lamp',art.lamp(),18,66,1.6)
    for r in(-.28,0,.28): P.add('player',art.pic(art.car('red'),104,60,yaw=pi+r,scale=1.72,pitch=.24,foot=54))
    p2=np.asarray(art.sky(768,120,11,1.0)); rr=road_rows(128,384)
    scene('race',P,[('pan',p2,9),('road',rr,0)])
    # CROWD
    P=Pack(); hud(P,'CROWD')
    for c in('red','blue','gold','green','violet'):
        for q,yaw in(('l',-1.1),('r',1.1)):
            for i in range(4): P.add('w_%s_%s'%(c,q),art.pic(art.walker(i/4,c),30,34,yaw=yaw,scale=.52,pitch=.12))
    for c in('green','violet'):
        for q,yaw in(('l',-1.2),('r',1.2)):
            for i in range(4): P.add('b_%s_%s'%(c,q),art.pic(art.beast(i/4,c),36,26,yaw=yaw,scale=.7,pitch=.12))
    pl=np.asarray(art.tiles(512,240,32,16,16,3,(150,144,134),(104,100,98),.24,1,.3)); gn=noise(512,240,24,6,4); y,x=np.mgrid[0:240,0:512]
    for cx,cy,rx,ry in((90,70,64,34),(262,150,78,40),(430,76,60,34),(80,206,58,26),(440,200,60,30)):
        d=np.hypot((x-cx)/rx,(y-cy)/ry); pl=np.where((d<1.08)[...,None],np.array((196,186,166))*(.8+.3*gn)[...,None],pl); pl=np.where((d<1.)[...,None],np.array((74,146,70))*(.66+.7*gn)[...,None],pl)
    def put(im,p,X,Y):
        rgb,m=p; h,w=m.shape; X-=w//2; Y-=h; im[Y:Y+h,X:X+w]=np.where(m[...,None],rgb,im[Y:Y+h,X:X+w])
    for k,(X,Y) in enumerate([(60,74),(98,86),(126,70),(214,152),(262,176),(312,150),(400,80),(446,92),(470,72),(56,212),(100,218),(414,206),(462,214)]): put(pl,art.pic(art.tree(k),48,64,scale=.66),X,Y)
    for X in(170,350): put(pl,art.pic(art.lamp(),20,64,scale=.95),X,110)
    scene('crowd',P,[('back',pl,8)])
    # BATTLE
    P=Pack(); hud(P,'BATTLE')
    for i in range(3): P.add('foe',art.pic(moved(art.saucer(i/3.,'violet'),t=(0,0,10)),44,26,scale=.68,pitch=.5,foot=20),mid=True)
    for i in range(3): P.add('foe2',art.pic(moved(art.saucer(i/3.,'green'),t=(0,0,10)),36,22,scale=.54,pitch=.6,foot=16),mid=True)
    P.add('boss',art.pic(moved(art.saucer(0,'red'),t=(0,0,10)),126,76,scale=2.2,pitch=.45,foot=56),mid=True)
    P.add('player',art.pic(art.ship('blue',1),64,60,yaw=pi,scale=1.0,pitch=1.05,foot=30),mid=True)
    for i in range(6): P.add('boom',art.blast(i,6,40),mid=True)
    for i in range(6): P.add('big',art.blast(i,6,80),mid=True)
    y,x=np.mgrid[0:16,0:6]; d=np.hypot((x-2.5)/2.6,(y-7.5)/7.6); P.add('shot',(mix((90,220,255),(255,255,255),np.clip(1.2-d*1.5,0,1)),d<1),mid=True); P.add('foeshot',(mix((255,110,60),(255,250,190),np.clip(1.2-d*1.5,0,1)),(d<1)&(y>3)&(y<13)),mid=True)
    nb=noise(512,256,128,21,5); n2=noise(512,256,64,33,4); c=mix((16,18,44),(96,40,120),np.clip((nb-.42)*3,0,1)); c=mix(c,(40,110,150),np.clip((n2-.55)*3,0,1)*.8); r=np.random.RandomState(4)
    for i in range(420):
        X,Y=r.randint(512),r.randint(256); v=90+r.randint(160); c[Y,X]=v
        if i%14==0:
            for a,b in((0,1),(1,0),(0,-1),(-1,0)): c[(Y+a)%256,(X+b)%512]=v*.6
    scene('battle',P,[('back',c,9)])
    # music: 4 bits a step, 18900 steps a second, one voice; blocks of 18 groups with 8 units of 28 steps
    rate=18900; bars=8; blocks=60; bpm=bars*4*60/(blocks*4032/rate); w=tune.wave(tune.tune(1,bars),rate,bpm); w=np.interp(np.arange(blocks*4032)*len(w)/(blocks*4032),np.arange(len(w)),w); s=(w/abs(w).max()*24000).astype(int).tolist(); print('beats a minute %.1f'%bpm)
    F=((0,0),(60,0),(115,-52),(98,-55)); a=b=0; out=bytearray(); k=0
    for g in range(blocks*18):
        heads=[]; vals=[]
        for u in range(8):
            S=s[k:k+28]; k+=28; best=None
            for fi,(f0,f1) in enumerate(F):
                p,q=a,b; mx=0
                for v in S: mx=max(mx,abs(v-((p*f0+q*f1+32)>>6))); p,q=v,p
                sh=12
                while sh>0 and (7<<12>>sh)<mx: sh-=1
                for sh in {sh,min(12,sh+1)}:
                    p,q=a,b; e=0; o=[]
                    for v in S:
                        pr=(p*f0+q*f1+32)>>6; n=max(-8,min(7,((v-pr)*(1<<sh)+2048)>>12)); r=max(-32768,min(32767,((n<<12)>>sh)+pr)); e+=(v-r)**2; o.append(n&15); q=p; p=r
                    if best is None or e<best[0]: best=(e,fi<<4|sh,o,p,q)
            heads.append(best[1]); vals.append(best[2]); a,b=best[3],best[4]
        h=heads; out+=bytes(h[:4]+h[:4]+h[4:]+h[4:])
        for i in range(28): out+=bytes(vals[2*j][i]|vals[2*j+1][i]<<4 for j in range(4))
    parts['music']=bytes(out); H.append('#define BLOCKS %d'%blocks)
    H.append('static const signed char sn[256]={'+','.join(str(int(round(127*sin(i*pi/128)))) for i in range(256))+'};')
    d=b''
    for n,p in parts.items(): H.append('#define D_%s %d'%(n.upper(),len(d))); d+=p+b'\0'*(-len(p)&3)
    open(OUT+'/data.bin','wb').write(d); open(OUT+'/data.h','w').write('/* made by gen.py */\n'+'\n'.join(H)+'\n'); print('data',len(d))
main()
