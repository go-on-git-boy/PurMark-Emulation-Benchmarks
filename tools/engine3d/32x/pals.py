"""pals.py STILLS_FOLDER : makes palettes.bin, the 256 colors of each of the six pages (title, FLIGHT, RACE, CROWD, BATTLE, result),
from pictures of the Dreamcast version taken every second (dreamcast-SS.png). Run once by hand; the result is kept with the source."""
import sys,glob
from PIL import Image
D=sys.argv[1]
SEC=[(1,2,3),range(5,14),range(16,24),range(27,35),range(37,46),(48,49,50)]
FIXED=[(0,0,0),(255,255,255),(255,208,64),(240,228,200),(224,112,140),(96,88,96),(56,8,20),(10,2,5)]
out=bytearray()
for k,secs in enumerate(SEC):
    im=[Image.open(f'{D}/dreamcast-{s:02d}.png').convert('RGB').resize((320,240),Image.BOX) for s in secs]
    all_=Image.new('RGB',(320,240*len(im)))
    for i,p in enumerate(im): all_.paste(p,(0,240*i))
    n=255-len(FIXED); q=all_.quantize(n,Image.Quantize.MEDIANCUT,kmeans=3); p=q.getpalette()[:n*3]
    cols=[(0,0,0)]+FIXED+[tuple(p[i*3:i*3+3]) for i in range(len(p)//3)]; cols+=[(0,0,0)]*(256-len(cols))
    for c in cols: out+=bytes(c)
open('palettes.bin','wb').write(out); print(len(out))
