# conv.py : turns layers of the Dreamcast master (master/*.raw, 160x96, colour and cover) into what two sprites can show
import numpy as np, os
from scipy import ndimage as nd
here=os.path.dirname(os.path.abspath(__file__))
PAL=np.array([[int(v) for v in l.split()] for l in open(here+"/palette.txt")],float)
def load(n,w=160,h=96):
    a=np.fromfile(f"{here}/master/{n}.raw",np.uint8).reshape(-1,h,w,4).astype(float); return a
def near(c,only=None):
    c=np.asarray(c,float); d=(PAL-c); w=(d*np.array([.55,.77,.33]))**2; e=w.sum(1)
    if only is not None: m=np.full(128,1e9); m[[v//2 for v in only]]=0; e=e+m
    return int(np.argmin(e))*2
def hmn(v): return (-v&15)<<4      # v points to the right, -7 to 8
FUR={0:0x26,1:0x04,2:0x0A,3:0x02}   # orange, grey, white, dark
def fur(c): # which cat is it
    r,g,b=c; 
    if r-b>.33*r+10: return 0
    l=(r+g+b)/3; return 2 if l>125 else 1 if l>62 else 3
def segments(cov): # rows of one head or one neck after the other, from the top
    on=cov.sum(1)>1.2; lab,n=nd.label(on); return [np.where(lab==i+1)[0] for i in range(n)]
FACE=['#......#','##....##','###..###','########','########','########','#..##..#','##.##.##','########','########','########','.######.','..####..'] # ears, eyes: what is left of a head at this size
def flight(rows=92,shift=-20,step=lambda k,j:8*k+2+4*j): # for every bank: bytes for both sprites twice, colours and moves once. Row 0 is the lowest
    H,N=[load(f"head{i}") for i in range(5)],[load(f"neck{i}") for i in range(4)]; out=[]
    calm=lambda v,n: np.convolve(np.pad(np.array(v,float),n//2,'edge'),np.ones(n)/n,'valid')
    for k in range(H[0].shape[0]//2):
        b={}
        for j in (0,1):
            first=int(step(k,j)/60*.16); C1,G1,L1,C0,G0,L0=(np.full(96,v) for v in (-1,0,-999,-1,0,-999)); hd={}
            for i in range(len(H)): # where each head is, also the part of it that is not on the picture
                m=nd.binary_opening(H[i][2*k+j][...,3]>90,np.ones((2,3)))
                if m.sum()<8: continue
                ys=np.where(m.any(1))[0]; xs=np.where(m.any(0))[0]; hd[i]=[ys[0],ys[-1]+1,xs[0],xs[-1]+1]
            for i,h in hd.items():
                hh=round((h[3]-h[2])*.62)
                if h[0]<=1 and h[1]-h[0]<hh: h[0]=h[1]-hh
                if h[1]>=95 and h[1]-h[0]<hh: h[1]=h[0]+hh
            mouth=lambda h: int(h[0]+.74*(h[1]-h[0]))
            for i in range(len(H)-1,-1,-1): # the far ones first
                if i in hd:
                    t0,t1,lo,hi=hd[i]; ext=32; f=max(1,(hi-lo)/ext); x0=(lo+hi)/2-ext/2*f; mo=mouth(hd[i])
                    for y in range(max(0,t0),min(96,t1)):
                        r=FACE[min(len(FACE)-1,int((y-t0)*len(FACE)/(t1-t0)))]; v=0
                        for t in range(8):
                            u=(x0+(t+.5)*4*f-lo)/(hi-lo)*8 if hi-lo<ext else t; v=v<<1|(0<=u<8 and r[int(u)]=='#')
                        u=(y-t0)/max(1,t1-t0-1); q=(first+i)%4
                        G1[y]=v; C1[y]=0x42 if mo-1<=y<=mo else FUR[q]+(2 if u<.3 else 0 if u<.8 else -2); L1[y]=round((lo+hi)/2-ext/2)
                if i<len(N):
                    m=N[i][2*k+j][...,3]>90; ys=np.where(m.any(1))[0]
                    if m.sum()<6: continue
                    E=[np.where(m[y])[0] for y in ys]; ma=[(e[0]+e[-1]+1)/2 for e in E]; wa=[e[-1]+1-e[0] for e in E]; y0=ys[0]
                    if i in hd: # down into the mouth
                        mo=mouth(hd[i]); c=(hd[i][2]+hd[i][3])/2; n=mo-ys[-1]
                        if n>0: ma+=[c]*n; wa+=[wa[-1]]*n
                        ma[-6:]=[c]*len(ma[-6:])
                    ma=calm(calm(ma,11),7); wa=calm(wa,15); q=(first+i+1)%4
                    for z,(mid,wd) in enumerate(zip(ma,wa)):
                        y=y0+z
                        if not 0<=y<96: continue
                        hw=int(min(12,max(4,round(wd/4)*4))); G0[y]=((1<<(hw//2))-1)<<((8-hw//2)//2); C0[y]=FUR[q]; L0[y]=round(mid-8)
            b["g1"+"ab"[j]]=G1; b["g0"+"ab"[j]]=G0
            if j==0: b["c1"],b["l1"],b["c0"],b["l0"]=C1,L1,C0,L0
            else: # rows that only the second picture has
                for nm,c,left in (("1",C1,L1),("0",C0,L0)):
                    for y in range(96):
                        if b["c"+nm][y]<0 and c[y]>=0: b["c"+nm][y]=c[y]; b["l"+nm][y]=left[y]
        # moves: the sprite goes to where it is needed next as soon as the row is empty. 2 lines a row, both move, so only even steps
        for s in "01":
            c,l=b["c"+s],b["l"+s]; used=(b["g"+s+"a"]>0)|(b["g"+s+"b"]>0); want=l.astype(float).copy(); nxt=None
            for y in range(95,-1,-1):
                if used[y] and l[y]>-999: nxt=l[y]
                want[y]=nxt if nxt is not None else -999
            prev=None
            for y in range(96):
                if want[y]<=-999: want[y]=prev if prev is not None else 60
                prev=want[y]
            pos=np.zeros(96,int); top=96-rows; x=int(round(want[top])); x0=x; mv=np.zeros(96,int)
            for y in range(top,96):
                pos[y]=x
                if y<95: d=want[y+1]-x; d=int(max(-7,min(7,round(d/2)))); mv[y]=d; x+=2*d
            for y in range(96): # a head that comes right after another one shows when it has arrived
                if l[y]>-999 and abs(pos[y]-l[y])>5: b["g"+s+"a"][y]=b["g"+s+"b"][y]=0 if s=="1" else b["g0a"][y]
            b["x"+s]=x0+shift; b["h"+s]=mv; b["p"+s]=pos+shift
            q=None
            for y in list(range(95,-1,-1))+list(range(96)):
                if c[y]>=0 and used[y]: q=c[y]
                elif q is not None: c[y]=q
        out.append({k2:(v[96-rows:][::-1] if hasattr(v,'__len__') else v) for k2,v in b.items()})
    return out
if __name__=="__main__":
    from PIL import Image
    F=flight(); print({k:(max(f[k] for f in F),min(f[k] for f in F)) for k in ("x0","x1")}, "p1",max(f["p1"].max() for f in F),min(f["p1"].min() for f in F),"p0",max(f["p0"].max() for f in F),min(f["p0"].min() for f in F))
    ims=[]
    for k in range(0,79,8):
        f=F[k]; im=np.zeros((92,160,3),'uint8')+np.array([150,50,60],'uint8')
        for s,w in (("1",4),("0",2)):
            for r in range(92):
                for t in range(8):
                    if f["g"+s+"a"][r]>>(7-t)&1:
                        x=f["p"+s][r]+t*w; im[91-r,max(0,x):max(0,x+w)]=PAL[int(f["c"+s][r])//2]
        ims.append(np.repeat(np.repeat(im,3,1),4,0) if 0 else np.repeat(np.repeat(im,2,0),2,1))
    Image.fromarray(np.vstack([np.hstack(ims[:5]),np.hstack(ims[5:10])])).save("/tmp/conv.png")
