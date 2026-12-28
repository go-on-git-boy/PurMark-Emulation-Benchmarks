#!/usr/bin/env python3
"""model.py OUT.h NAME=FILE.glb ... : turns models into strips for the Dreamcast game. One part for every node with a mesh, with the point it turns around.
A corner is 32 bytes: place, place in the picture (two short floats), normal, 1.0"""
import sys, json, struct
def glb(fn):
    d=open(fn,'rb').read(); assert d[:4]==b'glTF'; n=struct.unpack_from('<I',d,12)[0]; return json.loads(d[20:20+n]), d[28+n:]
def column(j,b,i):
    a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; f,z={5126:('f',4),5123:('H',2),5125:('I',4),5121:('B',1)}[a['componentType']]; c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
    o=v.get('byteOffset',0)+a.get('byteOffset',0); s=v.get('byteStride',c*z); return [struct.unpack_from('<%d%s'%(c,f),b,o+k*s) for k in range(a['count'])]
def strips(tri):
    edge={}
    for t,(a,b,c) in enumerate(tri):
        for e in ((a,b),(b,c),(c,a)): edge.setdefault(e,[]).append(t)
    free=set(range(len(tri))); out=[]
    def walk(t,r):
        a,b,c=(tri[t]*2)[r:r+3]; s=[a,b,c]; used=[t]; seen={t}
        while 1:
            e=(s[-1],s[-2]) if len(s)%2==1 else (s[-2],s[-1])   # the side of the next triangle, in its own direction
            n=next((k for k in edge.get(e,()) if k in free and k not in seen),None)
            if n is None: return s,used
            s.append(next(v for v in tri[n] if v not in e)); used.append(n); seen.add(n)
    alone=lambda t: sum(1 for i in range(3) for k in edge.get((tri[t][(i+1)%3],tri[t][i]),()) if k in free)
    while free:
        cand=sorted(free,key=lambda t:(alone(t),t))[:6]; s,u=max((walk(t,r) for t in cand for r in range(3)),key=lambda x:len(x[1])); out.append(s); free-=set(u)
    return out
def half(f): return struct.unpack('<I',struct.pack('<f',f))[0]>>16
def main():
    o=['/* made by model.py */']; 
    for arg in sys.argv[2:]:
        name,fn=arg.split('=',1); j,b=glb(fn); parts=[]; vs=[]; lens=[]; tris=0
        for nd in j['nodes']:
            if 'mesh' not in nd: continue
            f0,s0=len(vs),len(lens)
            for p in j['meshes'][nd['mesh']]['primitives']:
                at=p['attributes']; P=column(j,b,at['POSITION']); N=column(j,b,at['NORMAL']); U=column(j,b,at['TEXCOORD_0']) if 'TEXCOORD_0' in at else [(0,0)]*len(P)
                I=[x[0] for x in column(j,b,p['indices'])]; key={}; same=[key.setdefault((tuple(round(x,5) for x in P[k]),tuple(round(x,3) for x in N[k]),tuple(round(x,5) for x in U[k])),k) for k in range(len(P))]
                T=[tuple(same[k] for k in I[i:i+3]) for i in range(0,len(I),3)]; T=[t for t in T if len(set(t))==3]; tris+=len(T)
                for s in strips(T):
                    lens.append(len(s)); vs+=[(*P[k],half(U[k][0])<<16|half(U[k][1]),*N[k]) for k in s]
            parts.append((nd.get('name',''),f0,s0,len(lens)-s0,nd.get('translation',[0,0,0])))
        print(name,'triangles',tris,'corners sent',len(vs),'strips',len(lens),'parts',[p[0] for p in parts],file=sys.stderr)
        o.append('static const MV %s_v[]={%s};'%(name,','.join('{%.5ff,%.5ff,%.5ff,0x%08x,%.4ff,%.4ff,%.4ff,1}'%v for v in vs)))
        o.append('static const u8 %s_s[]={%s};'%(name,','.join(map(str,lens))))
        o.append('static const Part %s[]={%s};'%(name,','.join('{%s_v+%d,%s_s+%d,%d,{%.5ff,%.5ff,%.5ff}}'%(name,f,name,s,n,*t) for _,f,s,n,t in parts)))
    open(sys.argv[1],'w').write('\n'.join(o)+'\n')
if __name__=="__main__": main()
