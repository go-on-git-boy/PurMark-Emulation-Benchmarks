# cat.py : the PurMark cat and everything else that is drawn from curves, in the console's own colours. Drawn large without soft edges; pick() then takes the colour most of the small squares have
import math,numpy as np
from PIL import Image,ImageDraw
NES="7C7C7C 0000FC 0000BC 4428BC 940084 A80020 A81000 881400 503000 007800 006800 005800 004058 000000 000000 000000 BCBCBC 0078F8 0058F8 6844FC D800CC E40058 F83800 E45C10 AC7C00 00B800 00A800 00A844 008888 000000 000000 000000 F8F8F8 3CBCFC 6888FC 9878F8 F878F8 F85898 F87858 FCA044 F8B800 B8F818 58D854 58F898 00E8D8 787878 000000 000000 FCFCFC A4E4FC B8B8F8 D8B8F8 F8B8F8 F8A4C0 F0D0B0 FCE0A8 F8D878 D8F878 B8F8B8 B8F8D8 00FCFC F8D8F8 000000 000000".split()
RGB=np.array([[int(h[i:i+2],16) for i in (0,2,4)] for h in NES],dtype=np.int32)
SS=8
class Pic:
    """a picture of w by h points; its squares hold numbers of the console's colours, 255 is nothing"""
    def __init__(s,w,h,bg=255): s.w,s.h=w,h; s.im=Image.new("L",(w*SS,h*SS),bg); s.d=ImageDraw.Draw(s.im)
    def poly(s,p,c): s.d.polygon([(x*SS,y*SS) for x,y in p],fill=c)
    def oval(s,x,y,a,b,c,rot=0):
        n=max(12,int(a+b)*2); q=math.cos(rot); r=math.sin(rot); s.poly([(x+a*math.cos(i*2*math.pi/n)*q-b*math.sin(i*2*math.pi/n)*r,y+a*math.cos(i*2*math.pi/n)*r+b*math.sin(i*2*math.pi/n)*q) for i in range(n)],c)
    def line(s,p,w,c):
        s.d.line([(x*SS,y*SS) for x,y in p],fill=c,width=max(1,int(w*SS)),joint="curve")
        for x,y in p: s.d.ellipse(((x-w/2)*SS,(y-w/2)*SS,(x+w/2)*SS,(y+w/2)*SS),fill=c)
    def box(s,x,y,X,Y,c): s.d.rectangle((x*SS,y*SS,X*SS-1,Y*SS-1),fill=c)
    def small(s): return np.asarray(s.im).reshape(s.h,SS,s.w,SS).transpose(0,2,1,3).reshape(s.h,s.w,SS*SS)
def pick(a,pal,empty=None,edge=.5):
    """a: from small(). pal: the console's colours of 1, 2, 3. Gives 0 to 3 for each point. empty: colour of 0, else 0 is only where nothing was drawn"""
    h,w,n=a.shape; P=list(pal)+([] if empty is None else [empty]); M=np.zeros((256,),int); 
    for c in np.unique(a):
        if c==255: M[c]=0
        else: k=int(np.argmin([((RGB[c]-RGB[q])**2*[3,5,2]).sum() for q in P])); M[c]=k+1 if k<3 else 0
    v=M[a]; cnt=np.stack([(v==k).sum(2) for k in range(4)],2).astype(float); full=cnt[:,:,1:].sum(2)>=n*edge
    if empty is None: cnt[:,:,0]=np.where(full,-1,1e9)
    return cnt.argmax(2).astype(np.uint8)
def bez(p,n=14): 
    o=[]
    for i in range(n+1):
        q=[tuple(x) for x in p]; t=i/n
        while len(q)>1: q=[(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t) for a,b in zip(q,q[1:])]
        o.append(q[0])
    return o
def string(P,p,w0,w1,light,dark,step=None):
    """a wound string: short pieces across a line, light and dark in turn"""
    L=[0]
    for a,b in zip(p,p[1:]): L.append(L[-1]+math.hypot(b[0]-a[0],b[1]-a[1]))
    step=step or max(1.6,w0*.75); n=max(2,int(L[-1]/step)); at=0
    P.line(p,w1*1.0,dark)
    for i in range(n+1):
        d=i*L[-1]/n
        while at<len(L)-2 and L[at+1]<d: at+=1
        t=(d-L[at])/max(1e-6,L[at+1]-L[at]); x=p[at][0]+(p[at+1][0]-p[at][0])*t; y=p[at][1]+(p[at+1][1]-p[at][1])*t; ux,uy=p[at+1][0]-p[at][0],p[at+1][1]-p[at][1]; l=math.hypot(ux,uy) or 1; ux/=l; uy/=l; w=(w0+(w1-w0)*i/n)*.62
        P.poly([(x-uy*w-ux*step*.28+ux*w*.35,y+ux*w-uy*step*.28+uy*w*.35),(x-uy*w+ux*step*.28+ux*w*.35,y+ux*w+uy*step*.28+uy*w*.35),(x+uy*w+ux*step*.28-ux*w*.35,y-ux*w+uy*step*.28-uy*w*.35),(x+uy*w-ux*step*.28-ux*w*.35,y-ux*w-uy*step*.28-uy*w*.35)],light)
