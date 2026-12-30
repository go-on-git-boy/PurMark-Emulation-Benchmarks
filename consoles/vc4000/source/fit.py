"""fit.py: classes of colours -> signs. Which two colours a row may have besides the two that hold for the whole scene"""
from classes import *; import cells
# how bad it is to show colour b where a belongs (W Y C G M R B K)
DM=np.array([[0,5,4,8,8,10,10,10],[5,0,7,7,8,8,10,10],[4,7,0,6,9,10,7,9],[7,7,6,0,10,10,8,8],[8,8,9,10,0,4,5,7],[10,7,10,10,4,0,7,6],[10,10,8,9,6,7,0,3],[10,10,10,9,8,7,3,0]],np.float32)
cells.UDC[:]=[[255]*4+[0]*4,[0]*4+[255]*4,[0xF0]*8,[0x0F]*8,[0,0x3C,0x7E,0x7E,0x7E,0x7E,0x3C,0],[0x18]*8,[0,0,0,255,255,0,0,0],[0xF0]*4+[0]*4]; CH[56:]=cells.UDC; PC=bits(CH)
def ccost(k,W=None):
    """k: 208x128 classes -> costs of blocks and of letters [416,64,8,8]"""
    t=k.reshape(26,8,16,8).transpose(0,2,1,3).reshape(416,64); E=DM[t]
    if W is not None: E=E*W.reshape(26,8,16,8).transpose(0,2,1,3).reshape(416,64,1)
    T=E.sum(1); o=[]
    for P in (PB,PC): A=np.einsum('pk,cke->cpe',P,E); B=T[:,None]-A; o.append(A[...,:,None]+B[...,None,:])
    o[1][:,[i for i in range(16,56)]]=1e9; o[1][:,1:3]+=6; return o
if __name__=='__main__':
    from PIL import Image; from concurrent.futures import ProcessPoolExecutor
    Z=np.load('rgb.npz'); R=[Z[k] for k in Z]; FIX=[(0,7),(0,6),(0,7),(0,7)]
    def f(s):
        K=[classes(R[s][i],s) for i in range(5,100,12)]; q=[ccost(k) for k in K]; cb=np.stack([a for a,_ in q]); cc=np.stack([b for _,b in q]); L=bestpair(cb,cc)[:4]; f2,b2=FIX[s]; x=rows(cb,cc,f2,b2); pal=[]
        for y in range(26): m=[x[k][y].sum(0) for k in (0,1)]; k=int(m[1].min()<m[0].min()); j=int(m[k].argmin()); pal.append(('bc'[k],j//8,j%8))
        e=sum(min(x[0][y].sum(0).min(),x[1][y].sum(0).min()) for y in range(26)); f2n,b2n=L[0][1:]; print(s,L,'now',e,[''.join((a,'WYCGMRBK'[b],'WYCGMRBK'[c])) for a,b,c in pal],flush=True)
        import cells; cells.PC=PC; return [np.hstack([C8[K[k]],view(picture(cb[k],cc[k],pal,f2,b2),pal,f2,b2)]) for k in (1,6)]
    with ProcessPoolExecutor(4) as ex: L=list(ex.map(f,range(4)))
    Image.fromarray(np.vstack([np.hstack([l[k] for l in L]) for k in (0,1)])).resize((2048,1664),0).resize((1600,1300)).save('look.png')
