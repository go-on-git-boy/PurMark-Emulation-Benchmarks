# build.py OUT.mcr : the game on a memory card, and beside it pocketstation.bin, our start program for emulators.
# Needs python3, numpy, gcc and gcc-arm-none-eabi. SHOW=folder also writes the pictures the console should show
# there (shown.raw, a byte a point). NOMUSIC=1: the farts alone,
# to measure their loudness.
import sys,os,subprocess,tempfile,shutil
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); sys.dont_write_bytecode=True
import numpy as np
import art
TITLE_PICS=128; PICS=art.SCENE_PICS; ALL=TITLE_PICS+4*PICS
RATE=1998848/250                   # samples of sound a second
AMP_STEP=13; OCTAVES=2             # loudness of one step; the riff is played two octaves higher: the speaker is tiny
def sound():
    N=np.load(art.show_dir()+"/notes.npz"); f,a,noise,va=N["f"],N["a"],N["noise"],N["va"]
    song=[]; drum=[]; fart=[]
    for n in range(ALL):
        t=n/32; s=min(2999,int(t*60)); k=min(599,int(t*12))
        for v in range(3):
            loud=float(a[v,s]); step=0 if loud<.0035 else max(2,min(6,int(round(loud/.0065))+1))
            inc=int(round(float(f[v,k])*2**OCTAVES*65536/RATE))&0x1FFF
            song.append(step<<13|inc)
        d=float(noise[s]); drum.append(0 if d<.008 else min(60,int(d*2200)))
        # the farts follow the microphone's voice, and stay at least 9 dB under the music of their moment
        m=float(va[s]); rms=(sum((AMP_STEP*(x>>13))**2 for x in song[-3:])+drum[-1]**2)**.5
        fart.append(0 if m<.03 else min(24,10+int(m*50),int(rms*.3)))
    if os.environ.get("NOMUSIC"): song=[0]*len(song); drum=[0]*len(drum)          # the farts alone, to measure them
    return song,drum,fart
def arr(t,name,v): return f"static const {t} {name}[{len(v)}]={{{','.join(str(int(x)) for x in v)}}};\n"
def header():
    out="".join(f"#define S_{n} {i}\n" for i,n in enumerate(art.NAMES))
    sp=[]; bits=[]
    for n in art.NAMES:
        r=art.SPR[n]; sp.append("{%d,%d,%d}"%(len(r[0]),len(r),len(bits)))
        for row in r:
            bits.append(sum(0x80000000>>i for i,c in enumerate(row) if c!="."))
            bits.append(sum(0x80000000>>i for i,c in enumerate(row) if c=="X"))
    out+=f"static const Spr SPRITES[{len(sp)}]={{{','.join(sp)}}};\n"+f"static const u32 BITS[{len(bits)}]={{{','.join(hex(b)+'u' for b in bits)}}};\n"
    for n,v in art.tables().items():
        assert all(-128<=x<=127 for x in v),n
        out+=arr("s8" if n!="r_order" else "u8",n,v)
    L=art.LETTERS
    out+=arr("u8","FONT",[v for c in L for v in art.FONT[c]])
    out+=f"#define DIGIT0 {L.index('0')}\n#define HEXA {L.index('A')}\n"
    def txt(name,s): return arr("u8",name,[L.index(c) for c in s]+[255])
    for w in ("POCKET","STATION","YOU","HAVE","BEEN","MEASURED","RIGHT","WRONG","V3"): out+=txt("T_"+w,w)
    for w in ("FLIGHT","RACE","CROWD","BATTLE"): out+=txt("N_"+w,w)
    out+="static const u8*const NAMES_[4]={N_FLIGHT,N_RACE,N_CROWD,N_BATTLE};\n"
    song,drum,fart=sound()
    out+=arr("u16","SONG",song)+arr("u8","DRUM",drum)+arr("u8","FART",fart)
    out+=arr("u8","REV",[int(f"{v:08b}"[::-1],2) for v in range(256)])
    out+=f"#define SCENE_PICS {PICS}\n#define TITLE_PICS {TITLE_PICS}\n#define AMP_STEP {AMP_STEP}\n#define FART_INC {int(round(70*65536/RATE))}\n"
    return out
def icon(d):
    r=["......X..X......",".....XX..XX.....",".....X.XX.X....." ]
    r=["................",".X............X.",".XX..........XX.",".X.X........X.X.",".X..XXXXXXXX..X.",
       "XXXXXXXXXXXXXXXX","X.X.X.X.X.X.X.X.","XXXXXXXXXXXXXXXX",".X............X.",".X.XXXX..XXXX.X.",
       ".X..XX....XX..X.",".X.....XX.....X.",".X....X.X.X...X.","..X..........X..","...XXXXXXXXXX...","................"]
    open(d+"/icon4.bin","wb").write(bytes((1 if r[y][x]=="X" else 2)|(1 if r[y][x+1]=="X" else 2)<<4 for y in range(16) for x in range(0,16,2)))
    open(d+"/icon1.bin","wb").write(b"".join(sum(1<<x for x in range(32) if r[y//2][x//2]=="X").to_bytes(4,"little") for y in range(32)))
def main(out):
    out=os.path.realpath(out); T=tempfile.mkdtemp()
    def run(*c): return subprocess.run(c,check=True,capture_output=True,text=True,cwd=T).stdout
    open(T+"/gen.h","w").write(header()); shutil.copy(H+"/game.c",T)
    run("gcc","-O1","-DHOST","-DCHECK=0","game.c","-o","host")
    check=run("./host").strip()
    run("gcc","-O1","-DHOST",f"-DCHECK=0x{check}u","game.c","-o","host"); run("./host","shown.raw")          # the pictures, result pages too
    icon(T)
    A=["-mcpu=arm7tdmi","-nostdlib"]
    run("arm-none-eabi-gcc",*A,"-mthumb","-mthumb-interwork","-O2","-ffreestanding","-fno-jump-tables","-fno-tree-loop-distribute-patterns","-fno-common",f"-DCHECK=0x{check}u","-c","game.c","-o","game.o")
    run("arm-none-eabi-gcc",*A,"-I"+T,"-c",H+"/start.S","-o","start.o")
    run("arm-none-eabi-gcc",*A,"-T",H+"/ps.ld","start.o","game.o","-L"+os.path.dirname(run("arm-none-eabi-gcc",*A,"-mthumb","-mthumb-interwork","-print-libgcc-file-name").strip()),"-lgcc","-o","game.elf")
    run("arm-none-eabi-objcopy","-O","binary","-j",".text","game.elf","game.bin")
    run("arm-none-eabi-gcc",*A,"-Wl,-Ttext=0x04000000","-Wl,-e0",H+"/rom.S","-o","rom.elf"); run("arm-none-eabi-objcopy","-O","binary","rom.elf","rom.bin")
    print(run(sys.executable,"-B",H+"/card.py",T+"/game.bin",T+"/rom.bin",out).strip(),"check",check)
    open(H+"/check.txt","w").write(check+"\n")
    if os.environ.get("SHOW"): shutil.copy(T+"/shown.raw",os.environ["SHOW"]); shutil.copy(T+"/game.elf",os.environ["SHOW"])
    shutil.rmtree(T)
main(sys.argv[1])
