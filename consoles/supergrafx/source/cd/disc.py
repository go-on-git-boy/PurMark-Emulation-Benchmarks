# disc.py 1 DATA : writes disc.h, which says where everything lies on the disc. disc.py 2 DATA GAME.BIN MUSIC.RAW OUT.cue : makes the disc
import sys,os,struct,pickle
from ecc import raw
D=sys.argv[2]; st=open(D+"/stream.bin","rb").read(); big=open(D+"/big.bin","rb").read(); I=pickle.load(open(D+"/info","rb"))
BASE=0x68; BANKS=8; assert len(st)<=5*8192,len(st); DATA=450; CARD=DATA+3+BANKS*4; CARDS=len(big)//2048; FIRST=-(-I["first"]//2048); END=CARD+CARDS+150; MUSIC=END+150
def su(b):
    s=t=0
    for v in b: v+=s; s=v&255; t=(t+s+(v>>8))&255
    return t<<8|s
if sys.argv[1]=="1":
    open("disc.h","w").write("/* made by disc.py : places on the disc in sectors, the memory the game lies in, sums of what is loaded */\n"+"".join(f"#define {k} {v}\n" for k,v in dict(DATA=DATA,BANKS=BANKS,BASE=BASE,CARD=CARD,CARDS=CARDS,FIRST=FIRST,MUSIC=MUSIC,SUM1=su(big[:FIRST*2048]),SUM2=su(big[FIRST*2048:])).items())); print("sectors for the Arcade Card",CARDS,"title",FIRST,"music at",MUSIC); sys.exit()
p=open(sys.argv[3],"rb").read(); assert len(p)==24576; g=p[16384:]+p[:16384]+st; g+=bytes(BANKS*8192-len(g))
load=open("load.bin","rb").read(); assert len(load)==2048
text=b"This track holds a program for the TurboGrafx-CD / PC Engine CD, made at home: a benchmark. It isn't made or approved by the makers of the console. Don't play it as music.\r\n"
# what the console's own system card looks for: where the program is, how long, where to and where it starts, the pages of memory, and the mark of a program disc
ipl=bytes((0,0,2,1))+struct.pack("<HH",0x4000,0x4000)+bytes((0,1,2,3,4,0))+bytes(18)+b"PC Engine CD-ROM SYSTEM\0"
sec=[text,ipl,load]+[g[i:i+2048] for i in range(0,len(g),2048)]+[big[i:i+2048] for i in range(0,len(big),2048)]+[b""]*150
cue=sys.argv[5]; name=os.path.splitext(cue)[0]+".bin"; m=open(sys.argv[4],"rb").read(); assert DATA+len(sec)==END
with open(name,"wb") as f:
    f.write(bytes(2352*300)); [f.write(raw(300+i,b"")) for i in range(150)]; [f.write(raw(DATA+i,s)) for i,s in enumerate(sec)]; f.write(bytes(2352*150)); f.write(m)
t=lambda s:f"{s//4500:02d}:{s//75%60:02d}:{s%75:02d}"
open(cue,"w",newline="\r\n").write(f'FILE "{os.path.basename(name)}" BINARY\n  TRACK 01 AUDIO\n    INDEX 01 00:00:00\n  TRACK 02 MODE1/2352\n    INDEX 00 {t(300)}\n    INDEX 01 {t(DATA)}\n  TRACK 03 AUDIO\n    INDEX 00 {t(END)}\n    INDEX 01 {t(MUSIC)}\n')
print("disc",MUSIC+len(m)//2352,"sectors")
