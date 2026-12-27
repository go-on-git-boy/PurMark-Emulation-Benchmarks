"""lines.py CONSOLE.toml [OUT] : for consoles that draw lines (Vectrex). Takes the show's pictures, finds the edge of every part, and makes them few and straight: for some moments of each scene a list of lines (x, y from -127 to 127), the longest first, not more than the console can draw.
Needs [lines] in the limits file: most (lines in a picture), moments (pictures a scene), tolerance (points an edge may be off).
Writes lines.h and lines.png (a drawing for the worker, never shown as the console's picture). Good for places and sizes (stage, road, frames, screens). NOT good for cats, cars and people: they fall into pieces. Draw those by hand, once each, and move them along paths.h"""
import sys,os,tomllib,subprocess,numpy as np
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__))
from PIL import Image,ImageDraw
W,HH=320,240; bit=lambda *a:str(sum(1<<i for i in a))
# what is drawn for itself, front to back; each hides what is behind it. min: smallest part, in points of the picture, whose edge is worth a line
PARTS=[[(dict(LAYERS=bit(5),HEAD=str(i),NECKP=str(i)),60) for i in range(4)]+[(dict(LAYERS=bit(4,16),STR='9'),60),(dict(LAYERS=bit(1,2)),900)],
 [(dict(LAYERS=bit(3),CAR=str(i),EYES='0'),70) for i in range(4)]+[(dict(LAYERS=bit(4,16)),150),(dict(LAYERS=bit(1,2)),1500)],
 [(dict(LAYERS=bit(2)),60),(dict(LAYERS=bit(3)),60),(dict(LAYERS=bit(4)),4000),(dict(LAYERS=bit(1)),3500)],
 [(dict(LAYERS=bit(5),KIT=str(i)),200) for i in range(7)]+[(dict(LAYERS=bit(6)),160),(dict(LAYERS=bit(3)),250),(dict(LAYERS=bit(2)),500),(dict(LAYERS=bit(1)),3000)]]
def shot(j): k,s,e=j; r=subprocess.run([H+'/show/out/hostp',str(k),str(s)],env={**os.environ,'PLAIN':'1','W':str(W),'H':str(HH),'OVER':'3','CT':'1','NOBITS':'1','NOSHADOW':'1','INK':'99','SAT':'1','GAIN_':'1',**e},capture_output=True,check=True).stdout; return np.frombuffer(r,'u1').reshape(HH,W,4)
def regions(lab): # numbers for connected parts of the same value
    n=np.arange(lab.size).reshape(lab.shape)
    while True:
        o=n.copy()
        for ax in (0,1):
            a=np.take(n,range(n.shape[ax]-1),ax); b=np.take(n,range(1,n.shape[ax]),ax); same=np.take(lab,range(n.shape[ax]-1),ax)==np.take(lab,range(1,n.shape[ax]),ax); m=np.minimum(a,b); s1=[slice(None)]*2; s2=[slice(None)]*2; s1[ax]=slice(0,-1); s2[ax]=slice(1,None); a2=n[tuple(s1)]; a2[same]=m[same]; b2=n[tuple(s2)]; b2[same]=np.minimum(b2,m)[same]
        n=n.ravel()[n.ravel()].reshape(n.shape)
        if (n==o).all(): return n
def outline(m): # the longest edge of a mask, on the corners between points
    m=np.pad(m,1); nx={}
    for y,x in zip(*np.nonzero(m)):
        if not m[y-1,x]: nx.setdefault((x,y),[]).append((x+1,y))
        if not m[y,x+1]: nx.setdefault((x+1,y),[]).append((x+1,y+1))
        if not m[y+1,x]: nx.setdefault((x+1,y+1),[]).append((x,y+1))
        if not m[y,x-1]: nx.setdefault((x,y+1),[]).append((x,y))
    best=[]
    while nx:
        s=next(iter(nx)); p=[s]; c=s
        while c in nx: n=nx[c].pop(); (nx.pop(c) if not nx[c] else 0); c=n; p.append(c)
        if len(p)>len(best): best=p
    return np.array(best,float)-1
def simple(p,tol): # Douglas and Peucker
    if len(p)<3: return p
    a,b=p[0],p[-1]; d=b-a; l=np.hypot(*d); e=np.hypot(*(p-a).T) if l<1e-6 else np.abs(d[0]*(p[:,1]-a[1])-d[1]*(p[:,0]-a[0]))/l; i=int(e.argmax()); return np.vstack([simple(p[:i+1],tol)[:-1],simple(p[i:],tol)]) if e[i]>tol else np.array([a,b])
