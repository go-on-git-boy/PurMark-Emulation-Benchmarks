"""build.py OUT.bin [NUMBER]: everything -> 5632 bytes. Needs python3 and numpy"""
import sys,os,pickle,numpy as np; from collections import Counter; import s2650; from asm import assemble,image
W,Y,C,G,M,R,B,K=range(8); CODE=[0,1,4,5,2,3,6,7] # the chip's numbers of the colors
F3={' ':"00000",'0':"75557",'1':"26227",'2':"71747",'3':"71317",'4':"55711",'5':"74717",'6':"74757",'7':"71122",'8':"75757",'9':"75717",'=':"07070",'%':"51245",'A':"25755",'B':"65656",'C':"34443",'D':"65556",'E':"74647",'F':"74644",'G':"34553",'H':"55755",'I':"72227",'K':"55655",'L':"44447",'M':"57755",'N':"65555",'O':"25552",'P':"65644",'R':"65655",'S':"34216",'T':"72222",'U':"55557",'V':"55552",'W':"55775",'Y':"55222",'.':"00002"}
TITLE=[(0,"PURMARK "),(32,"VC 4000 "),(38,"VERSION2"),(45,"MEASURED")]; RESULT=[(0,"FLIGHT  "),(6,"RACE    "),(12,"CROWD   "),(18,"BATTLE  "),(25,"42S=100%"),(32,"        "),(45,"VERSION2"),(38,"RIGHT   ")]; WRONG="WRONG   "
LT="0123456789ABCDEF"+"".join(sorted(set("".join(t for _,t in TITLE+RESULT)+WRONG)-set("0123456789ABCDEF")))
bg=lambda g,b:8|(7-CODE[g])<<4|7-CODE[b]; two=lambda a,b:CODE[a]<<3|CODE[b]
class Nib:
    def __init__(s): s.n=[]
    def put(s,*v): s.n+=[int(x) for x in v]
    def byte(s,v): s.put(int(v)>>4,int(v)&15)
    def even(s):
        if len(s.n)&1: s.n.append(0)
def still(N,L):
    v=np.concatenate([L['O'][0].T.reshape(-1),[bg(p[0],p[1]) for p in L['P']],[two(*p[2][:2]) for p in L['P']],[two(*p[2][2:]) for p in L['P']]]).astype(int); i=0; assert len(v)==350
    while i<350:
        j=i
        while j<350 and v[j]==v[i] and j-i<15: j+=1
        N.put(j-i); N.byte(v[i]); i=j
    for g in L['G']: b=np.packbits(np.array(g,bool)); N.byte(b[0]); N.byte(b[1])
    N.even()
RUNK=9
def pack():
    L=pickle.load(open('film.pkl','rb')); A=Counter(); D=[]
    for l in L:
        O=[o.T.reshape(-1).astype(int) for o in l['O']]; d=[]
        for a,b in zip(O,O[1:]): i=np.flatnonzero(a^b); d.append((np.diff(np.concatenate([[-1],i])),(a^b)[i])); A.update((a^b)[i].tolist())
        D.append(d)
    al=[k for k,_ in A.most_common()]; KK=min(14,(256-len(al))//15); num={k:i for i,k in enumerate(al)}; assert KK+(16-KK)*16>=len(al)
    N=Nib(); at=[]; lens=[]; T,Q=pickle.load(open('pages.pkl','rb')); at.append(0); still(N,T)
    for l,d in zip(L,D):
        at.append(len(N.n)//2); still(N,l)
        for sk,v in d:
            m=len(N.n); N.byte(len(v))
            for a,x in zip(sk,v):
                while a>15: N.put(0); a-=15
                N.put(a); i=num[int(x)]; N.put(*([i] if i<KK else [KK+(i-KK)//16,(i-KK)%16]))
            N.even(); lens.append((len(N.n)-m)//2)
    at.append(len(N.n)//2); still(N,Q); st=bytes(a<<4|b for a,b in zip(N.n[::2],N.n[1::2])); print('stream',len(st),'still',[at[i+1]-at[i] for i in range(5)][0],'signs',len(al),'K',KK,'most',max(len(v) for d in D for _,v in d)); return st,at,lens,al,KK,len(D[0])
RIFF=[4,4,4,15,16,9,9,8,8,7,7,7,11,8,13,13,7,13,13,11,8,8,7,7,6,6,13,11,7,7,15,11]
def build(exp):
    st,at,lens,al,KK,n=pack(); db=lambda n,v:n+":\n"+"".join("\tdb "+",".join(str(int(x)) for x in v[i:i+16])+"\n" for i in range(0,len(v),16))
    show=''
    for k in range(10):
        show+=''.join(f"\tloda r0,{t}+{k},r3\n\tstra r0,{r}\n" for t,r in (("BGT","$1FC6"),("C1T","$1FC1"),("C2T","$1FC2")))+''.join(f"\tloda r0,S{j}+{k+9},r3\n\tstra r0,{o+(k-1)%10}\n" for j,o in enumerate((0x1F00,0x1F10,0x1F20,0x1F40)))+("\tzbsr PAD\n" if k<9 else "")
    fo=[F3[c] for c in LT]+["00000"]; font=[int(fo[i][r])<<4|int(fo[i+1][r]) for i in range(0,len(LT),2) for r in range(5)]
    
    low=db("FONT",font)+db("TY",[y for y,_ in TITLE+RESULT]+[38])+db("TEXT",[LT.index(c) for _,t in TITLE+RESULT for c in t]+[LT.index(c) for c in WRONG])+db("LENS",lens)+db("ALPH",al)+db("NOTE",[round(7874/(110*2**(k/12)))-1 for k in RIFF])+db("RIGHT",[exp>>k&255 for k in (24,16,8,0)])
    low+="ATH:\tdb "+",".join(f"hi(STREAM+{a})" for a in at)+"\nATL:\tdb "+",".join(f"lo(STREAM+{a})" for a in at)+"\n"+db("STREAM",list(st))
    src=f"DELAY = {os.environ.get('DELAY','106')}\nDELAY5 = {os.environ.get('DELAY5','11')}\nWORK = {os.environ.get('WORK','1')}\nKK = {KK}\nLENG = {n}\n"+open('play.s').read().replace(";;SHOW\n",show)+low+"END:\n"; out,S=assemble(src,s2650.enc); print('program',S['FONT'],'end',S['END'],'of 5632'); return bytes(image(out,0,0x1600)) if S['END']<=0x1600 else None,S
if __name__=='__main__':
    rom,S=build(int(sys.argv[2],16) if len(sys.argv)>2 else int(open('check.txt').read(),16)); open('sym.txt','w').write('\n'.join(f'{v:04x} {k}' for k,v in S.items())); assert rom,'too big'; open(sys.argv[1],'wb').write(rom)
