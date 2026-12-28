"""build_vb.py volume OUT | rom PROGRAM VECTORS OUT : the volumes for every value of the recording, and the cartridge around the program"""
import sys
if sys.argv[1]=='volume':
    # five channels that hold these values; a channel's volume v with envelope 15 gives 15*v/8+1 times its value
    W=(63,63,62,59,53); amp=[((15*v)>>3)+1 if v else 0 for v in range(16)]; sums={0:()}
    for w in W:
        new={}
        for s,c in sums.items():
            for v in range(16):
                t=s+w*amp[v]; d=c+(v,)
                if t not in new or max(d)-min(d)<max(new[t])-min(new[t]): new[t]=d
        sums=new
    keys=sorted(sums); top=keys[-1]; o=bytearray()
    import bisect
    for s in range(256):
        t=s*top/255; i=bisect.bisect_left(keys,t); k=min(keys[max(0,i-1):i+2],key=lambda x:abs(x-t)); o+=bytes([v<<4|v for v in sums[k]])+bytes(3)
    open(sys.argv[2],'wb').write(o)
else:
    p=open(sys.argv[2],'rb').read(); v=open(sys.argv[3],'rb').read(); assert len(v)==0x200; n=1<<17
    while n<len(p)+0x220: n*=2
    assert n<=1<<24,f'too big: {len(p)}'; r=bytearray(b'\xff'*n); r[:len(p)]=p; r[-0x200:]=v
    r[-0x220:-0x200]=(b'PURMARK'.ljust(20,b' ')+bytes(5)+b'GO'+b'VPMJ'+bytes([3]))[:32]
    open(sys.argv[4],'wb').write(r); print('program and data',len(p)//1024,'KB, game',n//1024,'KB')