FUR,DARK,LIGHT,PINK,BONE,INK,GOLD,GREEN,STEEL=0x27,0x07,0x37,0x25,0x37,0x0F,0x28,0x1B,0x30
def head(P,cx,cy,s,mouth=0.,yaw=0.,roll=0.,lid=.5,look=0.,whisk=1.,fur=FUR,dark=DARK,light=None,out=INK,line=None,stripes=1,tape=0,iris=GREEN,eye=0x35,simple=0,wl=None,wd=0x00):
    """the cat. s: half the width of its head. lid: how much of the eye is covered, from above"""
    c,q=math.cos(roll),math.sin(roll); T=lambda x,y:(cx+(x*c-y*q)*s,cy+(x*q+y*c)*s); poly=lambda p,k:P.poly([T(*v) for v in p],k); ov=lambda x,y,a,b,k,r=0:P.oval(*T(x,y),a*s,b*s,k,roll+r); ln=lambda p,w,k:P.line([T(*v) for v in p],w*s,k); o=line if line is not None else max(.05,1.1/s); f=yaw*.28; light=light or fur
    for g,k in ((o,out),(0,fur)): # ears, head, cheeks
        for e in (-1,1): poly([(e*(.93+g)+f*.3,-.30),(e*(.80+g*.7)+f*.3,-1.12-g*2.2),(e*(.16-g)+f*.3,-.62-g)],k)
        ov(0,0,.98+g,.82+g,k); ov(0,.28,.86+g,.66+g,k)
    for e in (-1,1): poly([(e*.80+f*.3,-.46),(e*.755+f*.3,-.90),(e*.36+f*.3,-.62)],PINK)
    if stripes:
        for x,l in ((0,.34),(-.2,.26),(.2,.26)): ln([(x+f*.6,-.78),(x*.8+f*.8,-.78+l)],.075,dark)
        for e in (-1,1):
            for y in (.08,.30): ln([(e*.95,y),(e*.72,y+.03)],.07,dark)
    for e in (-1,1): # eyes, tired
        x=e*.43+f; y=-.12; w=.29*(1-.25*max(0,e*yaw)); 
        ov(x,y+.10,w*1.02,.25,dark); ov(x,y,w,.25,eye); ov(x+look*.1+f*.15,y+.02,.17,.20,iris); ov(x+look*.1+f*.15,y+.02,.085,.13,INK)
        if not simple: ov(x+look*.1+f*.15+.06,y+.02,.035,.04,0x30)
        if lid>0: # the upper lid is a piece of the oval, with a straight edge
            n=16; a=math.asin(max(-1,min(1,1-2*lid))); E=[(x+w*1.14*math.cos(-math.pi+a+(math.pi-2*a)*i/n),y-.02+.29*math.sin(-math.pi+a+(math.pi-2*a)*i/n)) for i in range(n+1)]; poly(E,fur); ln([E[0],E[-1]],max(.05,1/s*.8),out if s>14 else dark); 
            if s>20: ln(E[2:-2],.035,dark)
    ov(-.24+f*1.2,.34,.32,.22,light); ov(.24+f*1.2,.34,.32,.22,light)
    if mouth>0: h=.10+.42*mouth; ov(f*1.2,.42+h*.62,.34+.1*mouth,h,out); ov(f*1.2,.42+h*1.05,.24+.06*mouth,h*.5,PINK); [poly([(f*1.2+e*.26,.46+h*.05),(f*1.2+e*.12,.42+h*.02),(f*1.2+e*.19,.46+h*.5)],0x30) for e in (-1,1)]
    else: ln([(f*1.2+x,y) for x,y in ((-.42,.58),(-.33,.68),(-.2,.70),(-.08,.60),(0,.55),(.08,.60),(.2,.70),(.33,.68),(.42,.58))],max(.06,1.0/s),out)
    poly([(f*1.3-.13,.14),(f*1.3+.13,.14),(f*1.3+.05,.27),(f*1.3-.05,.27)],PINK); ov(f*1.3,.16,.13,.07,PINK)
    if whisk: # seven: four left, three right, the lowest right one gold
        for i in range(7):
            e=-1 if i<4 else 1; k=i if i<4 else i-4; y=(-.10+k*.26) if i<4 else (-.05+k*.30); w=(.05+.018*k)*whisk*(1.55 if i==6 else 1); w=max(w,1.6/s)
            string(P,[T(*v) for v in bez([(e*.40+f*1.2,.28+k*.04),(e*1.1+f*.6,.20+y*.55),(e*1.78+f*.4,.02+y*1.25)],10)],w*s*1.1,w*s*.8,GOLD if i==6 else (wl or STEEL),(0x17 if i==6 else wd))
    if tape:
        t=[(-1.12+2.24*i/12,-.62+.16*(1-(i/6-1)**2)) for i in range(13)]; ln(t,.30,out); ln(t,.24,GOLD)
        for i in range(25): x=-1.08+2.16*i/24; y=-.62+.16*(1-(x/1.12)**2); ln([(x,y-.12),(x,y-(.0 if i%4==0 else .06))],.022,out)
def show(a,cols,z=3): # a: numbers 0 to 3, cols: four colours -> picture to look at
    return Image.fromarray(RGB[np.array(cols)][a].astype("u1")).resize((a.shape[1]*z,a.shape[0]*z),Image.NEAREST)
