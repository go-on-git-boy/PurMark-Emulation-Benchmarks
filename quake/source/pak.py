import os,struct,sys
w,o=sys.argv[1:]; d=b''; e=b''; n=0
for r,ds,fs in os.walk(w):
    ds.sort()
    for f in sorted(fs):
        p=os.path.relpath(os.path.join(r,f),w)
        if not p.endswith(('.bsp','.mdl','.wav','.lmp','.wad','.dat','.rc','.cfg')) or p=='bench.wad': continue
        b=open(os.path.join(r,f),'rb').read(); e+=struct.pack('<56sii',p.encode(),12+len(d),len(b)); d+=b; n+=1
open(o,'wb').write(b'PACK'+struct.pack('<ii',12+len(d),len(e))+d+e); print(n,'files',len(d)//1024,'KB')
