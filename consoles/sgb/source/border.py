# border.py : the Dreamcast's result page (the mouth) as the Super Game Boy's frame: 32 x 28 cells, 3 palettes of 15 colours, at most 255 tiles; then the palettes and cell colours of the six pages. Writes sgb.bin (6 blocks of 4096 bytes)
import numpy as np
a=np.fromfile('border.raw',np.uint8).reshape(224,256,3).astype(float); a[a.sum(2)==0]=(170,84,96); a*=(.72,.6,.5) # as dark as the mouth is on the Dreamcast
a[:,128:]=a[:,127::-1] # both halves the same, so that the tiles are enough
win=np.zeros((28,32),bool); win[5:23,6:26]=1
C=a.reshape(28,8,32,8,3).swapaxes(1,2); idx=[(y,x) for y in range(28) for x in range(16) if not win[y,x]]; cells=np.array([C[y,x] for y,x in idx]) # n,8,8,3
px=cells.reshape(-1,3); pal,cnt=np.unique((px*31/255+.5).astype(int),axis=0,return_counts=True); print('border colours',len(pal))
R=np.random.default_rng(1); cen=pal[np.argsort(-cnt)[:15]].astype(float)
if len(pal)>15:
    for _ in range(30): b=((pal[:,None]-cen[None])**2).sum(2).argmin(1); cen=np.array([np.average(pal[b==k],axis=0,weights=cnt[b==k]) if (b==k).any() else cen[k] for k in range(len(cen))])
cen=np.rint(cen).astype(int); q=((cells[...,None,:]*31/255-cen)**2).sum(-1).argmin(-1)+1 # n,8,8
tiles=[np.zeros((8,8),int)]; at={}; key={tiles[0].tobytes():0}
for (y,x),t in zip(idx,q):
    for f,v in ((0,t),(0x4000,t[:,::-1]),(0x8000,t[::-1]),(0xC000,t[::-1,::-1])):
        if v.tobytes() in key: at[y,x]=key[v.tobytes()]|f; break
    else: key[t.tobytes()]=len(tiles); at[y,x]=len(tiles); tiles.append(t)
print('border tiles',len(tiles)); assert len(tiles)<=256,len(tiles)
def snes(t): return bytes(int(''.join(str(v>>p&1) for v in t[r]),2) for P in ((0,1),(2,3)) for r in range(8) for p in P)
T=b''.join(map(snes,tiles)).ljust(8192,b'\0'); M=np.zeros((32,32),'<u2')
for (y,x),v in at.items(): M[y,x]=v|4<<10; M[y,31-x]=(v^0x4000)|4<<10
w=lambda c:int(c[0])|int(c[1])<<5|int(c[2])<<10
P=np.zeros(64,'<u2'); P[1:1+len(cen)]=[w(c) for c in cen]
PAL=np.zeros((512,4),'<u2'); ATF=bytearray(4096)
for n,p in enumerate((0,1,2,3,6,4)): # the order of the program: four scenes, results, title
    d=np.fromfile(f'g{p}.pal','<i4'); PAL[n*4:n*4+4]=d[:16].reshape(4,4); at_=d[16:376].reshape(-1,4); ATF[n*90:n*90+90]=bytes(int(r[0])<<6|int(r[1])<<4|int(r[2])<<2|int(r[3]) for r in at_)
open('sgb.bin','wb').write(T+(M.tobytes()+P.tobytes()).ljust(4096,b'\0')+PAL.tobytes()+bytes(ATF))
