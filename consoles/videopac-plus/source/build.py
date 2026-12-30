"""build.py FOLDER : the cells of all scenes (oN.cells), the words and the program -> the cartridge"""
import sys,os,math,numpy as np; import i8048,pack; from asm import assemble
HERE=os.path.dirname(os.path.abspath(__file__)); D=os.environ.get('CELLS',HERE); K,B,G,C,R,M,Y,W=range(8)
def edges(k):
    L=open(f'{HERE}/t{k}.txt').read().split('\n'); E=[]
    for j in range(int(L[0].split()[1])): v=L[1+2*j].split(); q=list(map(int,v[3:])); E.append((v[0],[(q[2*i],q[2*i+1]) for i in range(int(v[2]))]))
    return int(L[0].split()[0]),E
WORDS={4:[(5,'EMULATION BENCHMARKS',W),(21,'VIDEOPAC+ G7400',W),(22,'YOU ARE BEING MEASURED',R),(23,'VERSION 2',Y)],
 5:[(3,'YOU HAVE BEEN MEASURED',W),(5,'SCENE    LOWEST PICTURES',R),(7,'FLIGHT              12  ',W),(9,'RACE                12  ',W),(11,'CROWD               12  ',W),(13,'BATTLE              12  ',W),(15,'FULL SPEED: 42 SECONDS',Y),(17,'SAME RUN CHECK 00000000',W),(19,'    AS IT SHOULD BE',Y),(21,'TESTS BOTH PICTURE CHIPS',R)]}
tcol=lambda c:pack.attr(2,c,0)
def words(s,k):
    for r,t,c in WORDS[k]:
        x=(40-len(t))//2
        for i,ch in enumerate(t):
            if ch!=' ': assert s.look[r*40+x+i][1][0][0]=='solid' and s.look[r*40+x+i][1][0][1]==(K,K,K),(k,r,x+i,s.look[r*40+x+i]); s.look[r*40+x+i]=(-1,[(tcol(c),ord(ch))])
def shapes(s):
    o=[]
    for kind in (1,2):
        o.append(len(s.shapes[kind]))
        for r in s.shapes[kind]:
            v=[int(f'{x:08b}'[::-1],2) for x in r]; m=sum(1<<(i-2) for i in range(2,10) if v[i]!=v[i-2]); o+=[m,v[0],v[1]]+[v[i] for i in range(2,10) if v[i]!=v[i-2]]
    return o
b8=lambda rows:[sum(1<<i for i,c in enumerate(r) if c=='#') for r in rows]
CAT=b8(['#..#....','####....','####...#','.######.','.#####..','.######.','#.#..#.#','........']); CAT2=b8(['....#..#','....####','#...####','.######.','..#####.','.######.','#.#..#.#','........']); DOT=b8(['##......','##......']+['........']*6); STAR=b8(['.#......','###.....','.#......']+['........']*5)
sc=lambda c:pack.sw(c)<<3
FIG=[(DOT,STAR,[sc(R),sc(W),sc(Y),sc(W)],[70,60,60,120,110,100,50,30]),(DOT,DOT,[sc(W),sc(Y),sc(W),sc(R)],[150,40,170,90,140,120,160,70]),(STAR,DOT,[sc(W),sc(Y),sc(W),sc(Y)],[60,50,80,110,100,70,70,90]),(CAT,CAT2,[sc(Y),sc(B),sc(W),sc(K)],[80,45,95,110,70,75,105,30])]
# which move of a part comes when: waits in pictures (12.5 a second) and moves
def script(k,name,n):
    c=lambda w,L:([(w,i) for i in L],0)
    if name=='chain': m=n//2; return c(2,list(range(m))+[m+i for i in range(m-1,-1,-1)])
    if name=='cars': m=n//2; return c(3,list(range(m))+[m+i for i in range(m-1,-1,-1)])
    if name=='road' or name=='band': return c(1 if name=='road' else 2,range(n))
    if k==0: return ([(14,None),(1,4),(1,5),(1,6),(9,7),(12,0),(12,1),(12,2),(12,3)],0)
    if k==1: return ([(15,None),(18,0),(12,1),(1,2),(1,3),(1,4),(14,5)],0)
    if name=='comedian': return ([(2,None),(2,0),(2,2),(2,3),(1,1),(2,6),(2,5),(3,3),(2,1),(2,9),(4,8),(2,0),(2,1),(5,None)],0)
    if name=='laughter': return ([(92,None),(6,0),(2,1),(2,2),(2,3),(2,4),(2,2),(2,3),(2,4)],5)
    return ([(10,None),(12,0),(12,1),(12,2),(12,3)],1)
