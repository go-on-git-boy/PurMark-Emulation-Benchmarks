# vm.py PROGRAM.bin ROM [SCENES] : the byte code of the game on a PC, written anew from the meaning of the orders: gives the check number (and pictures as text with -p)
import sys,re,os
d=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,d); sys.dont_write_bytecode=True
rom=open(sys.argv[2],"rb").read(); ram=open(sys.argv[1],"rb").read(); m=bytearray(rom[:512]+ram); m+=bytes(4096-len(m))
import subprocess
mp=subprocess.run([sys.executable,d+"/asm.py",d+"/game.asm","/dev/null","/dev/null"],env={**os.environ,"MAP":"1"},capture_output=True,text=True).stdout
S={b:int(a,16) for a,b in re.findall(r"([0-9a-f]{3}) (\w+)",mp)}
op={v-1:k[3:] for k,v in S.items() if k.startswith("op_")}
V=[0]*64; A,X,Y,W,H,T=range(6); pc=S["main"]; buf=[[0]*64 for _ in range(32)]; ret=mark=0; c=[0]*4; out=[]; TAB=0x700; steps={}
s8=lambda x:x-256 if x&128 else x
def rect(p):
    x,y,w,h=s8(V[X]),V[Y],V[W],V[H]
    for j in range(h):
        yy=(y+j)&255
        if yy<32:
            for i in range(max(x,0),min(x+w,64)): buf[yy][i]=p>>(7-((i-(yy&1))&7))&1
def spr(a):
    x=s8(V[X])
    for j in range(m[a]):
        y=(V[Y]+j)&255
        for i in range(8):
            if y<32 and 0<=x+i<64 and m[a+1+j]>>(7-i)&1: buf[y][x+i]=1
def sin(a): return s8(m[TAB+(64-(a&63) if a&32 else a&63)])*(-1 if a&64 else 1)
while pc!=S["end"]:
    b=m[pc]; pc+=1
    if b&128: o=("LDA","STA","ADD","SUB","LDI","ADI","SHR","DEC")[b>>4&7]; e=b&15
    else:
        o=op[b*2]
        if o in("RET","SHOW","SIN"): e=0
        else: e=m[pc]; pc+=1
    steps[o]=steps.get(o,0)+1
    if o=="LDA": V[A]=V[e]
    elif o=="STA": V[e]=V[A]
    elif o=="ADD": V[A]=(V[A]+V[e])&255
    elif o=="SUB": V[A]=(V[A]-V[e])&255
    elif o=="LDI": V[A]=e
    elif o=="ADI": V[A]=(V[A]+e)&255
    elif o=="ANI": V[A]&=e
    elif o=="SHR": V[A]>>=e
    elif o=="DEC": V[e]=(V[e]-1)&255
    elif o=="INC": V[e]=(V[e]+1)&255
    elif o in("JMP","JZ","JNZ","JP","JN"):
        if o=="JMP" or o=="JZ" and not V[A] or o=="JNZ" and V[A] or o=="JP" and V[A]<128 or o=="JN" and V[A]>127: pc+=s8(e)
    elif o=="CALL": ret=pc+1; pc=e|m[pc]<<8
    elif o=="GO": pc=e|m[pc]<<8
    elif o=="RET": pc=ret
    elif o=="SCENE": V[T]=e; mark=pc; print("scene of",e)
    elif o=="TAB": V[A]=m[TAB+((V[A]+e)&255)]
    elif o=="BOX": V[X]=e; V[Y],V[W],V[H]=m[pc:pc+3]; pc+=3
    elif o=="RECT": rect(e)
    elif o=="SPR": spr(TAB+e)
    elif o=="SIN": V[A]=sin(V[A])&255
    elif o=="MUL": V[A]=(s8(V[A])*V[e]>>8)&255
    elif o=="RAY":
        x,y=V[14]*256,V[15]*256; n=0
        while 1:
            x+=s8(V[16]); y+=s8(V[17]); n+=1
            if m[S["maze"]+(y>>9&7)]>>(7-(x>>9&7))&1: break
        V[A]=n
    elif o=="SHOW":
        if "-p" in sys.argv: print("\n".join("".join(".#"[q] for q in r) for r in buf)+"\n")
        for r in buf:
            for i in range(0,64,8):
                v=int("".join(map(str,r[i:i+8])),2); cy=0
                for k in range(4): t=c[k]+v+cy; cy=t>>8; c[k]=v=t&255
        buf=[[0]*64 for _ in range(32)]; V[T]-=1
        if V[T]: pc=mark
    elif o in("PUT","BEEP","WAIT","HEX"): pass
    else: raise SystemExit(o)
print("check %02X%02X%02X%02X"%tuple(c[::-1]),sum(steps.values()),"orders")
