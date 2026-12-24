# art.py : the things in the pictures, drawn by the lines below (shared by all these benchmark games)
import math,random,numpy as np
from PIL import Image,ImageDraw
def rgb(h): return tuple(int(h[i:i+2],16) for i in (0,2,4))
def quant(im,pal):
    """picture to colour numbers; 0 where nothing is"""
    a=np.array(im.convert("RGBA")).astype(int); p=np.array(pal[1:]); d=((a[:,:,None,:3]-p[None,None])**2).sum(3).argmin(2)+1; return np.where(a[:,:,3]<128,0,d).astype(np.uint8)
# ---- things, drawn 8 times too large in a square of 64
def canvas(): im=Image.new("RGBA",(512,512)); return im,ImageDraw.Draw(im)
def sc(p): return [(x*8,y*8) for x,y in p]
def car():
    im,d=canvas(); e=lambda a,b,c,f,k:d.ellipse((a*8,b*8,c*8,f*8),fill=rgb(k)); q=lambda a,b,c,f,k,r=3:d.rounded_rectangle((a*8,b*8,c*8,f*8),r*8,fill=rgb(k))
    e(6,55,58,63,"202028"); q(7,44,18,62,"181818"); q(46,44,57,62,"181818"); d.polygon(sc([(15,30),(20,16),(44,16),(49,30)]),fill=rgb("a01020")); d.polygon(sc([(19,29),(22,19),(42,19),(45,29)]),fill=rgb("80c0f0")); d.polygon(sc([(19,29),(22,19),(30,19),(25,29)]),fill=rgb("d0f0ff"))
    q(5,28,59,53,"d02030",6); q(8,30,56,37,"ff6060",3); q(5,46,59,56,"801020",3); q(9,38,20,44,"ffe060",2); q(44,38,55,44,"ffe060",2); q(24,40,40,47,"f0f0f0",1); q(14,24,50,28,"801020",1); q(22,53,28,57,"606068",1); q(36,53,42,57,"606068",1); return im
def tree():
    im,d=canvas(); d.rectangle((28*8,40*8,36*8,63*8),fill=rgb("704020")); d.rectangle((28*8,40*8,31*8,63*8),fill=rgb("a06030"))
    for x,y,r,c in ((32,28,20,"105020"),(20,34,14,"105020"),(44,34,14,"105020"),(32,18,15,"107030"),(22,28,13,"209040"),(40,24,13,"107030"),(28,16,10,"30b050"),(20,26,7,"60d060"),(30,12,6,"60d060"),(40,20,5,"30b050")): d.ellipse(((x-r)*8,(y-r)*8,(x+r)*8,(y+r)*8),fill=rgb(c))
    return im
def ship(b):
    im,d=canvas(); f=lambda c,*p:d.polygon(sc(p),fill=rgb(c)); f("405070",(2,36),(32,24),(62,36),(56,42),(32,36),(8,42)); f("7090c0",(2,36),(32,24),(32,31),(8,40)); f("c03040",(2,36),(9,33),(11,39),(7,42)); f("c03040",(62,36),(55,33),(53,39),(57,42)); f("a0b8d8",(24,18),(32,10),(40,18),(41,44),(23,44)); f("d0e0f0",(24,18),(32,10),(32,44),(25,44)); f("204080",(27,18),(32,13),(37,18),(36,26),(28,26)); f("60c0ff",(28,18),(32,14),(32,25),(29,25)); f("c03040",(30,4),(34,4),(35,22),(29,22))
    for x in (22,36): d.ellipse((x*8,40*8,(x+7)*8,48*8),fill=rgb("ffb030")); d.ellipse(((x+2)*8,42*8,(x+5)*8,46*8),fill=rgb("ffffc0"))
    return im.rotate(b,Image.BICUBIC)
def critter(k):
    im,d=canvas(); s=math.sin(k*math.pi/2); c=math.cos(k*math.pi/2); y=abs(s)*3; e=lambda a,b,x,f,h:d.ellipse((a*8,(b-y)*8,x*8,(f-y)*8),fill=rgb(h))
    for sgn,h in ((1,"903010"),(-1,"c05018")):
        x=30+sgn*s*12; d.line(sc([(32,46-y),(x,56-y),(x+2,60-max(0,sgn*c)*6)]),fill=rgb(h),width=52); d.ellipse(((x-3)*8,(56-max(0,sgn*c)*6)*8,(x+11)*8,(63-max(0,sgn*c)*6)*8),fill=rgb("402818"))
    e(12,8,52,54,"e07020"); e(15,10,46,42,"ff9830"); e(20,28,50,53,"ffd890"); e(30,14,44,32,"ffffff"); e(42,15,54,31,"ffffff"); e(37,19,44,30,"181828"); e(48,20,54,29,"181828"); e(44,32,56,40,"c03030"); d.polygon(sc([(18,14-y),(14,2-y),(28,9-y)]),fill=rgb("e07020")); d.polygon(sc([(38,9-y),(48,1-y),(48,14-y)]),fill=rgb("e07020")); d.line(sc([(16,34-y),(8-s*5,42-y+s*4)]),fill=rgb("c05018"),width=44); return im
