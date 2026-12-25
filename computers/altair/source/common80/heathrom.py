# heathrom.py FOLDER H8|H89 : builds the start files of our own with z88dk and puts them where MAME looks for the maker's
import sys,os,subprocess as sp,tempfile,io,contextlib
H=os.path.dirname(os.path.abspath(__file__)); K=[H+x for x in ("/../common","/../../common") if os.path.exists(H+x+"/letters.py")][0]; C=[H+x for x in ("","/../common80","/../../common80") if os.path.exists(H+x+"/heathterm.asm")][0]; sys.path.insert(0,K)
with contextlib.redirect_stdout(io.StringIO()): from letters import L
def asm(f,cpu,*a):
    d=tempfile.mkdtemp(); sp.check_call([os.environ.get("Z88DK","/tmp/nixz88dk")+"/bin/z88dk-z80asm","-b","-m"+cpu,*a,"-o="+d+"/x.bin","-O="+d,C+"/"+f]); return open(d+"/x.bin","rb").read()
def put(d,n,b,size): os.makedirs(R+"/"+d,exist_ok=True); open(R+"/"+d+"/"+n,"wb").write(b+bytes(size-len(b)))
R=sys.argv[1]; t=asm("heathterm.asm","z80"); f=bytearray(2048)
for c in range(33,91):
    for i,h in enumerate(L[chr(c)].split()): f[c*16+1+i]=int(h,16)<<1
f[0x5F*16+9]=255
for d in ("heath_tlb","h19"): put(d,"2732_444-46_h19code.u437",t,4096); put(d,"2716_444-29_h19font.u420",bytes(f),2048); put(d,"2716_444-37_h19keyb.u445",b"",2048)
put("mm5740","mm5740aac.ic1",b"",450)
if sys.argv[2]=="H8": put("h8_cpu_8080","2708_444-13_pam8.rom",asm("heathstart.asm","8080","-DPORT_=0xF0","-DACK_=0xF0"),1024)
else:
    b=asm("heathstart.asm","z80","-DPORT_=0xF2","-DACK_=2"); put("h89","2732_444-142_mtr90.u518",b,4096); put("h89","2716_444-19_h17.u520",b"",2048); put("h89bus_io_decoder_444_61","444-61.u550",b"",256)
