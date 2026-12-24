#!/usr/bin/env python3
"""disc.py ROM OUTFOLDER: writes cdimono1.zip (the start program under the names the emulators ask for) and the disc, a CHD file with one small data track of our own"""
import sys,struct,hashlib,zipfile
rom=open(sys.argv[1],'rb').read(); out=sys.argv[2]; assert len(rom)<=0x80000,len(rom)
rom=rom.ljust(0x80000,b'\xff')
none=b'This is an empty file of the CD-i engine benchmark. It only holds the place of a part the emulator does not run.\n'
z=zipfile.ZipFile(out+'/cdimono1.zip','w',zipfile.ZIP_DEFLATED,compresslevel=9)
def add(n,d): i=zipfile.ZipInfo(n,(2026,12,24,0,0,0)); i.compress_type=zipfile.ZIP_DEFLATED; i.external_attr=0o644<<16; z.writestr(i,d)
add('cdi200.rom',rom)
for n in('zx405037p__cdi_servo_2.1__b43t__llek9215.mc68hc705c8a_withtestrom.7201','zx405042p__cdi_slave_2.0__b43t__zzmk9213.mc68hc705c8a_withtestrom.7206'): add(n,none.ljust(0x2000,b'\0'))
z.close()
# disc: 304 blocks of 2352+96 bytes, 8 to a piece, kept unpacked
N=304; UNIT=2448; HB=UNIT*8; text=b'CD-i engine benchmark. The program is in cdimono1.zip; this disc only has to be there. '
def sector(i):
    m=i+150; b=lambda v:(v//10)<<4|v%10; h=b'\0'+b'\xff'*10+b'\0'+bytes((b(m//4500),b(m//75%60),b(m%75),1)); return h+(text*24)[:2048]+b'\0'*288+b'\0'*96
raw=b''.join(sector(i) for i in range(N)); hunks=len(raw)//HB
meta=b'TRACK:1 TYPE:MODE1_RAW SUBTYPE:NONE FRAMES:%d PREGAP:0 PGTYPE:MODE1 PGSUB:RW POSTGAP:0\0'%N
mapo=124; metao=mapo+hunks*4; first=(metao+16+len(meta)+HB-1)//HB
sha=hashlib.sha1(raw).digest(); whole=hashlib.sha1(sha+b'CHT2'+hashlib.sha1(meta).digest()).digest()
hd=b'MComprHD'+struct.pack('>II',124,5)+b'\0'*16+struct.pack('>QQQII',len(raw),mapo,metao,HB,UNIT)+sha+whole+b'\0'*20
mp=b''.join(struct.pack('>I',first+i) for i in range(hunks))
d=hd+mp+struct.pack('>4sIQ',b'CHT2',1<<24|len(meta),0)+meta; open(out+'/CD-i Engine Benchmark.chd','wb').write(d.ljust(first*HB,b'\0')+raw)
