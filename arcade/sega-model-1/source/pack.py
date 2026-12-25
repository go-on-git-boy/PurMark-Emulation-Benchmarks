# pack.py code.bin code.map sound.bin wave.bin OUTDIR : adds the start for the main processor and makes the archive that MAME looks for (the names of an existing set, all the content is ours)
import sys,zipfile,struct
from v60 import op12,emit,I,R
code,smap,snd,wave,out=open(sys.argv[1],"rb").read(),dict((l.split()[1],int(l.split()[0],16)) for l in open(sys.argv[2])),open(sys.argv[3],"rb").read(),open(sys.argv[4],"rb").read(),sys.argv[5]
rw0,rb,rl,bs,bz=struct.unpack("<5I",open(sys.argv[2]+".head","rb").read()); C=lambda v:('i',v,None); D=lambda a:('m',None,None,a,None); P=lambda n:('p',n)
BASE=0xfc0000; START=0xffe800; TABLE=0xfff000; S=lambda s:smap[s]; far=lambda n:b'\xe8\xf3'+S(n).to_bytes(4,"little") # a call to a fixed place
def loop(body,r): return body+bytes([0xc6,0xa0|r])+(-len(body)&0xffff).to_bytes(2,"little")
s=op12('MOV.W',C(0x40fff0),R(31),0)+op12('MOV.W',C(TABLE),R(1),0)+b'\x12\x01\xe5'+op12('MOV.W',C(0xe003),R(1),0)+b'\x12\x01\xe8' # the stack, where the table of interrupts is, rounding towards 0
s+=op12('MOV.H',C(0),D(0x680002),0)+op12('MOV.W',C(rw0),R(5),0)+op12('MOV.W',C(rb),R(6),0)+op12('MOV.W',C(rl//4+1),R(7),0)+loop(op12('MOV.W',P(5),P(6),0),7)
s+=op12('MOV.W',C(bs),R(6),0)+op12('MOV.W',C(bz//4+1),R(7),0)+loop(op12('MOV.W',C(0),P(6),0),7)
s+=far('board_main'); s+=b'\x6a\x00' # and stay
irq=START+len(s); r=I('pushm',tuple([0,1,2,3,4,5,6,7,*range(10,18),27,28,29,30])); s+=emit(r,0)+far('beat')+emit(I('popm',r.s),0)+b'\xea\xe0'
none=START+len(s); s+=b'\xea\xe0'
rom=bytearray(code.ljust(0x40000,b'\xff')); assert len(code)<=START-BASE and len(s)<0x800,"the program is too long"
rom[START-BASE:START-BASE+len(s)]=s; rom[TABLE-BASE:TABLE-BASE+0x400]=struct.pack("<256I",*[irq if i==0x41 else none for i in range(256)]); rom[-16:-9]=b'\xd6\xf3'+START.to_bytes(4,"little")+b'\xcd'
M=1<<21; H=1<<19; half=lambda b,k:b[k::2]; words=lambda b,k:b"".join(b[i:i+2] for i in range(k,len(b),4))
data=open("data.bin","rb").read().ljust(1<<20,b"\0"); bank=open("bank.bin","rb").read().ljust(4<<20,b"\0"); poly=open("poly.bin","rb").read().ljust(1<<24,b"\0"); assert (len(data),len(bank),len(poly))==(1<<20,4<<20,1<<24)
# the samples: a table of 12 bytes for each instrument, then the sounds, 8 bits
SND=[(0,112,1),(112,112,1),(224,112,1),(336,4200,0),(4536,4200,0),(8736,11200,0)]; pcm=bytearray(0x400); place=[]
for a,n,l in SND: place.append((len(pcm),n if l else n+64,0 if l else n+16)); pcm+=wave[a:a+n]+(b"" if l else bytes(64))
#        sound, attack, decay 1, decay 2, level, release
INST=[(0,15,4,4,3,8),(1,8,3,2,2,7),(2,15,5,5,4,9),(0,15,5,5,4,9),(2,14,5,5,4,8),(1,14,5,5,4,8),(3,15,0,0,0,15),(4,15,0,0,0,15),(4,15,6,6,5,10),(5,15,2,2,10,9)]
for i,(w,a,d1,d2,l,r) in enumerate(INST): p,n,lp=place[w]; pcm[i*12:i*12+12]=bytes([p>>16,p>>8&255,p&255,lp>>8,lp&255,(0x10000-n)>>8,(0x10000-n)&255,0,a<<4|d1,l<<4|d2,0xf0|r,0])
swap=lambda b:bytes(x for i in range(0,len(b),2) for x in (b[i+1],b[i])); Z=bytes; stay=bytes((0xF3,0x18,0xFE))
F=[("epr-14882.14",half(data,0)),("epr-14883.15",half(data,1)),("epr-14878a.4",bytes(rom[:0x20000])),("epr-14879a.5",bytes(rom[0x20000:]))]
for k,(a,b) in enumerate((("mpr-14880.6","mpr-14881.7"),("mpr-14884.8","mpr-14885.9"),("mpr-14886.10","mpr-14887.11"),("mpr-14888.12","mpr-14889.13"))): d=bank[k<<20:(k+1)<<20]; F+=[(a,half(d,0)),(b,half(d,1))]
for k,(a,b) in enumerate((("mpr-14890.26","mpr-14891.27"),("mpr-14892.28","mpr-14893.29"),("mpr-14894.30","mpr-14895.31"),("mpr-14896.32","mpr-14897.33"))): d=poly[k<<22:(k+1)<<22]; F+=[(a,words(d,0)),(b,words(d,2))]
F+=[("epr-14870a.7",swap(snd.ljust(0x20000,b"\0"))),("mpr-14873.32",bytes(pcm).ljust(M,b"\0")),("mpr-14876.4",Z(M)),("315-5573.bin",Z(0x2000)),("315-5571.bin",Z(0x2000)),("315-5572.bin",Z(0x2000)),("93c45.bin",Z(0x80)),("epr-14869.25",stay.ljust(1<<16,b"\0")),("epr-15112.17",stay.ljust(0x20000,b"\0"))]
F+=[(n,Z(0x20000)) for n in ("opr14742.bin","opr14743.bin","opr-14744.58","opr-14745.59","opr-14746.62","opr-14747.63","opr14748.bin")]+[(n,Z(H)) for n in ("mpr-14898.39","mpr-14899.40","mpr-14900.41","mpr-14901.42")]
# names that older versions of MAME ask for
F+=[(n,Z(0x20000)) for n in ("opr14744.bin","opr14745.bin","opr14746.bin","opr14747.bin")]+[("mpr-14879.33",Z(M)),("vr-tgp.bin",Z(0x2000)),("vr_defaults.nv",Z(0x100))]
with zipfile.ZipFile(out+"/vr.zip","w",zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for n,b in F: i=zipfile.ZipInfo(n,(2026,12,24,0,0,0)); i.compress_type=zipfile.ZIP_DEFLATED; i.external_attr=0o644<<16; z.writestr(i,b)
