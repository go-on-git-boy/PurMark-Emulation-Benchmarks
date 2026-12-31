"""build.py OUT.st2 [NUMBER] : drawings and program -> the cartridge"""
import sys,numpy as np,c1802; from asm import assemble; from art import *
EX=int(sys.argv[2],16) if len(sys.argv)>2 else int(open(__file__.replace('build.py','check.txt')).read(),16)
def pack(a):
    b=np.packbits(a,axis=1); x=b.copy(); x[1:]^=b[:-1]; o=[0]
    for r in x: o+=[sum(1<<(7-i) for i in range(8) if r[i])]+[int(v) for v in r if v]
    return o
def change(a,b):
    o=[]
    for p,v in runs(a,b): p+=0x808; o+=[len(v)|(128 if p>=0x900 else 0),p&255]+v; assert len(v)<43
    return o+[0]
def runs(a,b): # a column may not cross from one half of the memory to the other only at its beginning: the program carries on by itself
    import art; return art.runs(a,b)
D={}; D['P0']=pack(title()); order=[[0,1,1,0],[0,1,2],[0,1,1,0],[0,1,1,0]]; seq=[]
for k,f in enumerate(S):
    D[f'P{k+1}']=pack(f(0)); n=3 if k==1 else 2
    for i in range(n): D[f'C{k}{i}']=change(f(i),f((i+1)%3))
    seq+=[f'P{k+1}']+[f'C{k}{i}' for i in order[k]]+[0]
w,r=result(); D['P5']=pack(w); D['RIGHT']=change(w,r)
FONT=[int(l.replace('#','1').replace('.','0'),2)<<5 for g in '###|#.#|#.#|#.#|### .#.|##.|.#.|.#.|### ###|..#|###|#..|### ###|..#|.##|..#|### #.#|#.#|###|..#|..# ###|#..|###|..#|### ###|#..|###|#.#|### ###|..#|..#|.#.|.#. ###|#.#|###|#.#|### ###|#.#|###|..#|### ###|#.#|###|#.#|#.# ##.|#.#|##.|#.#|##. ###|#..|#..|#..|### ##.|#.#|#.#|#.#|##. ###|#..|##.|#..|### ###|#..|##.|#..|#..'.split() for l in g.split('|')]
FONT=[FONT[i]|FONT[i+40]>>4 for i in range(40)]
db=lambda n,v:f'{n}:\n'+''.join('\tdb '+','.join(map(str,v[i:i+16]))+'\n' for i in range(0,len(v),16))
s_=f'NUM = {(0x808+NUMROW*8)&255}\n'+open(__file__.replace('build.py','play.s')).read()
s=s_.replace('@@GAP',''.join(db(n,D[n]) for n in ('RIGHT','C00','C20')))
gap=['RIGHT','C00','C20']
small={'BEAT':BEAT,'EXPECT':[EX>>(8*i)&255 for i in range(4)],'FONT':FONT}
seqt='SEQ:\n'+''.join('\tdb 0\n' if not q else f'\tdw {q}\n' for q in seq)+'\tdb 0\n'
# what fits behind the program in the first kilobyte, the rest from C00 on
o,L=assemble(s+'pend:\n\torg 0xC00\n'+seqt+db('EXPECT',small['EXPECT'])+db('BEAT',BEAT)+db('FONT',FONT)+''.join(db(n,v) for n,v in D.items() if n not in gap),c1802.enc)
room=0x800-L['pend']; first=[]; items=sorted([n for n in D if n not in gap],key=lambda n:-len(D[n])); best={0:[]}
for n in items:
    for t,l in list(best.items()):
        if t+len(D[n])<=room and t+len(D[n]) not in best: best[t+len(D[n])]=l+[n]
first=best[max(best)]
t=s+'pend:\n'+''.join(db(n,D[n]) for n in first)+'end1:\n\torg 0xC00\n\troom 16\n'+db('BEAT',BEAT)+seqt+db('EXPECT',small['EXPECT'])+'\troom 40\n'+db('FONT',FONT)+''.join(db(n,v) for n,v in D.items() if n not in gap and n not in first)+'end2:\n'
o,L=assemble(t,c1802.enc); print('gap at',hex(L['s3']),'to',hex(L['back']),'wait',hex(L['wait']),'end',hex(L['result']),hex(L['pend'])); print('first',L['end1']-0x400,'second',L['end2']-0xC00,'of 1024; program',L['pend']-0x400,{n:len(v) for n,v in D.items()})
h=bytearray(256); h[0:4]=b'RCA2'; h[4]=9; h[5]=1; h[8:10]=b'PM'; h[16:25]=b'BENCHMARK'; h[32:40]=b'PURMARK\0'; h[64:72]=bytes([4,5,6,7,12,13,14,15])
open(sys.argv[1],'wb').write(bytes(h)+bytes(o.get(a,255) for r in (range(0x400,0x800),range(0xC00,0x1000)) for a in r)); assert L['end1']<=0x800 and L['end2']<=0x1000,'too long'
