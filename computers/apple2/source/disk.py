# disk.py OUT BOOT GAME : a disc image (140 KB, sectors in the order called "DOS", .do). Sectors are filled in the order boot.s asks for them
import sys
out,boot,game=sys.argv[1:]; d=bytearray(143360); b=open(boot,'rb').read(); g=open(game,'rb').read(); assert len(b)==256
LOG=[0,7,14,6,13,5,12,4,11,3,10,2,9,1,8,15] # place on the track -> number in the image
order=list(range(0,16,2))+list(range(1,16,2)); d[:256]=b; n=1
for i in range(0,len(g),256):
    a=(n//16*16+LOG[order[n%16]])*256; s=g[i:i+256]; d[a:a+len(s)]=s; n+=1
open(out,'wb').write(d)
