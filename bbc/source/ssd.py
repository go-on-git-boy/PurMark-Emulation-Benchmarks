# ssd.py OUT.ssd TITLE [NAME=FILE[:LOAD[:EXEC]]]... : makes an Acorn DFS disc image; !BOOT is run with *EXEC (OPT 4,3) or, with RUNBOOT=1, *RUN (OPT 4,2)
import sys,os
out,title=sys.argv[1:3]; files=[]
for a in sys.argv[3:]:
    n,r=a.split('=',1); p=r.split(':'); d=open(p[0],'rb').read()
    load=int(p[1],16) if len(p)>1 else 0; ex=int(p[2],16) if len(p)>2 else load
    files.append((n,d,load,ex))
img=bytearray(80*10*256); t=title.ljust(12)[:12].encode()
img[0:8]=t[:8]; img[256:260]=t[8:]
opt=2 if os.environ.get('RUNBOOT') else 3
img[260]=0; img[261]=len(files)*8; img[262]=(opt<<4)|(800>>8); img[263]=800&255
s=2; ent=[]
for n,d,l,e in files:
    ent.append((n,l,e,len(d),s)); img[s*256:s*256+len(d)]=d; s+=(len(d)+255)//256
assert s<=800
# the catalogue lists the last file on the disc first
for i,(n,l,e,z,st) in enumerate(reversed(ent)):
    o=8+i*8; img[o:o+7]=n.ljust(7).encode(); img[o+7]=ord('$')
    o+=256; img[o:o+8]=bytes([l&255,l>>8&255,e&255,e>>8&255,z&255,z>>8&255,(e>>16&3)<<6|(z>>16&3)<<4|(l>>16&3)<<2|st>>8,st&255])
open(out,'wb').write(img)
