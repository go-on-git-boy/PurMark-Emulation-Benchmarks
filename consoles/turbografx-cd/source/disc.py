# disc.py 1 : writes disc.h, which says where everything lies on the disc. disc.py 2 OUT.cue : makes the disc
import sys,os,struct
from ecc import raw
DATA=450; d=open("data.bin","rb").read(); BANKS=4+-(-(len(d)+2)//8192); BASE=0x68; assert BANKS<=24
film=open("film.bin","rb").read()[128:]; FILMS=len(film)//4096; FILM=DATA+3+BANKS*4; END=FILM+FILMS*2+150; MUSIC=END+150
if sys.argv[1]=="1":
    open("disc.h","w").write("/* made by disc.py : places on the disc in sectors, and the memory the game lies in */\n"+"".join(f"#define {k} {v}\n" for k,v in dict(DATA=DATA,BANKS=BANKS,BASE=BASE,FILM=FILM,FILMS=FILMS,MUSIC=MUSIC).items())); print("banks",BANKS,"film at",FILM,"music at",MUSIC); sys.exit()
p=open("game.bin","rb").read(); assert len(p)==32768; g=p[24576:]+p[:24576]+d; g+=bytes(BANKS*8192-2-len(g)); g+=struct.pack("<H",-sum(struct.unpack(f"<{len(g)//2}H",g))&0xFFFF)
load=open("load.bin","rb").read(); assert len(load)==2048
text=b"This track holds a program for the TurboGrafx-CD / PC Engine CD, made at home: a benchmark. It isn't made or approved by the makers of the console. Don't play it as music.\r\n"
# what the console's own system card looks for: where the program is, how long, where to and where it starts, the pages of memory, and the mark of a program disc
ipl=bytes((0,0,2,1))+struct.pack("<HH",0x4000,0x4000)+bytes((0,1,2,3,4,0))+bytes(18)+b"PC Engine CD-ROM SYSTEM\0"
sec=[text,ipl,load]+[g[i:i+2048] for i in range(0,len(g),2048)]+[film[i:i+2048] for i in range(0,len(film),2048)]+[b""]*150
cue=sys.argv[2]; name=os.path.splitext(cue)[0]+".bin"; m=open("music.raw","rb").read(); assert DATA+len(sec)==END
with open(name,"wb") as f:
    f.write(bytes(2352*300)); [f.write(raw(300+i,b"")) for i in range(150)]; [f.write(raw(DATA+i,s)) for i,s in enumerate(sec)]; f.write(bytes(2352*150)); f.write(m)
t=lambda s:f"{s//4500:02d}:{s//75%60:02d}:{s%75:02d}"
open(cue,"w",newline="\r\n").write(f'FILE "{os.path.basename(name)}" BINARY\n  TRACK 01 AUDIO\n    INDEX 01 00:00:00\n  TRACK 02 MODE1/2352\n    INDEX 00 {t(300)}\n    INDEX 01 {t(DATA)}\n  TRACK 03 AUDIO\n    INDEX 00 {t(END)}\n    INDEX 01 {t(MUSIC)}\n')
print("disc",MUSIC+len(m)//2352,"sectors")
