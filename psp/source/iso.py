# iso.py EBOOT.elf OUT.iso NAME ID : the smallest disc a PSP starts from
import struct,sys
S=2048
def sfo(d):
    k=b'';v=b'';ix=b''
    for n in sorted(d):
        x=d[n]; b=struct.pack('<I',x) if isinstance(x,int) else x.encode()+b'\0'; m=4 if isinstance(x,int) else {'TITLE':128,'DISC_ID':16,'CATEGORY':4}.get(n,8)
        ix+=struct.pack('<HHIII',len(k),0x404 if isinstance(x,int) else 0x204,len(b),m,len(v)); k+=n.encode()+b'\0'; v+=b.ljust(m,b'\0')
    k=k.ljust((len(k)+3)&~3,b'\0'); n=len(d); return b'\0PSF'+struct.pack('<IIII',0x101,20+16*n,20+16*n+len(k),n)+ix+k+v
both=lambda x:struct.pack('<I',x)+struct.pack('>I',x)
h16=lambda x:struct.pack('<H',x)+struct.pack('>H',x)
def rec(name,lba,size,d): r=both(lba)+both(size)+bytes([126,12,23,0,0,0,0])+bytes([2 if d else 0,0,0])+h16(1)+bytes([len(name)])+name; r+=b'\0' if len(name)%2==0 else b''; return bytes([len(r)+2,0])+r
elf,out,title,did=sys.argv[1:]
files={'UMD_DATA.BIN':(did[:4]+'-'+did[4:]+'|0123456789ABCDEF|0001|G').encode(),'PSP_GAME/PARAM.SFO':sfo({'BOOTABLE':1,'CATEGORY':'UG','DISC_ID':did,'DISC_NUMBER':1,'DISC_TOTAL':1,'DISC_VERSION':'1.00','PARENTAL_LEVEL':1,'PSP_SYSTEM_VER':'6.60','REGION':0x8000,'TITLE':title}),'PSP_GAME/SYSDIR/EBOOT.BIN':open(elf,'rb').read()}
files['PSP_GAME/SYSDIR/BOOT.BIN']=files['PSP_GAME/SYSDIR/EBOOT.BIN']
dirs=['','PSP_GAME','PSP_GAME/SYSDIR']; at={d:20+i for i,d in enumerate(dirs)}; nxt=24; pos={}
for f in files: pos[f]=nxt; nxt+=(len(files[f])+S-1)//S
img=bytearray(nxt*S)
par=lambda p:p.rsplit('/',1)[0] if '/' in p else ''
for d in dirs:
    b=rec(b'\0',at[d],S,1)+rec(b'\1',at[par(d)],S,1)
    for x in sorted([y for y in dirs if y and par(y)==d]+[f for f in files if par(f)==d]): b+=rec(x.rsplit('/',1)[-1].encode(),at[x],S,1) if x in at else rec(x.rsplit('/',1)[-1].encode(),pos[x],len(files[x]),0)
    img[at[d]*S:at[d]*S+len(b)]=b
for f in files: img[pos[f]*S:pos[f]*S+len(files[f])]=files[f]
def pt(e):
    b=b''
    for i,d in enumerate(dirs): n=d.rsplit('/',1)[-1].encode() or b'\0'; b+=bytes([len(n),0])+struct.pack(e+'IH',at[d],max(1,dirs.index(par(d))+1))+n+(b'\0' if len(n)%2 else b'')
    return b
p=pt('<'); q=pt('>'); img[18*S:18*S+len(p)]=p; img[19*S:19*S+len(q)]=q
v=bytearray(S); v[0:7]=b'\1CD001\1'; v[8:40]=b'PSP GAME'.ljust(32); v[40:72]=title.encode().ljust(32)[:32]; v[80:88]=both(nxt); v[120:124]=h16(1); v[124:128]=h16(1); v[128:132]=h16(S); v[132:140]=both(len(p)); v[140:144]=struct.pack('<I',18); v[148:152]=struct.pack('>I',19); r=rec(b'\0',20,S,1); v[156:156+len(r)]=r; v[190:813]=b' '*623; v[813:881]=(b'0'*16+b'\0')*4; v[881]=1; img[16*S:17*S]=v
t=bytearray(S); t[0:7]=b'\xffCD001\1'; img[17*S:18*S]=t; open(out,'wb').write(img)
