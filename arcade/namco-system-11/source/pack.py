# pack.py 11|12 boot.raw game.raw sub.bin OUTDIR : sounds and the archives MAME looks for
import sys,zipfile,struct,math
import numpy as np
B,boot,game,sub,out=int(sys.argv[1]),open(sys.argv[2],"rb").read(),open(sys.argv[3],"rb").read(),open(sys.argv[4],"rb").read(),sys.argv[5]
R=np.random.default_rng(5)
def waves(): # the sounds of the PlayStation version as plain samples of 8 bit
    t=np.arange(112*4); w=2*math.pi/112; u=np.arange(4200)/22050
    s=[sum(np.sin(t*w*k)/k for k in range(1,14))*9000,(np.sin(t*w)+.5*np.sin(2*t*w)+.3*np.sin(3*t*w+1))*14000,np.where(t%112<40,14000,-14000)*1.,
       np.sin(2*math.pi*(50*u+60*(1-np.exp(-u*30))/30))*28000*np.exp(-u*18),R.uniform(-1,1,4200)*22000*np.exp(-u*22),R.uniform(-1,1,11200)*24000*np.exp(-np.arange(11200)/3000)]
    at=[0]; d=b""
    for v in s: d+=np.clip(np.round(v/28000*127),-127,127).astype(np.int8).tobytes(); at.append(len(d))
    return d,at
if sys.argv[5]=="-": d,at=waves(); print("static const u32 wave_at[]={"+",".join(map(str,at))+"};"); sys.exit()
def put(name,files):
    with zipfile.ZipFile(f"{out}/{name}.zip","w",zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for n,b in files: i=zipfile.ZipInfo(n,(2026,12,24,0,0,0)); i.compress_type=zipfile.ZIP_DEFLATED; i.external_attr=0o644<<16; z.writestr(i,b)
assert len(boot)<0xFFC; game+=bytes(-len(game)%4); prog=boot.ljust(0xFFC,b"\0")+struct.pack("<I",len(game))+game; d,_=waves()
if B==11:
    prog=prog.ljust(1<<21,b"\xff"); assert len(prog)==1<<21; z=bytes(1<<21); r="tes1rom"
    # the program of the small processor, in its own memory at 0xC000: see sub11 in the notes of the source
    c=bytes.fromhex("78 C230 A20000 8E0240 EC0040 F0FB BD0041 A8 BD0241 990020 8A 18 690400 29FF0F AA 80E6".replace(" ","")); mcu=c.ljust(0x3FFE,b"\0")+struct.pack("<H",0xC000); mcu=mcu[:0x4000]
    # every name that some year's MAME has asked for
    put("namcoc76",[("c76.bin",mcu)])
    put("tekken2",[(n+x,b) for x,b,N in ((".2l",prog[0::2],"tes2verd tes3verd tes3verb"),(".2j",prog[1::2],"tes2verd tes3verd tes3verb"),(".2k",bytes(1<<20),"tes1verd tes3verd tes1verb"),(".2f",bytes(1<<20),"tes1verd tes3verd tes1verb")) for n in N.split()]+[("c76.bin",mcu)]+[(r+n,z) for n in ("0l.ic6","0u.ic5","1l.ic8","1u.ic3","2l.ic7","2u.ic4","3l.ic9","3u.ic1")]+[("tes1sprog.6d",bytes(1<<18)),("tes1wave.8k",d.ljust(1<<22,b"\0"))])
else:
    prog=prog.ljust(1<<22,b"\xff"); z=bytes(1<<22); sub=sub.ljust(1<<19,b"\0"); sub=bytes(b for i in range(0,len(sub),2) for b in (sub[i+1],sub[i]))
    put("tekken3",[(n+x,b) for x,b in ((".2e",prog[0::2]),(".2j",prog[1::2])) for n in ("tet2vere1","tet1vere")]+[("tet1rom"+n,z) for n in ("0l.6","0u.9","1l.7","1u.10","2l.8","2u.11")]+[("tet1fl3l.12",bytes(1<<21)),("tet1fl3u.13",bytes(1<<21)),("tet1vere.11s",sub),("tet1verb.11s",sub),("tet1wave0.5",d.ljust(1<<22,b"\0")),("tet1wave1.4",z)])
