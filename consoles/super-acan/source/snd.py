"""snd.py : the program of the sound processor (a 65C02), written here as bytes. The 68000 can't reach the sound registers itself in every emulator, so this program sets up 16 voices that all play the same ring of 8192 samples (the main program fills it), starts them on a 1 at 06F0 and stops them on a 2"""
def code(voices,volume,pitch):
    o=bytearray(); B=0x500; e=lambda *b:o.extend(b)
    def back(op,to): e(op,(to-(len(o)+2))&255)
    e(0x78,0xD8,0xA2,0xFF,0x9A,0xA2,0); v=len(o)                  # sei cld ldx #ff txs; every voice:
    for r,w in ((0x20,pitch&255),(0x30,pitch>>8),(0x40,0),(0x50,14),(0x60,1),(0x70,0),(0x90,0),(0xE0,volume)): e(0x8A,0x09,r,0x8D,0x20,4,0xA9,w,0x8D,0x22,4) # txa ora #r sta 420 lda #w sta 422
    e(0xE8,0xE0,16); back(0xD0,v)
    for flag,on in ((1,0x10),(2,0)):
        w=len(o); e(0xCB,0xAD,0xF0,6,0xC9,flag); back(0xD0,w)     # wai until the next sixtieth; lda 6f0 cmp #flag
        e(0xA2,0,0xA9,0x17,0x8D,0x20,4); k=len(o); e(0x8A,0x09,on,0x8D,0x22,4,0xA0,5); y=len(o); e(0x88); back(0xD0,y); e(0xE8,0xE0,voices); back(0xD0,k) # a pause: the voices lie a part of a sample apart, that smooths the steps between the samples away
    w=len(o); e(0xCB); back(0x80,w)
    nmi=len(o); e(0x48,0xAD,0x12,4,0x68); irq=len(o); e(0x40); assert len(o)<0x1F0; return bytes(o),B,B+nmi,B+irq