def moment(k,step,L,X):
    R=list(X.map(shot,[(k,step,e) for e,_ in PARTS[k]])); hide=np.zeros((HH,W),bool); segs=[]
    for a,(_,least) in zip(R,PARTS[k]):
        on=(a[...,3]>128)&~hide
        if on.sum()<least: continue
        v=a[...,:3].astype(int); g=(v@[3,6,1])//10; hue=np.where(v.max(2)-v.min(2)<40,3,v.argmax(2)); q=np.where(on,1+hue*4+np.minimum(3,g//64),0); r=regions(q); ids,cnt=np.unique(r[on],return_counts=True); full=[(int(on.sum()),on)]+[(int(c),r==i) for i,c in sorted(zip(ids,cnt),key=lambda t:-t[1])[:14] if c>=least and c<on.sum()*.85]
        for c,m in full:
            p=simple(outline(m),L['lines'].get('tolerance',2.)); edge=np.pad(hide,1,constant_values=True)
            for a_,b_ in zip(p,p[1:]):
                mid=(a_+b_)/2; rim=min(mid[0],mid[1],W-mid[0],HH-mid[1])<1.5
                if not rim: segs.append((np.hypot(*(a_-b_)),a_,b_))
        hide|=on
    # the same edge from both sides is drawn once
    out=[]
    for l,a_,b_ in sorted(segs,key=lambda t:-t[0]):
        if l<L['lines'].get('shortest',4): continue
        mid=(a_+b_)/2; d=(b_-a_)/l
        if any(abs((mid-x)@np.array([-e[1],e[0]]))<2.6 and abs((mid-x)@e)<ln/2 and abs(d@e)>.93 for ln,x,e in ((q[0],(q[1]+q[2])/2,(q[2]-q[1])/q[0]) for q in out)): continue
        out.append((l,a_,b_))
        if len(out)>=L['lines']['most']: break
    return out
def main():
    f=sys.argv[1]; L=tomllib.load(open(f,'rb')); O=os.path.abspath(sys.argv[2] if len(sys.argv)>2 else 'made/'+os.path.basename(f)[:-5]); os.makedirs(O,exist_ok=True); n=L['lines'].get('moments',4); steps=[int(600*(i+.5)/n) for i in range(n)]; im=Image.new('RGB',(n*W,4*HH)); d=ImageDraw.Draw(im); out=['/* lines.h : made by lines.py: for each moment how many lines, then x0,y0,x1,y1 of each, y upwards */']; tot=[]
    with ThreadPoolExecutor(os.cpu_count()) as X:
        for k in range(4):
            for i,s in enumerate(steps):
                g=moment(k,s,L,X); tot.append(len(g)); c=lambda p:(int(np.clip(round(p[0]*254/W-127),-127,127)),int(np.clip(round(127-p[1]*254/HH),-127,127))); out.append(f'static const signed char lines_{k}_{s}[]={{{len(g)},{",".join("%d,%d,%d,%d"%(*c(a),*c(b)) for _,a,b in g)}}};'); [d.line([(a[0]+i*W,a[1]+k*HH),(b[0]+i*W,b[1]+k*HH)],fill=(200,230,255)) for _,a,b in g]
    Z=np.load(H+'/show/show.npz'); ev=L['lines'].get('path_every',10); q=[f'/* paths.h : where every figure stands, one place every {ev} steps: x, y (-127 to 127, y upwards; -128: not to be seen) and size, 255 is its biggest */']
    for m in Z.files:
        if m=='camera' or 'audience' in m: continue
        z=Z[m][::ev]; big=max(1e-6,np.nanmax(z[:,2])); ok=lambda x,y,s:np.isfinite(x) and s>0 and 0<=x<640 and 0<=y<480; q.append(f"static const short {m[2:].replace('.','_')}_{m[0]}[{len(z)}][3]={{"+','.join('{%d,%d,%d}'%((round(float(x)*254/640-127),round(127-float(y)*254/480),round(255*float(s)/big)) if ok(x,y,s) else (-128,-128,0)) for x,y,s,_ in z)+'};')
    open(O+'/paths.h','w').write('\n'.join(q)+'\n'); open(O+'/lines.h','w').write('\n'.join(out)+'\n'); im.save(O+'/lines.png'); print(f"{L['name']}: {len(tot)} moments, {min(tot)} to {max(tot)} lines each; {O}/lines.h, lines.png")
main()