VOICE=[15,1,6,1,10,9,28,3,4,28,3,17]
def voice():
    """when the microphone makes its own sound, in pictures: from the Dreamcast version's notes (va in tools/show/notes.npz), 0.4 seconds after the start of the scene"""
    L=VOICE; return [(w,'v') for w in L]+[(125,None)],len(L)
RIFF=[4,4,4,15,16,9,9,8,8,7,7,7,11,8,13,13,7,13,13,11,8,8,7,7,6,6,13,11,7,7,15,11]
def tone(n,duty):
    """a tone of this chip is n waves in 24 bits, 40.7 times a second"""
    v=[1 if (i*n%24)<24*duty else 0 for i in range(24)]; x=sum(b<<i for i,b in enumerate(v)); return [x>>16,x>>8&255,x&255]
def build(expect=(0,0,0,0),V=1.0):
    places=[]; data=[]; spare=[]; own=0xF00 # one page of the program's own part is free for short moves
    def put(o,name):
        if name[0]!='scene' and len(spare)+len(o)<=240 and (len(o)>25 or len(spare)+len(o)>=225): places.append((name,-1-len(spare))); spare.extend(o)
        else: places.append((name,len(data))); data.extend(o)
    size=[]
    for k in (4,0,1,2,3,5):
        lum,E=edges(k); s=pack.Scene(k,D)
        if k>3: words(s,k)
        base=[q[0] for p,q in s.look]
        first=pack.runs(base); a=len(data); scr=pack.play(first); assert pack.seen(scr)==pack.meant(base); put([0xff^sum(m for i,m in enumerate((1,16,4,64,2,32,8,128)) if lum>>i&1)]+shapes(s)+first+(sum([list(x) for x in FIG[k]],[]) if k<4 else []),('scene',k))
        for j,(name,e) in enumerate(E):
            st=lambda n:[q[n] if p==j else q[0] for p,q in s.look]
            now={0:scr}
            for i,(x,y) in enumerate(e):
                o=pack.runs(st(y),st(x)); put(o,(k,name,i))
                if x in now: z=pack.play(o,now[x]); assert pack.seen(z)==pack.meant(st(y)); now.setdefault(y,z)
        size.append((k,len(data)-a))
    # the data lie in pages of 240 bytes, 216 in the first page of a part
    def where(n):
        page=0
        while True:
            c=216 if page%12==0 else 240
            if n<c: break
            n-=c; page+=1
        off=n+(24 if page%12==0 else 0); return page,off
    full=7*(216+11*240); print('data',len(data),'of',full,'left',full-len(data),'spare',len(spare),size); assert len(data)<=full or os.environ.get('FORCE')
    T=[]; at={}; tab=lambda:len(T)+3 # the reader of the table takes 2 bytes; places 0 and 1 mean something else
    def ptr(n):
        if n<0: o=-1-n; return [11,o//12*12,o%12]
        p,o=where(n); return [((p//12+1)<<4)|p%12,o//12*12,o%12]
    pl=dict(places); at['T']=tab(); T+=ptr(pl['scene',4]); at['R']=tab(); T+=ptr(pl['scene',5]); at['S']=tab()
    for k in range(4): T+=ptr(pl['scene',k])
    mv={}
    for n,p in places:
        if n[0]!='scene': mv[n]=tab(); T+=ptr(p)
    ptrs=T; T=[]; stop=tab(); T+=[125,0,0,stop]; at['P']=tab(); start=tab(); T+=[stop]*12
    for k in range(4):
        _,E=edges(k); L=[(name,script(k,name,len(e))) for name,e in E]
        if k==2: v=voice(); L+=[('voice',v)] if v else []
        for j,(name,(l,back)) in enumerate(L):
            a=tab(); T[start-3+k*3+j]=a
            for w,m in l: T+=[w,0 if m is None else 1 if m=='v' else mv[k,name,m]]
            T+=[0,a+2*back]
    print('tables',len(ptrs),len(T),'of 241')
    src=open(HERE+'/play.s').read(); N=[6+n for n in RIFF]; near=lambda n:min(range(2,13),key=lambda q:abs(12*math.log2(15625/16/24*q/(110*2**((n+3)/12))))) ; H=[near(n) for n in RIFF]; U=sorted(set(H)); NOTE=[U.index(h)*3 for h in H]; TO=sum([tone(h,.4) for h in U],[])
    env=[15,14,13,12,11,10,9,8,7,7,6,6,5,5,4,4,3,3]; env=[0x80|round(x*V) for x in env]; low=env[:9]+[0x80|round(5*V)]*7+[0x80]*2
    d=lambda v:','.join(str(int(x)&255) for x in v)
    con=dict(P_TITLE=at['T'],P_RESULT=at['R'],P_SCENE=at['S'],P_PARTS=at['P'],BARCOL=pack.attr(1,Y,K),NUMCOL=tcol(W),ROW1=7,COL1=28,ROW2=17,COL2=23,ROW3=19,COL3=8,EXP0=expect[0],EXP1=expect[1],EXP2=expect[2],EXP3=expect[3])
    src=src.replace(';TABLES','\tdb 0\n\tdb '+d(ptrs)).replace(';LISTS','\tdb 0\n\tdb '+d(T)).replace('SINES',d([round(26*math.sin(i*math.pi/32)) for i in range(64)])).replace('NOTELIST',d(NOTE)).replace('TONELIST',d(TO)).replace('LOUDLIST',d(env)).replace('LOUDVLIST',d(low)).replace('irq2x:','irq2x:')
    src='\n'.join(f'{a} = {b}' for a,b in con.items())+'\n'+src
    stub='\tanl p1,#$FE\n@1:\tmov a,r6\n\tmovp a,@a\n\tmov @r1,a\n\tinc r1\n\tinc r6\n\tdjnz r7,@1\n\torl p1,#1\n\tret\n'
    src+=''.join(f'\torg ${p:X}F4\nstub{p}:{stub}' for p in range(4,16))
    o,sy=assemble(src,i8048.enc); used=[sum(1 for a in range(p<<8,(p<<8)+244) if a in o) for p in range(4,16)]; print('program',used, [max([a&255 for a in range(p<<8,(p<<8)+244) if a in o] or [0]) for p in range(4,16)])
    P0=bytes(o.get(a,255)&255 for a in range(0x400,0x1000)); parts=[P0]
    P0=bytearray(P0); P0[own-0x400:own-0x400+len(spare)]=bytes(spare); P0=bytes(P0); parts=[P0]; n=0
    for b in range(7):
        q=bytearray(P0[:24]+bytes(3072-24))
        for p in range(12):
            a=p*256+(24 if p==0 else 0); c=216 if p==0 else 240; x=bytes(data[n:n+c]); n+=c; q[a:a+len(x)]=x; q[p*256+244:p*256+256]=P0[p*256+244:p*256+256]
        parts.append(bytes(q))
    return b''.join(parts[::-1]),sy
if __name__=='__main__':
    rom,sy=build(tuple(int(os.environ.get('EXPECT','CC5EFE11')[i:i+2],16) for i in (0,2,4,6)),float(os.environ.get('LOUD','.5'))); open(sys.argv[1],'wb').write(rom); print(len(rom))
