"""build.py OUT.bin [NUMBER]: film, pages, tune and player -> the cartridge of 28 KB"""
import sys; from pack import *; import s2650; from asm import assemble,image; from letters import code
def build(exp):
    heads,tabs,st,sc=pack(); assert len(NOTES)<700 and len(SND)<256
    f=[code(c) for c in "AS IT SHOULD BE".ljust(15)+" "*15+"NOT AS IT".ljust(15)+"SHOULD BE".ljust(15)]
    db=lambda n,v:n+":\n"+"".join("\tdb "+",".join(map(str,v[i:i+16]))+"\n" for i in range(0,len(v),16))
    low=''.join([db("COLON",[0,0,0,8,0,0,0,8]),db("WORDS",f),db("RIGHT",[exp>>k&255 for k in (24,16,8,0)])])+"\n".join(f"{p}:\tdw {q}" for p,q in dict(PTABH="TABH",PTABL="TABL",PHDH="HDH",PHDL="HDL",PSOFT="SOFT",PLOUD="LOUD",PPIT="PITCH").items())+"\nCODEEND:\n"
    hi=db("NOTES",NOTES)+db("PITCH",[a for a,_,_ in SND])+db("LOUD",[a for _,a,_ in SND])+db("SOFT",[a for _,_,a in SND])
    for i,(h,t) in enumerate(zip(heads,tabs)): hi+=db(f"HEAD{i}",h)+db(f"TAB{i}",t)
    for n,k in (("TABH",f"hi(TAB%d)"),("TABL","lo(TAB%d)"),("HDH","hi(HEAD%d)"),("HDL","lo(HEAD%d)")): hi+=n+":\tdb "+",".join(k%i for i in range(len(heads)))+"\n"
    src=f"DOWN60 = {os.environ.get('D60','9')}\nDOWN50 = {os.environ.get('D50','30')}\nHZLIM = 2\nLAST = {NOTES[-1]}\n"+open('play.s').read()+low+hi+"STREAM:\n"; out,S=assemble(src,s2650.enc)
    a=S['STREAM']; print('code',hex(S['CODEEND']),'stream at',hex(a)); assert a<0x1000; rom=bytearray(image(out,0,a))+st[:0x1000-a]; d=st[0x1000-a:]; n=0
    while d: rom+=(bytes([0xA5,n])+d[:0xFFE]).ljust(0x1000,b'\xff'); d=d[0xFFE:]; n+=1
    print('size',len(rom),'blocks',n,'left over in the last one',0x1000-2-(len(st)-(0x1000-a)-1)%0xFFE-1); return bytes(rom),S
if __name__=='__main__':
    rom,S=build(int(sys.argv[2],16) if len(sys.argv)>2 else int(open("check.txt").read(),16)); assert len(rom)<=28672; open(sys.argv[1],'wb').write(rom); open('sym.txt','w').write('\n'.join(f'{v:04x} {k}' for k,v in S.items()))
