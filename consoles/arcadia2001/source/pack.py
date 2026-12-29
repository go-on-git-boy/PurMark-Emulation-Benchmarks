"""pack.py: the film, the pages and the tune as bytes. Everything is read in halves of bytes, one stream from the first scene to the last"""
import pickle,os; from collections import Counter; from music import NOTES,SND
import numpy as np
D=lambda n:os.environ.get('DATA','.')+'/'+n
def load():
    L=pickle.load(open(D('film.pkl'),'rb')); S=pickle.load(open(D('spr.pkl'),'rb')); G=pickle.load(open(D('pages.pkl'),'rb')); sc=[]
    sc.append(page(G['title'])); 
    for l,o in zip(L,S):
        n=len(l['O']); pics=[]
        for i in range(n): pics.append((np.array(l['O'][i]).astype(int),np.array(l['P'][i]).astype(int)|0xC0,[(t[i][1]+43,(256-t[i][0])&255,sh[i].tolist()) for c,t,sh in o]))
        sc.append(dict(pics=pics,fix=l['fix'],col=[c for c,_,_ in o]))
    sc.append(page(G['res'])); return sc
def page(p):
    s=[(x+43,(256-y)&255,list(g)) for c,x,y,g in p['spr']] if p['spr'] else [(200,20,[0]*8)]*4
    return dict(pics=[(p['O'].astype(int),np.array(p['P'][:26])|0xC0,s)],fix=p['fix'],col=[c for c,*_ in p['spr']] or [7]*4)
class Nib:
    def __init__(s): s.n=[]
    def put(s,*v): s.n+=[int(x) for x in v]
    def byte(s,v): s.put(v>>4,v&15)
def pack():
    sc=load(); N=Nib(); heads=[]; tabs=[]; old=np.zeros(416,int); late=[]
    for c in sc:
        # which values, how often
        cnt=Counter(); prev=old; pp=None
        for i,(O,P,_) in enumerate(c['pics']):
            cnt.update(O[O!=prev].tolist()); cnt.update((P if pp is None else P[P!=pp]).tolist()); prev=O; pp=P
        v=[k for k,_ in cnt.most_common()]; K=min(15,max(0,(256-len(v))//15)); 
        while K+(16-K)*16<len(v): K-=1
        best=min(range(K+1),key=lambda k:sum(n*(1 if i<k else 2) for i,(_,n) in enumerate(cnt.most_common()))); K=best; num={x:i for i,x in enumerate(v)}
        first=c['pics'][0]; f2,b2=c['fix']; q=c['col']
        head=[0x80|f2<<3|b2, q[2]<<3|q[3], q[0]<<3|q[1], K, 0,0]+[b for x,y,_ in first[2] for b in (y,x)]+[b for *_,g in first[2] for b in g]; heads.append(head); tabs.append(v)
        def signs(d,base):
            seg=0; off=-1
            for a,val in d:
                if a<0: N.put(0,0,2); seg=0; off=-1; continue
                s=0 if a<208 else 1 if a<416 else 2; o=a-(0,208,416)[s]
                while seg<s: N.put(0,0,1); seg+=1; off=-1
                k=o-off
                if k>15: N.put(0); N.byte(k)
                else: N.put(k)
                off=o; i=num[val]
                if i<K: N.put(i)
                else: i-=K; N.put(K+(i>>4),i&15)
            N.put(0,0,0)
        n0=len(N.n); prev=old; pp=None; sp=None
        for i,(O,P,S) in enumerate(c['pics']):
            m=len(N.n)
            if i:
                fl=0; body=[]
                for j,(a,b) in enumerate(zip(S,sp)):
                    if a!=b:
                        fl|=8>>j; body+=[(a[0]-b[0]+8),((a[1]-b[1]+128)%256-128)+8]; assert 0<=body[-1]<16 and 0<=body[-2]<16; w=[x!=y for x,y in zip(a[2],b[2])]; mk=sum(1<<(7-t) for t,z in enumerate(w) if z); body+=[mk>>4,mk&15]
                        for x,z in zip(a[2],w):
                            if z: body+=[x>>4,x&15]
                N.put(fl,*body)
            d=[(int(a),int(O[a])) for a in np.flatnonzero(O!=prev)]
            if i:
                p=[(416+int(a),int(P[a])) for a in np.flatnonzero(P!=pp)]; fl_={a-416 for a,_ in p}; e=[x for x in d if x[0]//16 in fl_]; d=[x for x in d if x[0]//16 not in fl_]; signs((d+[(-1,0)] if e and d else d)+e+p,0)
            else: signs(d,0); signs([(416+a,int(P[a])) for a in range(26)],0)
            prev=O; pp=P; sp=S
            if i: late.append(len(N.n)-m)
        old=prev; print('nibbles',len(N.n)-n0,'values',len(v),'K',K)
    if len(N.n)&1: N.n.append(0)
    st=bytes(a<<4|b for a,b in zip(N.n[::2],N.n[1::2])); print('stream',len(st),'tables',sum(map(len,tabs)),'most in a picture',max(late),'notes',len(NOTES),len(SND)); return heads,tabs,st,sc
if __name__=='__main__': pack()
