# film.py OUT.mmi : the disc of the LaserActive. The Dreamcast show as a film, two fields a picture (60 steps of the show a second), its song, a silent digital track.
# A picture of the film is 392 points wide, 3 of the console's output points each, 348 x 240 of them are seen
import sys,os,struct,subprocess,zipfile,numpy as np
from concurrent.futures import ProcessPoolExecutor
HERE=os.path.dirname(os.path.abspath(__file__)); T=os.environ.get('TOOLS') or HERE+'/../../../tools'; sys.path.insert(0,T); import make as M, film as F
W,H=348,240; LINE=118+392; BL=118+22; TITLE,DARK,SCENE,RESULT=120,15,300,150; hx=M.hexrgb; WHITE,GOLD,ROSE,GREY=[hx(c) for c in ('f0e4c8','ffd040','e0708c','b8a8b0')]
L=dict(name='LASERACTIVE',screen=dict(size=[W,H]),show=dict(camera='moves')); PX,PY=int(os.environ.get('PX','75')),24 # where the panel of the result page is, in points of the film
def qon(img): # the form of the pictures on the disc (QOI2): a color by its number, by its difference or whole, and how often it follows itself
    p=(img[:,0].astype(np.uint32)<<16)|(img[:,1].astype(np.uint32)<<8)|img[:,2]; ch=np.flatnonzero(np.concatenate([[True],p[1:]!=p[:-1]])); n=np.diff(np.concatenate([ch,[len(p)]])); o=bytearray(); idx=[None]*64; pr=0
    for v,k in zip(p[ch].tolist(),n.tolist()):
        if o or v:
            r,g,b=v>>16,v>>8&255,v&255; h=(r*3+g*5+b*7+255*11)&63
            if idx[h]==v: o.append(h)
            else:
                dr,dg,db=r-(pr>>16),g-(pr>>8&255),b-(pr&255)
                if -2<=dr<=1 and -2<=dg<=1 and -2<=db<=1 and (dr,dg,db)!=(0,0,0): o.append(0x40|dr+2<<4|dg+2<<2|db+2)
                elif -32<=dg<=31 and -8<=dr-dg<=7 and -8<=db-dg<=7: o+=bytes([0x80|dg+32,dr-dg+8<<4|db-dg+8])
                else: o+=bytes([0xFC,r,g,b])
                idx[h]=v
            k-=1
        pr=v
        while k>=64: q=min(k//32,29); o.append(0xE0|q-2); k-=q*32
        while k: q=min(k,32); o.append(0xC0|q-1); k-=q
    return bytes(o)
def picture(a,b): r=np.zeros((525,LINE,3),np.uint8); r[22:22+H,BL:BL+W]=a; r[263+22:263+22+H,BL:BL+W]=b; return qon(r.reshape(-1,3))
def colors(a,nc,t=16.): # one set of colors for a scene. A point takes the color of its left neighbour where that is nearly as good: calmer, and smaller on the disc
    code=(a[...,0].astype(np.uint32)<<16)|(a[...,1].astype(np.uint32)<<8)|a[...,2]; u,cnt=np.unique(code,return_counts=True); rgb=np.stack([u>>16,u>>8&255,u&255],1).astype(float); lab=F.lab(rgb); wt=cnt**.62; cand=np.argsort(-wt,kind='stable')[:1400]; pick=cand[F.reduce(lab,wt,nc,lab[cand])]; near=F.near(lab,lab[pick]); P=lab[pick]; o=np.empty_like(a)
    for i in range(len(a)):
        at=np.searchsorted(u,code[i]); ix=near[at]; la=lab[at]; best=((la-P[ix])**2).sum(-1)
        for x in range(1,W): c=ix[:,x-1]; m=((la[:,x]-P[c])**2).sum(-1)<best[:,x]+t; ix[:,x]=np.where(m,c,ix[:,x])
        o[i]=rgb[pick][ix].astype(np.uint8)
    return o
def word(a,row,s,c,x=None,edge=False):
    x=(W-8*len(s))//2 if x is None else x; y=int(row*8)
    for i,ch in enumerate(s):
        g=M.FONT[ord(ch)-32]
        if edge: a[y+1:y+9,x+i*8+1:x+i*8+9][g]=(12,4,14)
        a[y:y+8,x+i*8:x+i*8+8][g]=c
def scene(k): a=M.render(L,k,list(range(600))); a=colors(a,128); np.save(f'{TMP}/{k}.npy',a); return [picture(a[i],a[i+1]) for i in range(0,600,2)]
def pages():
    a=M.render(L,4,[120])[0].copy()
    for r,s,c in ((4.8,'EMULATION BENCHMARKS',WHITE),(24.4,'PIONEER LASERACTIVE',WHITE),(26.1,'YOU ARE BEING MEASURED',ROSE),(27.8,'VERSION 2',GREY)): word(a,r,s,c,edge=True)
    b=M.render(L,5,[190])[0].copy(); y,x,h,w=PY,PX,192,192; b[y:y+h,x:x+w]=hx('1a0a12'); b[y:y+2,x:x+w]=ROSE; b[y+h-2:y+h,x:x+w]=ROSE; return colors(a[None],128)[0],colors(b[None],128)[0]
def film():
    with ProcessPoolExecutor(4) as X: S=list(X.map(scene,range(4)))
    t,r=pages(); np.save(TMP+'/pages.npy',np.stack([t,r])); z=np.zeros_like(t); recs=[picture(z,z),picture(t,t),picture(r,r)]; no=[1]*TITLE
    for s in S: no+=[0]*DARK+list(range(len(recs),len(recs)+SCENE)); recs+=s
    no+=[0]*DARK+[2]*RESULT; off=[0]
    for x in recs: off.append(off[-1]+4+len(x))
    print('film',len(no),'pictures,',len(recs),'different,',off[-1]//len(recs),'bytes each, the largest',max(map(len,recs)),flush=True)
    return len(no),b'qon1'+struct.pack('<IIBBHII',LINE,525,3,0,0,len(no),0)+b''.join(struct.pack('<Q',off[k]) for k in no)+b''.join(struct.pack('<I',len(x))+x for x in recs)
def sound(n): # the song from the title page to the result page
    m=os.environ.get('MUSIC') or T+'/show/out/music.wav'; g=os.environ.get('GAIN','-2'); end=(TITLE+4*(DARK+SCENE)+DARK)*1001/30000
    s=subprocess.run(['ffmpeg','-v','error','-i',m,'-t',f'{end:.4f}','-ac','2','-ar','44100','-af',f"volume={g}dB,volume='if(between(t,25,35.5),0.87,1)':eval=frame,alimiter=limit=0.8:level=false,afade=t=out:st={end-.4:.3f}:d=0.4",'-f','s16le','-'],capture_output=True,check=True).stdout; return s+bytes(max(0,round(n*1471.47)*4-len(s)))
def flac(total): # digital silence: every block says "all 0"
    def crc(b,poly,bits):
        c=0; top=1<<bits-1
        for x in b:
            c^=x<<bits-8
            for _ in range(8): c=(c<<1^poly if c&top else c<<1)&(1<<bits)-1
        return c
    bs=4096; o=b"fLaC\x80\x00\x00\x22"+struct.pack(">HH",bs,bs)+bytes(6)+((44100<<44|1<<41|15<<36|total).to_bytes(8,"big"))+bytes(16)
    for k in range(total//bs): num=bytes([k]) if k<128 else bytes([0xC0|k>>6,0x80|k&63]); h=b"\xff\xf8\xc9\x18"+num; h+=bytes([crc(h,7,8)]); f=h+bytes([0,0,0,0,0,0]); o+=f+struct.pack(">H",crc(f,0x8005,16))
    return o
if __name__=='__main__':
    import tempfile; D=tempfile.TemporaryDirectory(); TMP=os.environ.get('KEEP') or D.name
    fr,video=film(); sec=-(-fr*1471.47//588)+150; blocks=int(-(-sec*588//4096)); INFO='{"name":"LaserActive Benchmark","system":"LDROM2","regionCode":"U","media":[{"name":"Disc","type":"LD","format":"NTSC CAV","sequenceNo":0,"volumeNo":0,"sideNo":0,"streams":[{"name":"Digital","type":"redbook","file":"disc.cue"},{"name":"Sound","type":"rawaudio","file":"disc.raw","channels":2},{"name":"Film","type":"rawvideo","file":"disc.qon","channels":3,"framesInLeadInRegion":0,"framesInActiveRegion":%d,"framesInLeadOutRegion":0}]}]}'%fr
    with zipfile.ZipFile(sys.argv[1],"w",zipfile.ZIP_STORED) as z:
        for n,b in (("MediaInfo.json",INFO.encode()),("disc.cue",b'FILE "disc.flac" WAVE\r\n  TRACK 01 AUDIO\r\n    INDEX 01 00:00:00\r\n'),("disc.flac",flac(blocks*4096)),("disc.raw",sound(fr)),("disc.qon",video)): i=zipfile.ZipInfo(n,(2026,1,1,0,0,0)); i.create_system=3; z.writestr(i,b)
