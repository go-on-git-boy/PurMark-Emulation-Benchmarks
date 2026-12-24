# gen.py DIR : makes everything the app needs besides its program: pictures, letters, tune, tables. All drawn by the lines below. Needs python3 with Pillow
import math,random,sys,os,struct,wave
from PIL import Image,ImageDraw,ImageFilter
O=sys.argv[1]; [os.makedirs(f"{O}/{d}",exist_ok=True) for d in ("images","sound","source")]; R=random.Random(9); S=4
def save(im,n): im.save(f"{O}/images/{n}.png")
def new(w,h): im=Image.new("RGBA",(w*S,h*S)); d=ImageDraw.Draw(im); k=lambda q:[v*S for v in q]; return im,(lambda c,*q:d.rectangle(k(q),fill=c)),(lambda c,*q:d.ellipse(k(q),fill=c)),(lambda c,*q:d.polygon([(a*S,b*S) for a,b in q],fill=c))
def small(im): return im.resize((im.width//S,im.height//S),Image.LANCZOS)
def fade(w,h,cols):   # colours from the top to the bottom
    im=Image.new("RGB",(w,h)); p=im.load(); n=len(cols)-1
    for y in range(h):
        t=y/(h-1)*n; i=min(n-1,int(t)); f=t-i; c=tuple(round(a+(b-a)*f) for a,b in zip(cols[i],cols[i+1]))
        for x in range(w): p[x,y]=c
    return im
for n,c in (("sky0",[(18,40,110),(70,130,210),(180,215,240)]),("sky1",[(60,130,220),(140,195,245),(225,240,250)]),("sky2",[(40,20,80),(150,50,110),(250,150,90)]),("sky3",[(14,14,22),(40,38,52),(24,22,30)]),("floor3",[(30,26,24),(92,78,62)])): save(fade(16,360 if "3" in n else 720,c),n)
# three rows of hills, 1280 wide, the left end fits the right one
def hills(n,h,c,c2,seed):
    r=random.Random(seed); w=[(r.randint(1,9),r.random()*6.28,r.random()) for _ in range(7)]; t=sum(v for *_,v in w); im=Image.new("RGBA",(1280,h)); p=im.load()
    for x in range(1280):
        y=h*.42-h*.36*sum(v*math.sin(f*x*2*math.pi/1280+a) for f,a,v in w)/t; 
        for q in range(max(0,int(y)),h): f=min(1,(q-y)/(h*.6)); p[x,q]=tuple(round(a+(b-a)*f) for a,b in zip(c,c2))+(255,)
    save(im,n)
hills("hill0",260,(110,130,175),(150,175,205),3); hills("hill1",240,(60,95,120),(80,125,130),5); hills("hill2",200,(40,90,50),(24,60,36),8); hills("hill3",170,(70,40,90),(40,20,60),11)
# a ship from above, nose up, three colours
for i,(c,l) in enumerate((((205,50,45),(255,130,90)),((50,95,205),(130,185,255)),((225,180,40),(255,235,140)))):
    im,r,e,p=new(96,96); p(c,(48,4),(62,50),(94,74),(60,72),(48,90),(36,72),(2,74),(34,50)); p(l,(48,4),(48,90),(36,72),(2,74),(34,50)); e((25,30,50),40,30,56,56); e((150,210,250),43,33,52,46); p((240,240,240),(48,64),(54,84),(42,84)); save(small(im),f"ship{i}")
im,r,e,p=new(256,120)
for x,y,q in ((60,76,40),(104,52,48),(154,56,44),(200,78,38),(130,84,34)): e((255,255,255,215),x-q,y-q*.72,x+q,y+q*.72)
save(small(im).filter(ImageFilter.GaussianBlur(3)),"cloud")
im=Image.new("RGBA",(64,64)); q=im.load()
for y in range(64):
    for x in range(64): v=max(0,1-math.hypot(x-31.5,y-31.5)/31.5); q[x,y]=(255,round(150+105*v),round(60+180*v),round(255*v**1.4))
save(im,"spark")
im=Image.new("RGBA",(64,256)); q=im.load()   # a lamp's light
for y in range(256):
    for x in range(64):
        w=4+27*y/255; v=max(0,1-abs(x-31.5)/w); q[x,y]=(255,240,190,round(150*v*(1-y/300)))
save(im,"light")
def car(c,l):
    im,r,e,p=new(128,96); K=(20,20,24); r(K,8,64,34,95); r(K,94,64,120,95); p(c,(22,44),(38,8),(90,8),(106,44)); p((60,80,110),(32,42),(44,14),(84,14),(96,42)); p((150,195,230),(34,40),(44,16),(58,16),(50,40)); r(c,4,42,124,82); r(l,4,42,124,50); r((255,225,90),10,54,32,66); r((255,225,90),96,54,118,66); r(K,44,54,84,68); r((240,240,240),50,72,78,80); r((170,170,180),2,80,126,86); return small(im)
for i,(c,l) in enumerate((((205,40,40),(250,110,90)),((40,90,205),(110,165,250)),((235,175,40),(255,220,120)),((60,160,80),(130,215,140)))): save(car(c,l),f"car{i}")
im,r,e,p=new(160,200); r((110,72,42),70,110,90,199)
for x,y,q in ((80,56,52),(42,92,42),(118,92,42),(80,104,46)): e((24,96,44),x-q,y-q,x+q,y+q)
for x,y,q in ((66,42,28),(32,80,20),(108,78,22),(74,92,20)): e((70,160,70),x-q,y-q,x+q,y+q)
save(small(im),"tree")
im,r,e,p=new(60,120); r((120,120,130),26,30,34,119); r((235,235,240),2,2,58,40); r((200,40,40),6,6,54,36); r((255,255,255),12,16,48,26); save(small(im),"sign")
# people: 6 colours across, 4 steps down, 64 by 88 each
A=Image.new("RGBA",(384,352))
for j,(c,t) in enumerate((((210,50,50),(60,80,170)),((50,120,210),(50,50,60)),((60,170,80),(110,70,40)),((240,190,50),(120,40,120)),((170,70,190),(40,90,90)),((240,240,240),(170,60,50)))):
    for s in range(4):
        im,r,e,p=new(64,88); a=(0,10,0,-10)[s]; b=(0,-3,0,-3)[s]; K=(30,28,34); W=(245,205,165)
        p(t,(20,52+b),(32,52+b),(30+a,84),(20+a,84)); p(t,(32,52+b),(44,52+b),(44-a,84),(34-a,84)); r(K,18+a,82,31+a,87); r(K,33-a,82,46-a,87); r(c,17,28+b,47,56+b); up=s in(1,3)
        p(c,(17,28+b),(17,40+b),(3,(16 if up and s==1 else 50)+b),(9,(12 if up and s==1 else 52)+b)); p(c,(47,28+b),(47,40+b),(61,(16 if up and s==3 else 50)+b),(55,(12 if up and s==3 else 52)+b))
        e(W,19,3+b,45,29+b); e(K,18,0+b,46,15+b); r(W,22,11+b,42,17+b); e(K,25,14+b,29,19+b); e(K,35,14+b,39,19+b); A.paste(small(im),(j*64,s*88))
save(A,"people")
im=Image.new("RGB",(128,128)); d=ImageDraw.Draw(im); d.rectangle((0,0,127,127),fill=(96,66,48))
for y in range(0,128,32):
    for x in range(-32,128,64): g=R.randint(-10,14); q=x+(y//32%2)*32; d.rectangle((q+2,y+2,q+61,y+29),fill=(150+g,104+g,72+g)); d.line((q+2,y+2,q+61,y+2),fill=(185,140,100))
save(im,"ground")
im=Image.new("RGB",(128,24)); d=ImageDraw.Draw(im); d.rectangle((0,0,127,23),fill=(92,64,46)); d.rectangle((0,0,127,8),fill=(92,190,80)); [d.polygon(((x,8),(x+8,8),(x+4,14)),fill=(92,190,80)) for x in range(0,128,8)]; save(im,"plank")
# walls: three kinds, and the same darker for the other direction
def wall(k):
    im=Image.new("RGB",(64,64)); d=ImageDraw.Draw(im); b=((150,66,52),(70,98,150),(76,128,76))[k]; m=tuple(v//2 for v in b); d.rectangle((0,0,63,63),fill=m)
    if k==0:
        for y in range(0,64,8):
            for x in range(-8,64,16): g=R.randint(-14,14); q=x+(y//8%2)*8; d.rectangle((q+1,y+1,q+14,y+6),fill=tuple(v+g for v in b))
    elif k==1:
        for y in (0,32):
            for x in (0,32): d.rectangle((x+1,y+1,x+30,y+30),fill=b); d.line((x+1,y+1,x+30,y+1),fill=(140,170,220)); d.line((x+1,y+1,x+1,y+30),fill=(140,170,220)); d.ellipse((x+4,y+4,x+7,y+7),fill=m); d.ellipse((x+24,y+24,x+27,y+27),fill=m)
    else:
        for x in range(0,64,16): g=R.randint(-10,10); d.rectangle((x+1,0,x+14,63),fill=tuple(v+g for v in b)); d.line((x+3,0,x+3,63),fill=(130,190,130))
        d.rectangle((0,28,63,35),fill=(200,180,60))
    return im
for k in range(3): w=wall(k); save(w,f"wall{k}"); save(w.point(lambda v:v*6//10),f"wall{k+3}")
im,r,e,p=new(96,144); G=(150,155,170); D=(80,84,98); r(D,46,0,50,14); e((250,60,50),43,0,53,9); r(G,28,12,68,44); r((255,220,60),34,22,45,32); r((255,220,60),51,22,62,32); r((30,30,36),36,37,60,41); r(D,14,48,82,102); r(G,20,52,76,98); r((40,40,48),32,60,64,84); e((230,60,50),41,64,55,80); r(G,2,50,12,96); r(G,84,50,94,96); r(D,0,94,14,106); r(D,82,94,96,106); r(G,26,102,42,136); r(G,54,102,70,136); r((40,40,48),20,134,44,143); r((40,40,48),52,134,76,143); save(small(im),"robot")
# letters: 64 signs, 16 a row, 24 by 32 each
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"letters.py")).read().split("def rows")[0]; exec(src)
im=Image.new("RGBA",(16*24,4*32)); d=ImageDraw.Draw(im)
for i in range(64):
    for y,h in enumerate(L[chr(32+i)].split()):
        for x in range(5):
            if int(h,16)>>(4-x)&1: d.rectangle((i%16*24+2+x*4,i//16*32+2+y*4,i%16*24+2+x*4+3,i//16*32+2+y*4+3),fill=(255,255,255,255))
save(im,"letters")
for i,c in enumerate(((255,215,80),(140,205,255),(120,225,120),(255,120,90))): q=Image.new("RGBA",im.size,c+(0,)); q.paste(c+(255,),(0,0),im.split()[3]); save(q,f"letters{i+1}")
# the picture in the menu and at the start
def cover(w,h):
    im=fade(w,h,[(18,40,110),(70,130,210),(250,150,90)]).convert("RGBA"); f=lambda n:Image.open(f"{O}/images/{n}.png").convert("RGBA")
    a=f("hill2").resize((w,h//3)); im.alpha_composite(a,(0,h-h//3)); s=f("ship0").rotate(-60,expand=True,resample=Image.BICUBIC); q=h*5//9; s=s.resize((q,q)); im.alpha_composite(s,(w//2-q//2,h//10)); return im.convert("RGB")
save(cover(290,218),"icon_hd"); save(cover(540,405),"icon_fhd"); save(cover(1280,720),"splash_hd")
# the tune, 10 seconds, 22050 a second
NOTES=[0,7,12,7,15,12,7,3,-4,3,8,3,12,8,3,0,-2,5,10,5,14,10,5,2,-5,2,7,2,11,7,2,-1]; BASS=[0,0,-4,-4,-2,-2,-5,-5]; F=22050; N=F*10; b=[0.0]*N; q=.125
def tone(t,l,n,v,k):
    f=220*2**(n/12); a=int(t*F)
    for i in range(int(l*F)):
        if a+i>=N: break
        x=(i*f/F)%1; w=(1 if x<.5 else -1) if k==0 else 4*abs(x-.5)-1; b[a+i]+=v*w*min(1,i/90)*max(0,1-i/(l*F))
for i in range(80): n=i%32; tone(i*q,.22,NOTES[n]+12,.16,0); tone(i*q+q*1.5,.18,NOTES[n]+12,.06,0); tone(i*q,.12,BASS[n//4]-12,.34,1)
for i in range(0,80,2):
    a=int(i*q*F); m=i%4==2
    for j in range(int(F*(.09 if m else .11))): 
        if a+j<N: b[a+j]+=(R.random()*2-1)*.2*math.exp(-j/500) if m else .5*math.sin(2*math.pi*(110*math.exp(-j/900)+40)*j/F)*math.exp(-j/900)
m=max(map(abs,b)); w=wave.open(f"{O}/sound/tune.wav","wb"); w.setparams((1,2,F,0,"NONE","")); w.writeframes(b"".join(struct.pack("<h",int(v/m*24000)) for v in b)); w.close()
# tables for the program
MZ=["1111111111111111","1000000100000001","1000000100000001","1000200000020001","1000000100000001","1110111110111011","1000000300000001","1000000300000001","1003000000030001","1000000300000001","1000000300000001","1110111110111011","1000000200000001","1000000000000001","1000000200000001","1111111111111111"]
t=["' made by gen.py","function Sines() as object",'    return ['+",".join(str(round(256*math.sin(i*math.pi/128))) for i in range(256))+"]","end function","function Maze() as object","    return ["+",".join(c for r in MZ for c in r)+"]","end function"]
open(f"{O}/source/tables.brs","w").write("\n".join(t)+"\n")
