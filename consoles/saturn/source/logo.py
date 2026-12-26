# logo.py : the name PurMark as on the Dreamcast's title page: block letters, gold above and orange below, the M with the ears of a cat. picture(): numbers of 16 colours, 130 points wide
import re,numpy as np
from PIL import Image,ImageDraw
G={'P': (0, 0, 31, 51, 51, 31, 3, 3, 3, 0, 0, 0), 'u': (0, 0, 0, 0, 51, 51, 51, 51, 62, 0, 0, 0), 'r': (0, 0, 0, 0, 31, 7, 3, 3, 3, 0, 0, 0), 'M': (0, 0, 17, 27, 21, 21, 17, 17, 17, 0, 0, 0), 'a': (0, 0, 0, 0, 14, 16, 30, 17, 30, 0, 0, 0), 'k': (0, 0, 1, 1, 9, 5, 3, 5, 9, 0, 0, 0)}
def picture():
    S=5.4; O=4; W,H=int(49*S*O/2)+16,int(17*S*O/2); m=Image.new('L',(W,H)); d=ImageDraw.Draw(m); f=S*O/2; y0=4*f
    for i,ch in enumerate("PurMark"):
        for fat in range(2):
            if fat and ch in "Pur": continue
            for y,r in enumerate(G[ch]):
                for x in range(8):
                    if r>>x&1: a=(i*7+x+fat*.8)*f; d.rectangle((a,y0+y*f,a+f-1,y0+y*f+f-1),fill=255)
    e=Image.new('L',(W,H)); de=ImageDraw.Draw(m); dp=ImageDraw.Draw(e)
    for k in range(2):
        for inn in range(2): a=(21+(3.6 if k else -.2)+inn*.55)*f; w=(1.7 if inn else 2.8)*f; h=(1.7 if inn else 2.9)*f; Y=y0+2.5*f; (dp if inn else de).polygon([(a,Y),(a+w*(.75 if k else .25),Y-h),(a+w,Y)],fill=255)
    f_=lambda i:np.asarray(i.resize((W//O,H//O),Image.LANCZOS)).astype(int); A,B=f_(m),f_(e); h,w=A.shape; o=np.zeros((h+2,w+2),int); o[2:,2:][A>100]=1; t=np.clip((np.arange(h)-y0/O)/(h-y0/O)*1.25,0,.999)[:,None]*np.ones((1,w)); v=np.where(B>110,14,np.where(A>150,2+(t*12).astype(int),np.where(A>90,1,0))); q=o[:h,:w]; q[v>0]=v[v>0]; return q[:,:128]
def PAL(c): return [0,c((.12,.03,.06))]+[c((1,(216+(106-216)*i/11)/255,(80+(24-80)*i/11)/255)) for i in range(12)]+[c((.88,.44,.55))]*2
