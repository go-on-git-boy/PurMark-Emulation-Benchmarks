# run.py FOLDER SECONDS OUT : runs the game in SIMH in a terminal of 80 by 24 and writes one picture for each second. Needs pyte and pillow
import sys,os,pty,time,select,fcntl,termios,struct,pyte
from PIL import Image,ImageDraw,ImageFont
d,sec,out=sys.argv[1],float(sys.argv[2]),sys.argv[3]; os.makedirs(out,exist_ok=True); F=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",13)
pid,fd=pty.fork()
if pid==0: os.chdir(d); os.environ["TERM"]="xterm"; os.execvp("pdp11",["pdp11","h11.ini"])
fcntl.ioctl(fd,termios.TIOCSWINSZ,struct.pack("HHHH",24,80,0,0)); s=pyte.Screen(80,24); st=pyte.ByteStream(s); t0=time.time(); n=0; T=0; log=open(out+"/raw","wb"); ch=[]
while time.time()-t0<sec:
    r,_,_=select.select([fd],[],[],0.05)
    if r:
        try: b=os.read(fd,65536)
        except OSError: break
        log.write(b); st.feed(b); T+=len(b)
        for y,m in ((19,"FLIGHT"),(19,"RACE"),(19,"CROWD"),(19,"BATTLE"),(12,"SCORE"),(11,"SCORE"),(13,"SCORE")):
            if m not in ch and m in s.display[y][:20]: ch.append(m); print(m,round(time.time()-t0,2),flush=True)
    if time.time()-t0>n:
        i=Image.new("RGB",(640,24*15)); g=ImageDraw.Draw(i); [g.text((0,y*15),l,font=F,fill=(80,255,120)) for y,l in enumerate(s.display)]; i.save(f"{out}/{n}.png"); open(f"{out}/{n}.txt","w").write("\n".join(l.rstrip() for l in s.display)); n+=1
os.kill(pid,9); print("letters",T); print("\n".join(l.rstrip() for l in s.display))
