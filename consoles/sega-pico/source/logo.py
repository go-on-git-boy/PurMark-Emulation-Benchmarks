# logo.py : the name PurMark, drawn from strokes (our own letters). picture(h): RGBA, h points high and 4 times as wide. The peaks of the M are cat ears
import math
from PIL import Image,ImageDraw,ImageFilter,ImageChops
def arc(cx,cy,rx,ry,a,b,n=48): return [(cx+rx*math.cos(math.radians(a+(b-a)*i/n)),cy+ry*math.sin(math.radians(a+(b-a)*i/n))) for i in range(n+1)]
LETTERS=[(.80,[[(0,1),(0,.04)],[(0,.04)]+arc(.27,.31,.27,.27,-90,90)+[(0,.58)]]),
 (.70,[[(0,.42)]+arc(.22,.78,.22,.22,180,0)+[(.44,.42),(.44,1)]]),
 (.52,[[(0,.42),(0,1)],[(0,.68)]+arc(.24,.68,.24,.24,180,280)]),
 (1.12,[[(0,1),(.02,.06),(.42,.66),(.82,.06),(.84,1)]]),
 (.74,[arc(.23,.72,.23,.27,0,360),[(.46,.42),(.46,1)]]),
 (.52,[[(0,.42),(0,1)],[(0,.68)]+arc(.24,.68,.24,.24,180,280)]),
 (.60,[[(0,.0),(0,1)],[(.42,.44),(.02,.76)],[(.14,.68),(.44,1)]])]
def grow(m,r): # many small steps give the same as one large one, much faster
    while r>0: k=min(r,2); m=m.filter(ImageFilter.MaxFilter(2*k+1)); r-=k
    return m
def masks(h,ss=4,smooth=False):
    H=h*ss; W=H*4; u=H*.66; x0=(W-u*(sum(a for a,_ in LETTERS)-.12))/2+u*.02; y0=H*.21; m=Image.new('L',(W,H)); d=ImageDraw.Draw(m); e=Image.new('L',(W,H)); q=ImageDraw.Draw(e); w=u*.2; x=x0+w/2
    for k,(a,S) in enumerate(LETTERS):
        for s in S:
            P=[(x+p[0]*u,y0+p[1]*u) for p in s]; d.line(P,fill=255,width=int(w),joint='curve')
            for p in P: d.ellipse((p[0]-w/2,p[1]-w/2,p[0]+w/2,p[1]+w/2),fill=255)
        if k==3:
            for s,cx in ((1,.02),(-1,.82)):
                T=lambda pts:[(x+(cx+s*a_)*u,y0+b_*u) for a_,b_ in pts]; d.polygon(T([(-.12,.36),(-.10,-.30),(.30,.20),(.16,.36)]),fill=255); q.polygon(T([(-.045,.16),(-.055,-.17),(.17,.13)]),fill=255)
        x+=a*u
    if smooth: m=m.filter(ImageFilter.GaussianBlur(H*.016)).point(lambda v:min(255,max(0,(v-112)*8)))
    f=lambda i:i.resize((h*4,h),Image.LANCZOS); o=grow(m,int(H*.045)//2); return f(m),f(e),f(o)
def picture(h,smooth=False): # smooth: for large pictures, rounds the corners where the strokes meet
    m,e,o=masks(h,smooth=smooth); g=Image.new('RGB',(4*h,h)); d=ImageDraw.Draw(g)
    for y in range(h): t=min(1,max(0,(y/h-.1)/.8)); k=(1,.93,.62) if t<.12 else (1,.82,.25) if t<.5 else (.93,.62,.2) if t<.56 else (1,.75-.35*(t-.56)/.44,.25-.1*t); d.line((0,y,4*h,y),fill=tuple(int(v*255) for v in k))
    r=Image.new('RGBA',(4*h,h),(26,10,18,0)); r.paste((26,10,18,255),mask=o); r.paste(g,mask=m); r.paste((224,112,140,255),mask=e); r.putalpha(o); return r
if __name__=='__main__':
    import sys; picture(int(sys.argv[2])).save(sys.argv[1])
