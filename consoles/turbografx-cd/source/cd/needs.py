# needs.py FONT.h : needs.h, one line of letters as tiles, shown when the console has no Arcade Card
import re,sys,numpy as np
F=np.array([[int(x) for x in l.split(',')] for l in re.findall(r'\{((?:\d+,){11}\d+)\}',open(sys.argv[1]).read())]).reshape(-1,12)
a=np.zeros((16,256),int); s='THIS DISC NEEDS THE ARCADE CARD'; x=128-len(s)*7//2
for ch in s:
    for r in range(12):
        for b in range(8):
            if F[ord(ch)-32][r]>>b&1: a[r+2,x+b]=1
    x+=7
v=[int(''.join(map(str,a[y*8+k,c*8:c*8+8])),2) for y in range(2) for c in range(32) for k in range(8)]
open('needs.h','w').write('static const u8 needs[512]={%s};\n'%','.join(map(str,v)))
