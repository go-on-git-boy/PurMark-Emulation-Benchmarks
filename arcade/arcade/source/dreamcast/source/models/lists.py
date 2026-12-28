#!/usr/bin/env python3
"""lists.py OUT.h MODELS.json NAME=FILE.glb[:SIZE] ... : models as strips for the Dreamcast. MODELS.json comes from export.mjs, .glb files are public domain models.
SIZE joins all corners inside boxes of that size: fewer triangles for things far away. z is turned round, because this game looks along +z"""
import sys, json
sys.path.insert(0,__file__.rsplit('/',1)[0] if '/' in __file__ else '.')
from model import glb,column,strips,half
CELLS='eye pink tooth dark mouth lip tongue gold string flesh wine neck metal black gum bone wood velvet night bile bruise white red skin wound woundg'.split()
def tri(x): x=x%2; return x if x<=1 else 2-x
def place(cell,u,v):
    if cell=='fur': x,y,s=0,0,128; u,v=tri(u*2),tri(v)
    elif cell=='iris': x,y,s=128,0,64; v=1-v
    elif cell=='grid': x,y,s=192,0,64; u=tri(u*2)
    elif cell[:5]=='wound': k=CELLS.index(cell); x,y,s=(k&7)*32,128+(k>>3)*32,32; v=tri(v)
    else: k=CELLS.index(cell); x,y,s=(k&7)*32,128+(k>>3)*32,32; u,v=tri(u*2),tri(v)
    m=2/s; return (x+s*(m+(1-2*m)*min(max(u,0),1)))/256,(y+s*(m+(1-2*m)*min(max(v,0),1)))/256
def put(o,name,parts,tris):
    vs=[]; lens=[]; P=[]
    for V,T,t in parts:
        f,s=len(vs),len(lens); key={}; same=[key.setdefault(tuple(round(q,4) for q in v[:6])+(round(v[6],3),round(v[7],3)),k) for k,v in enumerate(V)]; T=[tuple(same[k] for k in x) for x in T]; T=[x for x in T if len(set(x))==3]
        for q in strips(T): lens.append(len(q)); vs+=[V[k] for k in q]
        P.append((f,s,len(lens)-s,t))
    print('%-12s triangles %5d corners sent %5d strips %4d'%(name,sum(len(x[1]) for x in parts),len(vs),len(lens)),file=sys.stderr)
    o.append('static const MV %s_v[]={%s};'%(name,','.join('{%.4ff,%.4ff,%.4ff,0x%08x,%.3ff,%.3ff,%.3ff,1}'%(*v[:3],half(v[6])<<16|half(v[7]),*v[3:6]) for v in vs)))
    o.append('static const u8 %s_s[]={%s};'%(name,','.join(map(str,lens))))
    o.append('static const Part %s[]={%s};'%(name,','.join('{%s_v+%d,%s_s+%d,%d,{%.4ff,%.4ff,%.4ff}}'%(name,f,name,s,n,*t) for f,s,n,t in P)))
o=['/* made by lists.py */']
for name,m in json.load(open(sys.argv[2])).items():
    V=[]; T=[]
    for q in m['m']:
        b=len(V); V+=[(v[0],v[1],-v[2],v[3],v[4],-v[5],*place(q['cell'],v[6],v[7])) for v in q['v']]; T+=[tuple(b+k for k in q['ix'][i:i+3]) for i in range(0,len(q['ix']),3)]
    put(o,name,[(V,T,(0,0,0))],0)
for a in sys.argv[3:]:
    name,fn=a.split('=',1); size=0
    if ':' in fn: fn,size=fn.rsplit(':',1); size=float(size)
    j,b=glb(fn); parts=[]
    for nd in j['nodes']:
        if 'mesh' not in nd: continue
        V=[]; T=[]
        for p in j['meshes'][nd['mesh']]['primitives']:
            at=p['attributes']; f=len(V); U=column(j,b,at['TEXCOORD_0']); V+=[(*x,*n,*u) for x,n,u in zip(column(j,b,at['POSITION']),column(j,b,at['NORMAL']),U)]; I=[x[0] for x in column(j,b,p['indices'])]; T+=[tuple(f+k for k in I[i:i+3]) for i in range(0,len(I),3)]
        if size:
            box={}; N=[]
            for v in V:
                c=tuple(round(q/size) for q in v[:3]); box.setdefault(c,v); N.append((*box[c][:3],*v[3:]))
            V=N; T=[t for t in T if len({V[k][:3] for k in t})==3]
            seen=set(); K=[]
            for t in T:
                s=tuple(sorted(V[k][:3] for k in t))
                if s not in seen: seen.add(s); K.append(t)
            T=K
        parts.append((V,T,nd.get('translation',[0,0,0])))
    put(o,name,parts,0)
open(sys.argv[1],'w').write('\n'.join(o)+'\n')
