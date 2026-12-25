# snd2.py : cuts riffs.bin for the cartridge. The console plays pieces of up to 4081 bytes out of 8 KB; when it changes the 8 KB, the end of the piece still playing has to stand at the same place in the next 8 KB too
R_=open("riffs.bin","rb").read(); n=int.from_bytes(R_[:2],"little")*16; S_=R_[2:2+n]; NO=R_[2+n:]; assert len(NO)==2760
KB=[]; ev=[]; at=0; k=0; TK=29780.5/432 # bytes a picture
while at<n:
    b=bytearray(b"\x55"*8192); A=k%2==0; prev=KB[-1] if KB else None
    if prev: q=slice(0x1F00,0x2000) if A is False else slice(0x0F00,0x1000); b[q]=prev[q]
    for lo,l in (((0,3825),(0x1000,4081)) if A else ((0x1000,3825),(0,4081))):
        if at>=n: break
        c=S_[at:at+l]; c=c[:(len(c)-1)//16*16+1] if len(c)<l else c; b[lo:lo+len(c)]=c; ev.append((k,lo//64,(len(c)-1)//16,at,at+len(c))); at+=len(c) if len(c)==l else n
    KB.append(b); k+=1
open("music.bin","wb").write(b"".join(KB)); open("noise.bin","wb").write(NO); MB=len(KB); OUT_.append(f"#define MUSIC_KB {MB}")
T=[round((e[4]-120)/TK) for e in ev]; cnt=[T[0]]+[b-a for a,b in zip(T,T[1:])]
SN=[f".set MUS_N,{len(ev)}"]+[f"{n_}: .byte "+",".join(map(str,v)) for n_,v in (("m_bank",[e[0] for e in ev]+[0]),("m_at",[e[1] for e in ev]+[0]),("m_len",[e[2] for e in ev]+[0]),("m_cnt",cnt+[0]))]
print("    music",MB*8,"KB in",len(ev),"pieces",file=sys.stderr)
