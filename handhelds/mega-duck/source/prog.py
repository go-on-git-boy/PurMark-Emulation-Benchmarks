# prog.py : writes the program for the Mega Duck. Everything during a scene is timed by counting cycles. The Game Boy benchmark's program with this
# console's numbers for the registers and its two ways to choose a bank of the cartridge
from asm import Asm
SP_=[(i,0xFE00+i*4) for i in range(20)]  # the sparks: twenty small things in front
TICK,PREV,ACC,WORST,SCN,HA,CNT,CB,TMP=0x80,0x81,0x82,0x85,0x86,0x87,0x8B,0x8C,0x8D  # quick memory: ticks, last clock, sum of the clock (3), longest picture, scene, check (4), counter, current bank
HOLD=16 # the last picture of a scene stays so many pictures longer
STAT="ldh a,[$11]"
def common_head(a):
    a('nop;jp boot'); 
    while a.pc<0x40: a.b(0)
    a('push af;ldh a,[$%02X];inc a;ldh [$%02X],a;pop af;reti'%(TICK,TICK))
    while a.pc<0x100: a.b(0)
    a('nop;jp boot')
    while a.pc<0x150: a.b(0)
def sample(a): # 27 cycles. One byte: volume of the two square channels (4 bits), and how loud the wave channel is (2 bits)
    # on the Mega Duck the two halves of the volume register are the other way round: swapped, the byte is right for both at once
    a('ld a,[bc];inc bc;swap a;ldh [$2C],a;or $80;ldh [$21],a;ldh [$27],a;ld a,$80;ldh [$24],a;ldh [$29],a;nop;nop')
def spark(a,n): a.order.append(n); a('pop de;ld a,e;ld [$%04X],a;ld a,d;ld [$%04X],a'%(SP_[n][1],SP_[n][1]+1))
def clock(a): # how long did this picture take? 35 cycles and a few
    a('ldh a,[$05];ld l,a;ldh a,[$%02X];ld h,a;ld a,l;ldh [$%02X],a;sub h;ld l,a;ld h,$%02X;ldh a,[$%02X];add l;ldh [$%02X],a;ldh a,[$%02X];adc 0;ldh [$%02X],a'%(PREV,PREV,0,ACC,ACC,ACC+1,ACC+1))
def clock2(a):
    n=a.new(); a('ldh a,[$%02X];adc 0;ldh [$%02X],a;ldh a,[$%02X];cp l;jr nc,%s;ld a,l;%s:;ldh [$%02X],a'%(ACC+2,ACC+2,WORST,n,n,WORST))
def header(a):
    # where the next picture's cells and sound are, and its bank: the first byte goes to $B000 (two banks of 16 KB at once), and if it is 0 the second
    # one goes to $0001 (the upper 16 KB only). The same time both ways. $B000 first: it sets both halves
    a('ld a,[bc];inc bc;ld l,a;ld a,[bc];inc bc;ld h,a;ld sp,hl;ld a,[bc];inc bc;ld e,a;ld a,[bc];inc bc;ld d,a;ld a,[bc];inc bc;ld h,a;cp $FF;jp z,done')
    a('ld a,[bc];ld l,a;ld a,h;ld [$B000],a;sub 1;ld a,0;adc a;ld c,a;ld b,0;ld a,l;ld [bc],a;ld c,e;ld b,d')
# ---- 8 lines... every line takes 12 bytes, 3 cells in 4 lines
def two(a): a('pop de;ld a,e;ld [hl+],a;ld a,d;ld [hl+],a')
def frame_gb(a):
    a.label('first'); k=0; LINE0=None
    for y in range(144):
        a('halt;nop'); a.t=0; w=0
        if y==71: a('ld a,$C1;ldh [$10],a'); w=5
        for i in range(6):
            if (y*6+i)%8==0: a.order.append('t'); a('pop hl')
            two(a)
        a.pad(58+w); sample(a); a('xor a;ldh [$0F],a')
    # ten pieces of 87 cycles without a picture, a sample after each
    a.t=4; clock(a); clock2(a); [spark(a,n) for n in range(2)]; a.pad(87); sample(a)
    for r in ((2,8),(8,14),(14,20)): a.t=0; [spark(a,n) for n in range(*r)]; a.pad(87); sample(a)
    for i in range(5):
        a.t=0; a.order.append('t'); a('pop hl'); [two(a) for _ in range(8)]
        if i==3: n=a.new(); a(f'{n}:;ldh a,[$18];cp 152;jr nz,{n}'); a.pad(84)
        else: a.pad(87)
        sample(a)
    a.t=0; header(a); a('ld a,$D1;ldh [$10],a'); a.pad(87); sample(a); a('xor a;ldh [$0F],a;jp first')
