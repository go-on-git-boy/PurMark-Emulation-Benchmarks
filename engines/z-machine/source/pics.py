# pics.py FOLDER : the pictures of the Glulx game as p1.png, p2.png ... all drawn here and in art.py
import sys,math,random,art
from PIL import Image,ImageDraw,ImageFilter
rgb=art.rgb
def things():
    o=[]; f=lambda n,im,sizes:o.append((n,[art.small(im,s) for s in sizes]))
    f("P_FOE",art.foe(),(128,48,32,20)); f("P_UFO",art.ufo(),(128,48,32,20)); o.append(("P_SHIP",[art.small(art.ship(b),80) for b in (24,12,0,-12,-24)]))
    f("P_TREE",art.tree(),(160,96,48,24)); f("P_CAR",art.car(),(128,64,48,24)); f("P_OWN",blue(art.car()),(140,)); o.append(("P_CRIT",[art.small(art.critter(k),36) for k in range(4)]))
    o.append(("P_CRYS",[art.small(art.crystal(k),20) for k in range(4)])); f("P_BOT",art.robot(),(256,128,64,32)); return o
def blue(im): r,g,b,a=im.split(); return Image.merge("RGBA",(b,g,r,a))
def backs():
    W=640; R=random.Random(4)
    def new(h,c=None): im=Image.new("RGBA",(W,h),c or (0,0,0,0)); return im,ImageDraw.Draw(im)
    def ramp(h,a,b): im,d=new(h); a,b=rgb(a),rgb(b); [d.line((0,y,W,y),fill=tuple(int(p+(q-p)*y/h) for p,q in zip(a,b))) for y in range(h)]; return im,d
    def cloud(d,x,y,s,c,e):
        for col,dy in ((e,s//4),(c,0)):
            for k in (-2,2,-1,1,0):
                q=s-abs(k)*s//5
                for o in (-W,0,W): d.ellipse((x+k*s+o-q,y+abs(k)*s//4-q*2//3+dy,x+k*s+o+q,y+abs(k)*s//4+q*2//3+dy),fill=rgb(c if col==c else e))
    def hills(d,h,base,amp,c,seed,k=(1,2,3,5),light=None):
        r=random.Random(seed); ph=[r.random()*6.28 for _ in k]; H=[base-amp*(1+.5*sum(math.sin(x*f*math.tau/W+p)/f**.7 for f,p in zip(k,ph))) for x in range(W+1)]
        for x in range(W):
            d.line((x,H[x],x,h),fill=rgb(c))
            if light: d.line((x,H[x],x,H[x]+4+(3 if H[x+1]<H[x] else 0)),fill=rgb(light))
    o=[]
    im,d=ramp(170,"3058c0","b8d8ff")
    for i in range(9): y=R.randrange(18,120); cloud(d,i*71+R.randrange(30),y,12+y//7,"ffffff","c0d8f0")
    o.append(("P_SKY",[im]))
    im,d=new(66); hills(d,66,60,18,"8090b8",3,light="a0b0d0"); hills(d,66,66,12,"5070a0",4,(2,3,7),"6888b8"); o.append(("P_HILLS",[im]))
    im,d=ramp(160,"c05060","ffd890")
    for i in range(8): y=R.randrange(14,90); cloud(d,i*80+R.randrange(30),y,10+y//8,"ffd0a0","e08870")
    o.append(("P_DUSK",[im])); im=Image.new("RGBA",(160,160)); d=ImageDraw.Draw(im); d.ellipse((4,4,156,156),fill=rgb("ffe8a0")); d.ellipse((16,16,144,144),fill=rgb("fff8d8")); o.append(("P_SUN",[im.resize((80,80),Image.LANCZOS)]))
    im,d=new(62); hills(d,62,56,22,"a06078",8,light="b87888"); hills(d,62,62,14,"784860",9,(3,4,7),"906078"); o.append(("P_RIDGE",[im]))
    im,d=ramp(250,"101838","3050a0")
    for i in range(150): x,y=R.randrange(W),R.randrange(190); d.ellipse((x,y,x+i%3,y+i%3),fill=rgb("ffffff" if i%4 else "ffe0a0"))
    d.ellipse((90,30,150,90),fill=rgb("f0f0d8")); d.ellipse((104,44,118,58),fill=rgb("d8d8c0")); d.ellipse((124,62,134,72),fill=rgb("d8d8c0")); o.append(("P_NIGHT",[im]))
    im,d=new(130); hills(d,130,96,42,"304878",11,light="486098"); o.append(("P_RANGE",[im]))
    im,d=new(190)
    for x,w,c in [(i*32,26,"184830") for i in range(20)]+[(i*40+14,30,"206040") for i in range(16)]:
        h=R.randrange(50,90); y=90 if w==26 else 110
        for k in range(3):
            for p in (-W,0,W): d.polygon([(x+p-w+k*7,y-k*h//4),(x+p,y-k*h//4-h//2),(x+p+w-k*7,y-k*h//4)],fill=rgb(c))
    d.rectangle((0,88,W,190),fill=rgb("206040"))
    for i in range(420): x,y,s=R.randrange(W),R.randrange(92,186),R.randrange(3,8); d.polygon([(x-s,y),(x,y-s*2),(x+s,y)],fill=rgb(R.choice(("286848","307850","184830")))); i%6==0 and d.ellipse((x-2,y-2,x+2,y+2),fill=rgb(R.choice(("ff80a0","ffe060","f0f0ff"))))
    o.append(("P_WOOD",[im]))
    im=Image.new("RGBA",(32,20),rgb("986438")); d=ImageDraw.Draw(im); d.rectangle((0,0,31,5),fill=rgb("50a860")); d.line((0,0,31,0),fill=rgb("80d080")); d.line((0,6,31,6),fill=rgb("c08850")); d.line((0,13,31,13),fill=rgb("704828")); d.line((8,7,8,13),fill=rgb("704828")); d.line((24,14,24,19),fill=rgb("704828")); d.line((0,19,31,19),fill=rgb("583820")); o.append(("P_FLOOR",[im]))
    return o
A=None
def every():
    global A
    if A is None: A=backs()+things()
    return A
def names():
    n=1; D={}
    for k,v in every(): D[k]=n; n+=len(v)
    return D
if __name__=="__main__":
    n=1
    for k,v in every():
        for im in v: im.save(f"{sys.argv[1]}/p{n}.png"); n+=1
