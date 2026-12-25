# ramp.py : the Master System's 64 colours, chosen by hand for each kind of surface. A colour of the Dreamcast picture gets its row by hue and strength and its place in the row by brightness
import numpy as np
#            up to this brightness : colour (red, green, blue, 0 to 3 each)
ROWS=dict(
 grey  =[(.11,'000'),(.46,'111'),(.76,'222'),(9,'333')],
 purple=[(.10,'000'),(.34,'101'),(.54,'201'),(.70,'211'),(.90,'311'),(9,'322')],
 pink  =[(.13,'000'),(.30,'100'),(.42,'201'),(.70,'211'),(.80,'311'),(9,'322')],
 red   =[(.13,'000'),(.46,'100'),(.72,'200'),(9,'300')],
 orange=[(.13,'000'),(.27,'100'),(.66,'210'),(.86,'310'),(9,'320')],
 cream =[(.17,'000'),(.34,'100'),(.50,'211'),(.80,'321'),(9,'332')],
 gold  =[(.15,'000'),(.30,'100'),(.60,'210'),(.90,'320'),(9,'331')],
 green =[(.16,'000'),(.42,'010'),(9,'021')],
 blue  =[(.16,'000'),(.50,'101'),(.80,'212'),(9,'323')])
def tame(o): return np.round((o*.80+o.mean(-1,keepdims=True)*.15)*15)/15 # Game Gear, 4096 colours: a little softer, nearer to the Dreamcast
def console(v,dark=.11,neutral=.29,soft=True,**rows): # rows: other rows for one scene # ...,h,w,3 -> the same with the console's colours
    v=np.clip(v,0,1); mx,mn=v.max(-1),v.min(-1); d=np.maximum(mx-mn,1e-5); sat=(mx-mn)/np.maximum(mx,1e-3); r,g,b=v[...,0],v[...,1],v[...,2]
    hue=np.where(mx==r,((g-b)/d)%6,np.where(mx==g,(b-r)/d+2,(r-g)/d+4))*60
    k=np.zeros(v.shape[:-1],np.uint8); N=list(ROWS); I=lambda n: N.index(n)
    def put(m,n): k[m]=I(n)
    put((hue>=265)&(hue<336),'purple'); m=(hue>=336)|(hue<13); put(m,'pink'); put(m&(sat>.74),'red'); m=(hue>=13)&(hue<37); put(m,'orange'); put(m&(sat<.52),'cream'); m=(hue>=37)&(hue<72); put(m,'gold'); put(m&(sat<.5),'cream'); put((hue>=72)&(hue<195),'green'); put((hue>=195)&(hue<265),'blue'); put((sat<neutral)&~((hue>=72)&(hue<195)&(sat>=.29)),'grey'); put((mx<.40)&(sat<.58)&((hue>200)|(hue<15)),'grey')
    # soft steps where the picture is the same to the left and right: the sky
    flat=np.zeros(mx.shape,bool); q=(v*255).astype(np.uint32); q=(q[...,0]<<16|q[...,1]<<8|q[...,2]).reshape(-1,v.shape[-2]); f=flat.reshape(-1,v.shape[-2])
    for n in range(len(q) if soft else 0):
        a,c=np.unique(q[n],return_counts=True)
        if c.max()>v.shape[-2]*.3: f[n]=q[n]==a[c.argmax()]
    y,x=np.indices(v.shape[-3:-1]); mx=mx*np.where(flat,1+((x+y)%2-.5)*.13,1); o=np.zeros_like(v)
    for n,R in dict(ROWS,**rows).items():
        q=k==I(n); lo=-1
        if n=='grey': R=[(dark,'000')]+R[1:]
        for t,s in R: o[q&(mx>lo)&(mx<=t)]=[int(a)/3 for a in s]; lo=t
    return o
if __name__=='__main__':
    import sys; from dcart import cap; from PIL import Image; from bg import grade
    im=[]
    for a in sys.argv[1:]:
        s,t=map(int,a.split(',')); p=cap(s,t,t,1,256,192,TCAM=5,NOBITS=1,NOMIST=1,NOSMOKE=1,RAYT=4,LIDS=0)[0][...,:3]; im.append(np.concatenate([p,console(grade(p,1.05,.95,1.1))]))
    a=np.concatenate(im,1); Image.fromarray((a*255).astype('u1')).resize((a.shape[1]*2,a.shape[0]*2),0).save('/tmp/m.png')
