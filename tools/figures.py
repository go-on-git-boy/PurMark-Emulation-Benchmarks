"""figures.py CONSOLE.toml [OUT] : for consoles whose cartridge is too small for a film (Atari 5200, Channel F, Odyssey ...): every figure of the show alone, at the console's size and in its colours, as sprite data, with the places where it stands. And one still background for each scene.
Needs [sprites] in the limits file: colors (without the clear one), format (left1, left2, rows2 ...), widths a multiple of "wide" points, path_every (steps between two places).
Writes figures.h (data), paths.h (places), figures.png and background-*.png (drawings for the worker, never shown as the console's picture). The figures are a start: small ones need a hand"""
import os
for v_ in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS'): os.environ.setdefault(v_,'1')
import sys,tomllib,subprocess,numpy as np
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import film as F
from PIL import Image
B=lambda *a:str(sum(1<<i for i in a))
# name, scene, place in show.npz, steps, what the renderer draws alone
LIST=[('cat',0,'cat0',[0,90,180,270,360],dict(LAYERS=B(5),HEAD='0',NECKP='9')),('cat2',0,'cat1',[0,120,240,360],dict(LAYERS=B(5),HEAD='1',NECKP='9')),('neck',0,'cat0',[0,120,240,360],dict(LAYERS=B(5),HEAD='9',NECKP='0')),('eye',0,'eye0',[120,300],dict(LAYERS=B(4,16),STR='9')),
 *[(f'car{i}',1,f'car{i}.0',[60,240,420],dict(LAYERS=B(3),CAR=str(i),EYES='0')) for i in range(3)],('carsfar',1,'car4.0',[120],dict(LAYERS=B(3),CAR='4',EYES='0')),('finish',1,'finish0',[60,300,500],dict(LAYERS=B(4),EYES='0')),
 ('comedian',2,'comedian0.0',[60],dict(LAYERS=B(2),MICOFF='1')),('microphone',2,'comedian1.0',[0,26,174,186],dict(LAYERS=B(2),MICONLY='1')),('laughter',2,'laughter0',[300,310,320,560],dict(LAYERS=B(3))),
 *[(f'kitten{i}',3,f'kitten{i}',[100,400],dict(LAYERS=B(5),KIT=str(i))) for i in range(7)],('band',3,'player0',[300,308,316,324],dict(LAYERS=B(6))),('guitar',3,None,[300],dict(LAYERS=B(3)))]
BACK=[(0,120,dict(LAYERS=B(1,2,3,4,16),LOOPK='2',GT='2')),(1,120,dict(LAYERS=B(1,2),LOOPK='3',EYES='0')),(2,60,dict(LAYERS=B(1,4))),(3,300,dict(LAYERS=B(1,2,3,7)))]
def main():
    f=sys.argv[1]; L=tomllib.load(open(f,'rb')); O=os.path.abspath(sys.argv[2] if len(sys.argv)>2 else 'made/'+os.path.basename(f)[:-5]); os.makedirs(O,exist_ok=True); w,h=L['screen']['size']; P=L['sprites']; Z=np.load(H+'/show/show.npz'); wide=P.get('wide',8); every=P.get('path_every',10)
    def shot(j): k,s,e=j; r=subprocess.run([H+'/show/out/hostp',str(k),str(s)],env={**os.environ,'PLAIN':'1','W':str(w),'H':str(h),'OVER':'6','CT':'1','NOBITS':'1','NOSHADOW':'1','THIN':'.4',**e},capture_output=True,check=True).stdout; return np.frombuffer(r,'u1').reshape(h,w,4)
    jobs=[(k,s,e) for n,k,m,st,e in LIST for s in st]
    with ThreadPoolExecutor(os.cpu_count()) as X: R=list(X.map(shot,jobs)); G=list(X.map(shot,BACK))
    for (k,_,_),g in zip(BACK,G): Image.fromarray(g[...,:3]).save(O+f'/background-{k}.png')
    S=F.space(L['color']); LS=F.lab(S); out=['/* figures.h : made by figures.py. Each picture: width in bytes, height, where its anchor is in it (x, y), then the lines from the top */']; paths=['/* paths.h : made by figures.py. Places of the anchors on the screen, one every %d steps: x, y (255,255: not to be seen) and how big it is there, 255 is the biggest */'%every]; at=0; total=0; cells=[]
    for n,k,m,st,e in LIST:
        pics=[]; col=[]
        for s in st: a=R[at]; at+=1; pics.append(a); col.append(a[a[...,3]>110][:,:3])
        c=np.concatenate(col)
        if not len(c): print(n,'nothing to be seen'); continue
        u,cnt=np.unique(c,axis=0,return_counts=True); pal=F.reduce(F.lab(u),cnt**.7,P['colors'],LS); row=[]
        for i,(s,a) in enumerate(zip(st,pics)):
            on=a[...,3]>110; y,x=np.nonzero(on)
            if len(y)<4: continue
            y0,y1,x0,x1=y.min(),y.max()+1,x.min(),x.max()+1; W=-(-(x1-x0)//wide)*wide; t=np.zeros((y1-y0,W),np.uint8); q=F.near(F.lab(a[y,x,:3]),LS[pal])+1; t[y-y0,x-x0]=q; ax,ay=(Z[f'{k}/{m}'][s,:2]*[w/640,h/480]-[x0,y0]).round().astype(int) if m else (-x0,-y0); d=b''.join(F.tilebytes(r,P['format'],W,1) for r in t); total+=len(d); out.append(f'static const unsigned char {n}_{i}[]={{{len(d)//len(t)},{len(t)},{ax&255},{ay&255},{",".join(map(str,d))}}};'); im=np.full((len(t),W,3),70,np.uint8); im[y-y0,x-x0]=S[np.array(pal)][q-1]; row.append(im)
        out.append(f'/* {n}: colours of the console {pal}, {"#"+" #".join("%02x%02x%02x"%tuple(int(v) for v in S[p]) for p in pal)}; pictures at steps {st} */'); cells+=row
        if m: z=Z[f'{k}/{m}'][::every]; big=np.nanmax(z[:,2]); b=[]; [b.extend((255,255,0) if not (np.isfinite(x) and 0<=x<640 and 0<=y<480 and s>0) else (min(254,int(x*w/640)) if w<=256 else int(x/2.5),min(254,int(y*h/480)),int(255*s/big))) for x,y,s,_ in z]; paths.append(f'static const unsigned char {n}_path[{len(z)}][3]={{{",".join("{%d,%d,%d}"%tuple(b[i:i+3]) for i in range(0,len(b),3))}}};'); total+=len(b)
    open(O+'/figures.h','w').write('\n'.join(out)+'\n'); open(O+'/paths.h','w').write('\n'.join(paths)+'\n'); W=max(640,max(c.shape[1] for c in cells)+2); x=y=mh=0; sheet=np.zeros((4000,W,3),np.uint8)
    for c in cells:
        if x+c.shape[1]>W: x=0; y+=mh+2; mh=0
        sheet[y:y+c.shape[0],x:x+c.shape[1]]=c; x+=c.shape[1]+2; mh=max(mh,c.shape[0])
    Image.fromarray(sheet[:y+mh]).save(O+'/figures.png'); print(f"{L['name']}: {len(cells)} pictures of {len(LIST)} figures and their places, {total/1024:.1f} KB (cartridge {L['rom']['most']//1024} KB); {O}/figures.h, paths.h, figures.png, background-0.png to 3")
main()
