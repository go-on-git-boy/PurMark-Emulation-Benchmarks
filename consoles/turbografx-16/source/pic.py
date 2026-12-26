# pic.py W H OUT.png [COLS] < raw rgba
import sys,numpy as np; from PIL import Image
W,H=int(sys.argv[1]),int(sys.argv[2]); a=np.frombuffer(sys.stdin.buffer.read(),'u1').reshape(-1,H,W,4)[...,:3]; c=int(sys.argv[4]) if len(sys.argv)>4 else 4; n=len(a); r=-(-n//c)
o=np.zeros((r*H,c*W,3),'u1')
for i in range(n): o[i//c*H:i//c*H+H,i%c*W:i%c*W+W]=a[i]
Image.fromarray(o).save(sys.argv[3])
