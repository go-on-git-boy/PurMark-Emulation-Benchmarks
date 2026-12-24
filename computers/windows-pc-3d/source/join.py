# puts the DOS half and the Windows half into one file: DOS sees a program after 1 K of head, Windows sees its own head within that 1 K
import sys,struct
dos=open(sys.argv[1],'rb').read(); pe=open(sys.argv[2],'rb').read() if sys.argv[2] else b''
HEAD=0x400; img=HEAD+len(dos); room=0xC000+0x1000 # sound buffer and stack after the picture
ss=(len(dos)+15)//16+0xD00+0x400
h=bytearray(HEAD); struct.pack_into('<14H',h,0,0x5A4D,img%512,(img+511)//512,0,HEAD//16,0x1000+0x500,0xFFFF,ss,0x1000,0,0,0,0x40,0)
out=bytearray(h+dos); out+=bytes(-len(out)%512)
if pe:
    o=struct.unpack_from('<I',pe,0x3C)[0]; n,=struct.unpack_from('<H',pe,o+6); opt,=struct.unpack_from('<H',pe,o+20); sec=o+24+opt; end=sec+40*n; assert 0x80+end-o<=HEAD,hex(end-o)
    head=bytearray(pe[o:end]); struct.pack_into('<I',head,24+60,HEAD); struct.pack_into('<I',head,24+64,0); struct.pack_into('<II',head,12,0,0); struct.pack_into('<I',head,8,0) # size of head, no check sum, no symbols, no date
    for i in range(n):
        p=24+opt+40*i; size,at=struct.unpack_from('<II',head,p+16)
        if size: struct.pack_into('<I',head,p+20,len(out)); out+=pe[at:at+size]; out+=bytes(-len(out)%512)
    out[0x80:0x80+len(head)]=head; struct.pack_into('<I',out,0x3C,0x80)
open(sys.argv[3],'wb').write(out); print(len(out),'bytes, DOS part',len(dos))
