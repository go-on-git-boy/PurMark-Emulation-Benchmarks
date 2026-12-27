"""read.py : reads the letters of a result page. Works for games that use the shared PurMark letters (show/out/letters.py) point by point; returns lines of text"""
import re,sys,os,subprocess,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); _f=None
def fonts():
    global _f
    if _f is None:
        rows=re.findall(r'\{([\d,]+)\}',open(H+'/../show/letters.h').read()); g=[np.array([[int(v)>>x&1 for x in range(6)] for v in r.split(',')[2:9]],bool) for r in rows if r.count(',')==11][:96]
        thin=[x[:,:5].copy() for x in g]; _f=[]
        for k in range(96): # thick: as in the list. thin: one point less, for games with narrow letters
            pass
        _f=g
    return _f
def lines(img,pitches=(8,7,6)):
    """img: h,w,3. Letters are what differs clearly from the most common colour of the middle"""
    a=img.astype(int); h,w=a.shape[:2]; out=[]
    m=a[h//5:h*4//5,w//5:w*4//5].reshape(-1,3); u,c=np.unique(m,axis=0,return_counts=True); fg=np.abs(a-u[c.argmax()]).max(2)>70; F=fonts()
    key=lambda b:np.packbits(b.reshape(b.shape[:-2]+(42,)),axis=-1).view('V6').reshape(b.shape[:-2]); K={key(g[None])[0].tobytes():chr(32+i) for i,g in reversed(list(enumerate(F)))}
    v=np.lib.stride_tricks.sliding_window_view(np.pad(fg,((0,7),(0,14))),(7,6)); k=key(np.ascontiguousarray(v)); T=np.array([[K.get(k[y,x].tobytes(),'\0') for x in range(w)] for y in range(h)])
    for y in range(h):
        best=[]
        for p in pitches:
            for x in range(w-p*4):
                if T[y,x] in '\0 ' or (x>=p and T[y,x-p] not in '\0 '): continue
                s='';q=x
                while q<w and T[y,q]!='\0': s+=T[y,q]; q+=p
                n=len(s.replace(' ','')); 
                if n>=4: best.append((n,x,s.rstrip(),p))
        used=[]; best.sort(reverse=True)
        for n,x,s,p in best:
            if any(x<b and x+len(s)*p>a for a,b,_ in used): continue
            used.append((x,x+len(s)*p,s))
        if used: out.append((y,' '.join(s for _,_,s in sorted(used))))
    o=[]
    for y,s in out:
        if o and y-o[-1][0]<5: o[-1]=max(o[-1],(y,s),key=lambda t:len(t[1].replace(' ',''))); continue
        o.append((y,s))
    return [re.sub(r' +',' ',s) for _,s in o]
if __name__=='__main__':
    from PIL import Image; print('\n'.join(lines(np.asarray(Image.open(sys.argv[1]).convert('RGB')))))