def robot(hit):
    im,d=canvas(); q=lambda a,b,c,f,k,r=2:d.rounded_rectangle((a*8,b*8,c*8,f*8),r*8,fill=rgb(k)); q(18,46,28,62,"404858"); q(36,46,46,62,"404858"); q(14,57,29,63,"282c38"); q(35,57,50,63,"282c38"); q(4,24,14,48,"586478"); q(50,24,60,48,"586478"); q(12,20,52,50,"788498",5); q(16,22,34,46,"a8b4c4",4); q(20,28,44,42,"303848"); q(24,31,40,39,"ff4030" if not hit else "ffffff"); q(20,4,44,20,"8894a8",4); q(23,8,41,14,"101018"); q(25,9,31,13,"ffd040"); q(33,9,39,13,"ffd040"); d.line(sc([(32,4),(32,0)]),fill=rgb("c0c8d8"),width=16)
    return Image.blend(im,Image.composite(Image.new("RGBA",im.size,(255,255,255,255)),Image.new("RGBA",im.size),im.split()[3]),.55) if hit else im
def crystal(k):
    im,d=canvas(); w=(26,17,5,17)[k]; f=lambda c,*p:d.polygon(sc(p),fill=rgb(c)); f("20a0c0",(32,2),(32+w,22),(32,62),(32-w,22)); f("80f0ff",(32,2),(32-w,22),(32,62)); f("ffffff",(32,2),(32-w*.4,22),(32+w*.4,22)); return im
CAR=[rgb(x) for x in "000000 181818 202028 a01020 80c0f0 d0f0ff d02030 ff6060 801020 ffe060 f0f0f0 606068 e04848 b01828 ff9090 501018".split()]
TREE=[rgb(x) for x in "000000 704020 a06030 105020 107030 209040 30b050 60d060 18682c 28a048 48c058 0c4018 583018 184828 80e878 206038".split()]
SHIP=[rgb(x) for x in "000000 405070 7090c0 c03040 a0b8d8 d0e0f0 204080 60c0ff ffb030 ffffc0 586888 8098c0 902030 ffffff b8cce4 303c58".split()]
CRIT=[rgb(x) for x in "000000 903010 c05018 402818 e07020 ff9830 ffd890 ffffff 181828 c03030 f0b060 ffc070 803018 b0a0a0 ffb850 e08848".split()]
ROBO=[rgb(x) for x in "000000 404858 282c38 586478 788498 a8b4c4 303848 ff4030 8894a8 101018 ffd040 c0c8d8 ffffff d0d8e0 e8ecf4 b0b8c8".split()]
CRYS=[rgb(x) for x in "000000 20a0c0 80f0ff ffffff 50c8e0 c0f8ff 108098 40b8d0 a0f4ff 60d8f0 fff0a0 ffc040 ff8020 e0ffff 0c6078 ff4020".split()]
def small(im,n,box): # n large, standing on the middle of the lower edge of a square of box
    a=im.resize((n,n),Image.BOX if n<64 else Image.LANCZOS); o=Image.new("RGBA",(box,box)); o.paste(a,((box-n)//2,box-n)); return o
def hue(pal,f): return [f(c) for c in pal]
def swap(a,b,c): return lambda p:(p[a],p[b],p[c])
def picture(f):
    y,x=np.mgrid[0:240,0:256].astype(float); st=np.random.default_rng(7); im=np.zeros((240,256,3)); neb=np.sin(x/37+np.sin(y/29)*1.5)+np.sin(y/41-x/53+1); neb2=np.sin(x/23-y/31+2)+np.sin(y/19+np.sin(x/47)*2)
    im[...,0]=26+24*np.clip(neb,0,2); im[...,1]=18+14*np.clip(neb2,0,2); im[...,2]=52+34*np.clip(neb+neb2*.4,0,2)
    for i in range(70): sx,sy,sb=st.integers(0,256),st.integers(0,240),st.integers(90,255); im[sy,(sx+f*(1+i%2)*8)%256]=sb*(.7+.3*math.sin(f*math.pi/8*(1+i%3)+i))
    cx,cy,r=138,104,78; dx=(x-cx)/r; dy=(y-cy)/r; d2=dx*dx+dy*dy; ins=d2<1; z=np.sqrt(np.clip(1-d2,0,1)); tl=.4; Y=dy*math.cos(tl)-z*math.sin(tl); Z=dy*math.sin(tl)+z*math.cos(tl); lo=np.arctan2(dx,Z)+f*2*math.pi/16/4; la=np.arcsin(np.clip(Y,-1,1))
    h=np.sin(lo*4+np.sin(la*5)*1.3)+np.sin(la*7+np.sin(lo*8)*.8)+.6*np.sin(lo*12+la*9)+.35*np.sin(lo*20-la*17); land=h>.35; cl=np.sin(lo*8+la*3+np.sin(la*11))+np.sin(la*13+np.sin(lo*4)*2)>1.05
    L=np.clip(-.5*dx-.45*dy+.74*z,0.04,1)[...,None]; col=np.where(land[...,None],np.stack([70+50*h,130+20*h,60+0*h],-1),np.stack([30+0*h,80+20*h,170+20*h],-1)); col=np.where(cl[...,None],[235,240,245],col); im=np.where(ins[...,None],col*L*1.15,im)
    rim=np.exp(-((np.sqrt(d2)-1)*12)**2)[...,None]*np.clip(-.5*dx-.45*dy+.5,0,1)[...,None]; im=im+rim*np.array([60,120,200])
    q=np.hypot((x-cx)*.96+(y-cy)*.28,((y-cy)*.96-(x-cx)*.28)*4.6)/r; ring=(q>1.3)&(q<1.75)&~(ins&(((y-cy)*.96-(x-cx)*.28)<0)); band=(170+50*np.sin(q*60))[...,None]*np.array([1,.85,.62]); im=np.where(ring[...,None],im*.35+band*.65,im)
    return Image.fromarray(np.clip(im,0,255).astype(np.uint8))