# ---- between the scenes
def rest(a,I):
    def wait(): # the beginning of the pause after a line
        n,m=a.new(),a.new(); a(f'{n}:;{STAT};and 3;cp 3;jr nz,{n};{m}:;{STAT};and 3;jr nz,{m}')
    def vsync(): n=a.new(); a(f'{n}:;ldh a,[$18];cp 144;jr nz,{n}')
    def off(): vsync(); a('xor a;ldh [$10],a')
    a.label('boot'); a('di;ld sp,$DFF0;xor a;ldh [$45],a;ldh [$0F],a;ldh [$FF],a')
    n=a.new(); a(f'ldh a,[$10];rlca;jr nc,{n}'); off(); a(n+':')
    # empty memory
    n=a.new(); a(f'ld hl,$8000;{n}:;xor a;ld [hl+],a;ld a,h;cp $A0;jr nz,{n}')
    n=a.new(); a(f'ld hl,$C000;{n}:;xor a;ld [hl+],a;ld a,h;cp $D8;jr nz,{n}')
    n=a.new(); a(f'ld hl,$FE00;ld b,160;{n}:;xor a;ld [hl+],a;dec b;jr nz,{n}')
    n=a.new(); a(f'ld c,$80;xor a;{n}:;ld [c],a;inc c;jr nz,{n}'.replace('ld [c],a','ldc'))
    # pictures of the sparks
    n=a.new(); a(f'ld de,sparks;ld hl,$8000;ld b,64;{n}:;ld a,[de];inc de;ld [hl+],a;dec b;jr nz,{n}')
    NS=20
    for i in range(NS):
        ad=0xFE00+i*4; a('ld a,$%02X;ld [$%04X],a;ld a,%d;ld [$%04X],a'%(0 if i<5 else 1 if i<14 else 2,ad+2,0,ad+3))
    # the map: every cell has its own place
    a('ld hl,$9800;ld de,cells;ld b,18;_m1:;ld c,20;_m2:;ld a,[de];ld [hl+],a;inc de;dec c;jr nz,_m2;push de;ld de,12;add hl,de;pop de;dec b;jr nz,_m1')
    # sound: two channels stand still on the high part of their wave, their volume is the sound
    a('ld a,$04;ldh [$07],a;ld a,8;ldh [$11],a')
    a('ld a,$E4;ldh [$14],a;ld a,$1B;ldh [$14],a;ld a,$FF;ldh [$1B],a')
    a('ld a,4;ldh [$%02X],a;xor a;ldh [$0F],a;ld a,1;ldh [$FF],a;ld a,$D0;ldh [$10],a;ei'%SCN)
    a('jp load')
    # the sound channels are set to the high part of their wave again before every scene
    a.label('voice')
    a('xor a;ldh [$46],a;ldh [$45],a;ld a,$80;ldh [$45],a;ld a,$55;ldh [$44],a;xor a;ldh [$46],a;ld a,$C0;ldh [$22],a;ldh [$25],a;xor a;ldh [$20],a')
    a('ld a,$8B;ldh [$21],a;ldh [$27],a;ld a,$C0;ldh [$23],a;ldh [$28],a;ld a,$87;ldh [$24],a;ldh [$29],a') # one step of the wave takes 64 cycles
    n=a.new(); a.t=0; a(f'ld b,58;{n}:;dec b;jr nz,{n}') # 3.6 steps on
    a('xor a;ldh [$23],a;ldh [$28],a;ld a,$80;ldh [$24],a;ldh [$29],a')
    n=a.new(); a(f'ld c,$30;ld a,$FF;{n}:;ldc;inc c;bit 6,c;jr z,{n};ld a,$80;ldh [$2A],a;xor a;ldh [$2C],a;ld a,$F0;ldh [$2E],a;ld a,$87;ldh [$2D],a;ldh a,[$%02X];cp 4;jr z,_silent;ld a,$77;ldh [$46],a;_silent:'%SCN) # the wave channel plays a straight line
    a('ret')
    # a scene is over: how long, the check, black, the next one. 30 display pictures all in all
    a.label('done')
    a('ld sp,$DFF0;ld a,%d;ldh [$%02X],a;xor a;ldh [$0F],a;ldh [$46],a;ld a,1;ldh [$FF],a;ld a,$D0;ldh [$10],a;ei'%(HOLD,TICK))
    a('ld a,$FF;ldh [$1B],a')
    a('ldh a,[$%02X];cp 5;jp z,nohash;cp 6;jp z,again'%SCN)
    # keep the clock of this scene
    a('add a;add a;ld e,a;ld d,$C7;ld hl,$FF%02X;ld b,4;_k1:;ld a,[hl+];ld [de],a;inc de;dec b;jr nz,_k1'%ACC)
    # two sums over the whole picture memory: bc adds up the words, $A0 adds up the sums. 32 (Game Boy: 16) bytes in the pause of a line
    a('ld bc,0;xor a;ldh [$A0],a;ldh [$A1],a')
    for b in (0,):
        o=a.new(); a(f'xor a;ldh [$A2],a;ld a,$80;ldh [$A3],a;{o}:;di;ldh a,[$A2];ld l,a;ldh a,[$A3];ld h,a;ld sp,hl;ld hl,0'); wait()
        a(';'.join(['pop de;add hl,de']*8)+';ld sp,$DFF0;ei')
        a('add hl,bc;ld b,h;ld c,l;ldh a,[$A0];add c;ldh [$A0],a;ldh a,[$A1];adc b;ldh [$A1],a')
        a(f'ldh a,[$A2];add %d;ldh [$A2],a;ldh a,[$A3];adc 0;ldh [$A3],a;cp $9C;jp nz,{o}'%16)
    a('ldh a,[$A0];ld e,a;ldh a,[$A1];ld d,a;push bc') # mix with what was there: turned by five bits
    h=HA
    a('ld b,5;_r1:;ldh a,[$%02X];rla;ldh a,[$%02X];rla;ldh [$%02X],a;ldh a,[$%02X];rla;ldh [$%02X],a;ldh a,[$%02X];rla;ldh [$%02X],a;ldh a,[$%02X];rla;ldh [$%02X],a;dec b;jr nz,_r1'%(h+3,h,h,h+1,h+1,h+2,h+2,h+3,h+3))
    a('ldh a,[$%02X];xor e;ldh [$%02X],a;ldh a,[$%02X];xor d;ldh [$%02X],a;pop hl;ldh a,[$%02X];xor l;ldh [$%02X],a;ldh a,[$%02X];xor h;ldh [$%02X],a'%(h,h,h+1,h+1,h+2,h+2,h+3,h+3))
    a.label('nohash')
    # which one now: 5 title, 0-3, 4 results
    a.label('load'); a('ldh a,[$%02X];inc a;cp 6;jr nz,_l1;xor a;_l1:;ldh [$%02X],a'%(SCN,SCN))
    a('cp 6;ld l,a;add a;add l;ld l,a;ld h,0;ld de,where;add hl,de') # bank and page
    a('ld a,[hl+];ld c,a;ld [$B000],a;ld a,[hl+];ld b,a;ld a,c;or a;jr nz,_l2;ld a,b;ld [$0001],a;_l2:;ld h,[hl];ld l,0')
    # every scene: the first picture (5760), then the start
    a('ld d,h;ld e,l;ld hl,$8100;_g1:'); wait(); a(';'.join(['ld a,[de];inc de;ld [hl+],a']*8)); a('ld a,h;cp $8C;jr nz,_g2;ld a,l;cp $40;_g2:;ld a,h;cp $97;jr nz,_g1;ld a,l;cp $80;jr nz,_g1;push de')
    a('ldh a,[$%02X];cp 4;call z,numbers'%SCN)
    a('_w2:;halt;nop;ldh a,[$%02X];cp 30;jr c,_w2;di'%TICK)
    a('ldh a,[$%02X];cp 5;jr nz,_z1;_z1:'%SCN)
    # colours on, sparks away, the clock at zero, and off at a counted moment
    a('ld hl,$FE00;ld de,4;ld b,40;xor a;_s1:;ld [hl],a;add hl,de;dec b;jr nz,_s1')
    a('ld a,$1B;ldh [$1B],a')
    a('call voice;pop bc;xor a;ldh [$%02X],a;ldh [$%02X],a;ldh [$%02X],a;ldh [$%02X],a'%(ACC,ACC+1,ACC+2,WORST))
    a('ld a,2;ldh [$FF],a;_v1:;ldh a,[$18];cp 152;jr nz,_v1;ld a,$D1;ldh [$10],a;ldh a,[$05];ldh [$%02X],a'%PREV)
    header(a)
    a('xor a;ldh [$0F],a;jp first')
    a.label('again'); a('jr again')
    # ---- the numbers of the last page: b = character, c = colours, de = place on the screen (pointer into the table)
    a.label('numbers'); a('ld hl,fields;xor a;ldh [$%02X],a'%CNT)
    a.label('_n0'); a('push hl;ldh a,[$%02X];ld hl,$C7E0'%CNT) # speed of one scene: 24576000 / clock by taking away
    a('add a;add a;ld e,a;ld d,$C7;ld a,[de];ld c,a;inc de;ld a,[de];ld b,a;inc de;ld a,[de];ld e,a') # e:b:c
    N=(600+HOLD)*40960; a('ld hl,$FF%02X;ld a,$%02X;ld [hl+],a;ld a,$%02X;ld [hl+],a;ld a,$%02X;ld [hl+],a;ld a,$%02X;ld [hl],a;ld d,0;push de;ld de,0'%(0xA0,N&255,N>>8&255,N>>16&255,N>>24))
    a('pop hl') # l = high part of the clock
    a('_q1:;ldh a,[$A0];sub c;ldh [$A0],a;ldh a,[$A1];sbc b;ldh [$A1],a;ldh a,[$A2];sbc l;ldh [$A2],a;ldh a,[$A3];sbc 0;ldh [$A3],a;jr c,_q2;inc de;ld a,d;cp 4;jr nz,_q1;_q2:')
    # de = ten times the speed: hundreds, tens, ones
    a('ld h,d;ld l,e;ld de,-100;ld b,47;_q3:;inc b;add hl,de;jr c,_q3;ld de,100;add hl,de;ld a,b;ldh [$A4],a;ld a,l;ld b,47;_q4:;inc b;sub 10;jr nc,_q4;add 58;ldh [$A7],a;ld a,b;ldh [$A5],a;ld a,46;ldh [$A6],a')
    # the longest picture: 60, 30 or 20
    a('ldh a,[$%02X];add a;add a;add 3;ld e,a;ld d,$C7;ld a,[de];ld b,54;cp %d;jr c,_q5;ld b,51;cp %d;jr c,_q5;ld b,50;_q5:;ld a,b;ldh [$A8],a;ld a,48;ldh [$A9],a'%(CNT,103,172))
    a('pop hl;ld b,6;ld de,$FFA0;ld a,e;add 4;ld e,a;_n1:;push bc;push de;ld a,[de];call sign;pop de;inc de;pop bc;dec b;jr nz,_n1')
    a('ldh a,[$%02X];inc a;ldh [$%02X],a;cp 4;jp nz,_n0'%(CNT,CNT))
    # the check, and what it has to be
    a('ld de,$FF%02X;call hex8;ld de,right;call hex8;ret'%(HA+3))
    a.label('hex8'); a('ld b,4;_x1:;push bc;ld a,[de];swap a;call hex;ld a,[de];call hex;dec de;pop bc;dec b;jr nz,_x1;ret')
    a.label('hex'); a('push de;and 15;add 48;cp 58;jr c,_x2;add 7;_x2:;call sign;pop de;ret')
    # sign: a = character, hl = entry (address low, high, flags): 12 rows of points straight into the cell
    a.label('sign'); a('push hl;sub 32;ld l,a;ld h,0;add hl,hl;add hl,hl;ld d,h;ld e,l;add hl,hl;add hl,de;ld de,font;add hl,de;ld d,h;ld e,l;pop hl;ld c,[hl];inc hl;ld b,[hl];inc hl')
    # bc = place, bit 0 of c: gold
    a('push hl;ld h,b;ld l,c;res 0,l;ld b,12;ld a,c;and 1;ld c,a;_y1:;push bc;ld a,[de];inc de;ld b,a')
    wait()
    a('ld a,b;ld [hl+],a;ld [hl+],a')
    a('pop bc;ld a,l;and 15;jr nz,_y4;push de;ld de,%d;add hl,de;pop de;_y4:;dec b;jr nz,_y1;pop hl;ret'%(19*16))
    for n in ('sparks','cells','where','fields','font'): a.label(n); a.bytes(I[n])
    a.label('right_'); a.bytes(I['right']); a.lab['right']=a.lab['right_']+3
