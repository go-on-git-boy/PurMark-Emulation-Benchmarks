# ref.py FILE : runs the cartridge in another Z80 emulator (pip install z80) and prints the check number
import z80,sys
rom=open(sys.argv[1],'rb').read(); m=z80.Z80Machine(); m.set_memory_block(0,rom)
m.set_input_callback(lambda p:255); m.set_output_callback(lambda p,v:None); n=0
while n<60*52:
    m.ticks_to_stop=int(sys.argv[2]) if len(sys.argv)>2 else 29830; m.run(); n+=1
    k=0
    while (m.int_disabled or not m.iff1 or str(m.index_rp_kind).lower()!='hl') and k<4000: m.ticks_to_stop=1; m.run(); k+=1
    if k<4000:
        m.iff1=m.iff2=0; m.sp-=2; m.memory[m.sp]=m.pc&255; m.memory[m.sp+1]=m.pc>>8; m.pc=0x38
print('pc %04X'%m.pc,bytes(m.memory[0xC000+320+16:0xC000+320+24]).decode(),bytes(m.memory[0xC000+352+16:0xC000+352+25]).decode(),[bytes(m.memory[0xC000+(5+i)*32+13:0xC000+(5+i)*32+17]).decode() for i in range(4)])
