"""build.py OUT.bin [NUMBER] : everything -> a cartridge of 14 KB. Needs python3 and numpy"""
import sys,os,pickle,numpy as np; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import m6800; from asm import assemble; from pack import Ring,pack,still,steps,chip; import pages
NUM=int(sys.argv[2],16) if len(sys.argv)>2 else int(open(HERE+'/check.txt').read(),16)
L=[[chip(v) for v in l] for l in pickle.load(open(HERE+'/film.pkl','rb'))]; T=pages.title(); Q=pages.result(); X=pages.result("NOT AS IT SHOULD",pages.R,0)
N=Ring(); P=[still(T,N)]
for l in L: P+=[still(l[0],N)]+steps(l,N)
P+=[still(Q,N)]; Q[320:416]=X[320:416]=255; P+=steps([Q,X],N); S,a,b=pack(P) # the digits stand there by then: nothing may be copied from them
def codes(n,c): # how many of every length, and 16 bytes behind it their sums
    m=c[1]+[0]*(16-len(c[1])); s=np.cumsum(m); return f'{n}:\n'+db(m+list(s))
db=lambda v:''.join('\tdb '+','.join(str(int(x)&255) for x in v[i:i+16])+'\n' for i in range(0,len(v),16))
RIFF=[4,4,4,15,16,9,9,8,8,7,7,7,11,8,13,13,7,13,13,11,8,8,7,7,6,6,13,11,7,7,15,11] # a third of a second each, half tones over 110 Hz
CY=3579545/4; per=lambda hz,w,k=1:int(np.clip(round((CY/hz-w*6-32-13*k)/16/k),1,255)); W1,W2,WV=[int(x) for x in os.environ.get('WID','120,72,88').split(',')]
V=np.load(HERE+'/voice.npy') # the voice of the third scene: how high, 0: silent
voice=[per(v,WV,3) if v else 0 for v in V]
tail=codes('LENA',a)+codes('LENB',b)+'RIFF:\n'+db([per(110*2**(k/12)*2,W1) for k in RIFF])+'VOICE:\n'+db(voice)+'DIGITS:\n'+db(pages.digits())+f'\troom {len(a[0])}\nSYMA:\n'+db(a[0])+f'\troom {len(b[0])}\nSYMB:\n'+db(b[0])+'END:\n'
def make(org):
    src=f'ORG = {org}\nNUM = {NUM}\nW1 = {W1}\nW2 = {W2}\nWV = {WV}\nNUMAT = {pages.NUMAT}\nLATEAT = {pages.LATEAT}\nSTREAM = 0x6800\n'+open(HERE+'/play.s').read()+tail; return assemble(src,m6800.enc)
o,s=make(0x9000); size=s['END']-0x9000+40; org=0xA000-size; o,s=make(org)
while s['END']>0xA000: org-=1; o,s=make(org)
m=bytearray(b'\xff'*0x3800); st=S[:0x1800]+b'\xBB'+bytes([0x7E,org>>8,org&255])+S[0x1800:]; print('stream',len(S),'program',s['LENA']-org,'tables',s['END']-s['LENA'],'free',org-0x6800-len(st)); assert org-0x6800>=len(st),'too long'
m[:len(st)]=st
for k,v in o.items():
    if k>=org: m[k-0x6800]=v
open(sys.argv[1],'wb').write(bytes(m[0x1800:]+m[:0x1800])) # the cartridge: 8000 to 9FFF, then 6800 to 7FFF

