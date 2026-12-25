# gen.py : all pictures and tables of the game: assets.h, assets.bin
from lib import *
import lib
# ==== letters
F=[list(map(int,x.split(","))) for x in re.findall(r"^\{([\d,]+)\}",subprocess.run([sys.executable,"letters.py"],capture_output=True,text=True).stdout.replace("font[64][12]={{","\n{"),re.M)]
def letter(f): # 12 high, with a shadow
    a=np.zeros((14,9),int)
    for y,v in enumerate(f):
        for x in range(8):
            if v>>x&1: a[y+1,x+1]=2
    for y,v in enumerate(f):
        for x in range(8):
            if v>>x&1: a[y,x]=1
    return a[:12,:8]
LT=[letter(f) for f in F]; Z=np.zeros((2,8),int)
L3=lambda b:bytes(v|(0x30 if v<16 else 0)|(3 if v&15==0 else 0) for v in b)
data("letters",b"".join(pack(np.where(l[1:9]>0,l[1:9],0)) for l in LT)); data("halves",b"".join(pack(np.concatenate([np.zeros((4,8),int),l[1:5]])) for l in LT)+b"".join(pack(np.concatenate([l[5:9],np.zeros((4,8),int)])) for l in LT))
exec(open('pages.py').read()); pages()
data("letters_dark",L3(blob[0:6144]))
exec(open('flight.py').read()); flight()
exec(open('race.py').read()); race()
exec(open('crowd.py').read()); crowd()
exec(open('battle.py').read()); battle()
# ==== tables
arr("sine","s16",[round(16384*math.sin(i*math.pi/512)) for i in range(1280)]); H[-1]=H[-1].replace("static ","") # the assembler wants it too
open("assets.bin","wb").write(blob); open("assets.h","w").write("\n".join(H)+"\n"); print(len(blob),'bytes')
