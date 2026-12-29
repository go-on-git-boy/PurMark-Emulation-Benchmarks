# prog.py : writes the program for the Game Boy (col=0) or the Game Boy Color (col=1). Everything during a scene is timed by counting cycles
from asm import Asm
SP_=[(i,0xFE00+i*4) for i in range(20)]  # the sparks: twenty small things in front
TICK,PREV,ACC,WORST,SCN,HA,CNT,CB,TMP=0x80,0x81,0x82,0x85,0x86,0x87,0x8B,0x8C,0x8D  # quick memory: ticks, last clock, sum of the clock (3), longest picture, scene, check (4), counter, current bank
HOLD=16 # the last picture of a scene stays so many pictures longer
STAT="ldh a,[$41]"
def common_head(a,col):
    a('nop;jp boot'); 
    while a.pc<0x40: a.b(0)
    a('push af;ldh a,[$%02X];inc a;ldh [$%02X],a;pop af;reti'%(TICK,TICK))
    while a.pc<0x100: a.b(0)
    a('nop;jp boot')
    while a.pc<0x150: a.b(0)
def sample(a,col): # 27 cycles. One byte: volume of the two square channels (4 bits), and how loud the wave channel is (2 bits)
    a('ld a,[bc];inc bc;ld d,a;or 8;ldh [$12],a;ldh [$17],a;ld a,d;swap a;ldh [$1C],a;ld a,$87;ldh [$14],a;ldh [$19],a')
def spark(a,n): a.order.append(n); a('pop de;ld a,e;ld [$%04X],a;ld a,d;ld [$%04X],a'%(SP_[n][1],SP_[n][1]+1))
def clock(a): # how long did this picture take? 35 cycles and a few
    a('ldh a,[$05];ld l,a;ldh a,[$%02X];ld h,a;ld a,l;ldh [$%02X],a;sub h;ld l,a;ld h,$%02X;ldh a,[$%02X];add l;ldh [$%02X],a;ldh a,[$%02X];adc 0;ldh [$%02X],a'%(PREV,PREV,0,ACC,ACC,ACC+1,ACC+1))
def clock2(a):
    n=a.new(); a('ldh a,[$%02X];adc 0;ldh [$%02X],a;ldh a,[$%02X];cp l;jr nc,%s;ld a,l;%s:;ldh [$%02X],a'%(ACC+2,ACC+2,WORST,n,n,WORST))
def header(a,col,between=None): # the place of the next picture. Game Boy: channel 2's last volume of this picture stands in it
    n='done'
    if col: a('ld a,[bc];inc bc;ldh [$52],a;ld a,[bc];inc bc;ldh [$51],a')
    a('ld a,[bc];inc bc;ld l,a;ld a,[bc];inc bc;ld h,a;ld sp,hl;ld a,[bc];inc bc;ld e,a;ld a,[bc];inc bc;ld d,a;ld a,[bc];inc bc;ld h,a;cp $FF;jp z,done')
    if between: between()
    elif not col: a('inc bc')
    a('ld a,[bc];ld [$2000],a;ld a,h;ld [$3000],a;ld c,e;ld b,d')
# ---- Game Boy: 8 lines... every line takes 12 bytes, 3 cells in 4 lines
def two(a): a('pop de;ld a,e;ld [hl+],a;ld a,d;ld [hl+],a')
# Nothing here waits for the display: every cycle of the 17556 of a picture is counted, so each volume is written at an exact moment.
# Channel 1 and 2 run at 131072 Hz, far above hearing, and only their volume is heard. mGBA looks at a channel a moment late, just after a write, and then a write in the low part of that wave is heard as a click.
# The wave has 8 parts, one a cycle, 2 of them low; a line is 114 cycles, 2 more than 14 waves. With channel 2 exactly 56 cycles after channel 1, and one cycle more in every even line, no write ever meets the low part (voice sets where it begins).
LEAD=0; LINE0=44+10*114 # from the start of line 144 to the first slot: it begins 44 cycles into line 0, the tiles then come in the pause between two lines
def half(a): # 12 cycles: channel 2 gets its next volume
    a('ld a,[bc];inc bc;ldh [$17],a;ld a,$87;ldh [$19],a')
def other(a): # 19 cycles: channel 1 and the wave channel. The channels take turns, so the sound changes 18396 times a second
    a('ld a,[bc];inc bc;ld d,a;swap a;ldh [$1C],a;ld a,d;ldh [$12],a;ld a,$87;ldh [$14],a')
def frame_gb(a):
    a.label('first'); k=0; a.t=0
    def tiles(n): # n times two lines of points
        nonlocal k
        for _ in range(n):
            if k%8==0: a.order.append('t'); a('pop hl')
            two(a); k+=1
    S=lambda x,y:(lambda:[spark(a,n) for n in range(x,y)]); T=lambda n:(lambda:tiles(n))
    V=[(lambda:clock(a),lambda:(clock2(a),spark(a,0)))]+[(S(q,q+3),S(q+3,q+5)) for q in (1,6,11)]+[(S(16,19),S(19,20))]+[(T(4),T(4))]*4 # 9 of the ten lines without a picture
    for y in range(154):
        o=114*y+(1-y%2); a.pad(o); other(a)
        if y<144:
            tiles(4)
            if y==71: a('ld a,$83;ldh [$40],a')
            elif k%8==0: a.order.append('t'); a('pop hl'); k+=8; 
            a.pad(o+19+44); half(a); 
            if k%8==0 and y!=71: # its place was taken from the stack before
                k-=8; two(a); k+=1
            else: tiles(1)
        elif y<153: V[y-144][0](); a.pad(o+63); half(a); V[y-144][1]()
        else: header(a,0,lambda:(a.pad(o+63),half(a))); a('ld a,$93;ldh [$40],a')
    a.pad(114*154-4+1-1); a('jp first'); assert a.t==114*154,a.t
# ---- Game Boy Color
def prep(a): a.order.append('t'); a('pop hl;pop de;ld [hl],e;set 2,h;ld [hl],d;ld a,d;rra;rra;rra;ldh [$4F],a;ld a,e;swap a;ld e,a;and $0F;ldh [$53],a;ld a,e;ldh [$54],a')
OP,ROW,PS=0x90,0x91,0x92 # quick memory: next spark, rows left, which half of the palettes
def spark2(a): a.order.append('s'); a('pop de;ldh a,[$%02X];ld l,a;add 4;ldh [$%02X],a;ld h,$FE;ld [hl],e;inc l;ld [hl],d'%(OP,OP))
def start(a): a('xor a;ldh [$%02X],a;ld a,17;ldh [$%02X],a;ld a,$80;ldh [$%02X],a'%(OP,ROW,PS))
def frame_gbc(a):
    a.label('first'); a.t=0; prep(a); before=len(a.order); a.label('row')
    for y in range(8,24): # one row of cells that is gone through 17 times, and the last one
        last=y>=16; l=y&7; pal=l==7 and not last
        if y==16: one=a.order[before:]; a.order[before:]=one*17
        a('halt;nop'); a.t=1
        if pal: # four palettes for the next row
            [a('pop de;ld [hl],e;ld [hl],d') for _ in range(16)]
            a.pad(114); sample(a,1); a('ld [$C7F2],sp;ld hl,$C7F0;ld a,[hl+];ld h,[hl];ld l,a;ld sp,hl'); a.pad(156)
        else:
            a('nop;nop;nop;xor a;ldh [$55],a'); a.t+=16
            if l==1 and not last: prep(a); a('xor a;ldh [$55],a'); a.t+=16; a.pad(80)
            a.pad(25) if a.t<=25 else 0; sample(a,1)
            if l in(2,3) and not last: spark2(a)
            if l==4 and not last: a('ldh a,[$%02X];dec a;ldh [$%02X],a'%(ROW,ROW))
            if l==4 and last: clock(a); clock2(a)
            a.pad(139)
        sample(a,1); a('xor a;ldh [$0F],a')
        if l==6 and not last: a('ldh a,[$%02X];ldh [$68],a;xor $20;ldh [$%02X],a;ld [$C7F0],sp;ld hl,$C7F2;ld a,[hl+];ld h,[hl];ld l,a;ld sp,hl;ld hl,$FF69'%(PS,PS))
        elif pal: prep(a); a('ldh a,[$%02X];or a;jp nz,row'%ROW)
        elif not(last and l==7): prep(a)
    # the 20 pieces of the time without picture; one sample ends each
    U=87; first=[1]; cnt=[0]
    def slot(f,wait=0):
        a.t=4 if first[0] else 0; first[0]=0; f()
        if wait: n=a.new(); a(f'{n}:;ldh a,[$44];cp 152;jr nz,{n}'); a.t=0; a.pad(26)
        else: a.pad(U)
        sample(a,1); cnt[0]+=1
    def dma(n): a('ld a,%d;ldh [$55],a'%(n-1)); a.t+=n*16
    def setup(bank,src): a('ld a,%d;ldh [$4F],a;ld a,$%02X;ldh [$51],a;xor a;ldh [$52],a;ldh [$54],a;ld a,$98;ldh [$53],a'%(bank,src))
    slot(lambda:(setup(0,0xC0),dma(3)))
    for _ in range(6): slot(lambda:dma(5))
    slot(lambda:(dma(3),))
    slot(lambda:(setup(1,0xC4),dma(3)))
    for _ in range(6): slot(lambda:dma(5))
    slot(lambda:(dma(3),),1)
    slot(lambda:(a('ld a,$A0;ldh [$68],a;ld sp,$D020;ld hl,$FF69'),[a('pop de;ld [hl],e;ld [hl],d') for _ in range(8)]))
    slot(lambda:([a('pop de;ld [hl],e;ld [hl],d') for _ in range(8)],a('ld [$C7F2],sp')))
    slot(lambda:header(a,1)); slot(lambda:start(a)); assert cnt[0]==20,cnt
    a('xor a;ldh [$0F],a;jp first')
# ---- between the scenes
def rest(a,col,I):
    def wait(): # the beginning of the pause after a line
        n,m=a.new(),a.new(); a(f'{n}:;{STAT};and 3;cp 3;jr nz,{n};{m}:;{STAT};and 3;jr nz,{m}')
    def vsync(): n=a.new(); a(f'{n}:;ldh a,[$44];cp 144;jr nz,{n}')
    def off(): vsync(); a('xor a;ldh [$40],a')
    def bank(b): a('ld a,$%02X;ld [$2000],a;ld a,$%02X;ld [$3000],a'%(b&255,b>>8))
    a.label('boot'); a('di;ld sp,$DFF0;xor a;ldh [$26],a;ldh [$0F],a;ldh [$FF],a')
    n=a.new(); a(f'ldh a,[$40];rlca;jr nc,{n}'); off(); a(n+':')
    a('ld a,c;ld [$DFFE],a;cp $14;call z,sgb_start') # the Super Game Boy starts with 14 in c. A Game Boy skips all of this
    if col: a('ldh a,[$4D];rlca;jr c,fast;ld a,$30;ldh [$00],a;ld a,1;ldh [$4D],a;stop;fast:')
    # empty memory
    for b in ((1,0) if col else (0,)):
        if col: a(f'ld a,{b};ldh [$4F],a')
        n=a.new(); a(f'ld hl,$8000;{n}:;xor a;ld [hl+],a;ld a,h;cp $A0;jr nz,{n}')
    n=a.new(); a(f'ld hl,$C000;{n}:;xor a;ld [hl+],a;ld a,h;cp $D8;jr nz,{n}')
    n=a.new(); a(f'ld hl,$FE00;ld b,160;{n}:;xor a;ld [hl+],a;dec b;jr nz,{n}')
    n=a.new(); a(f'ld c,$80;xor a;{n}:;ld [c],a;inc c;jr nz,{n}'.replace('ld [c],a','ldc'))
    # pictures of the sparks
    if col: a('ld a,1;ldh [$4F],a')
    n=a.new(); a(f'ld de,sparks;ld hl,${"8F80" if col else "8000"};ld b,64;{n}:;ld a,[de];inc de;ld [hl+],a;dec b;jr nz,{n}')
    if col: a('xor a;ldh [$4F],a')
    NS=34 if col else 20
    for i in range(NS):
        ad=0xFE00+i*4; a('ld a,$%02X;ld [$%04X],a;ld a,%d;ld [$%04X],a'%((0xF8 if col else 0)+(0 if i<5 else 1 if i<14 else 2),ad+2,8 if col else 0,ad+3))
    # the map: every cell has its own place
    if col:
        pass
    else:
        a('ld hl,$9800;ld de,cells;ld b,18;_m1:;ld c,20;_m2:;ld a,[de];ld [hl+],a;inc de;dec c;jr nz,_m2;push de;ld de,12;add hl,de;pop de;dec b;jr nz,_m1')
    # sound: two channels stand still on the high part of their wave, their volume is the sound
    a('ld a,$04;ldh [$07],a;ld a,8;ldh [$41],a')
    if not col: a('ld a,$E4;ldh [$48],a;xor a;ldh [$47],a')
    a('ld a,4;ldh [$%02X],a;xor a;ldh [$0F],a;ld a,1;ldh [$FF],a;ld a,$91;ldh [$40],a;ei'%SCN)
    if col: a('call black')
    if not col: a('di;xor a;ldh [$0F],a;halt;nop;call voice;ei')
    a('jp load')
    # the sound channels are set to the high part of their wave again before every scene
    a.label('voice')
    if not col: # once, at the start: both at the highest pitch, and never stopped again
        a('xor a;ldh [$26],a;ld a,$80;ldh [$26],a;ld a,$44;ldh [$24],a;xor a;ldh [$25],a;ldh [$10],a;ld a,$C0;ldh [$11],a;ldh [$16],a;ld a,$FF;ldh [$12],a;ldh [$17],a'); a('ld a,$FF;ldh [$13],a;ld a,$87;ldh [$14],a;ld a,$FF;ldh [$18],a;ld a,$87;ldh [$19],a')
        for r in ('$13','$18'): a('ld a,$FE;ldh [%s],a;ld a,$FF;ldh [%s],a'%(r,r)) # five cycles at half that pitch: the wave is two parts later now, so that all writes meet its high part
        n=a.new(); a(f'ld c,$30;ld a,$FF;{n}:;ldc;inc c;bit 6,c;jr z,{n};ld a,$80;ldh [$1A],a;ld a,$20;ldh [$1C],a;ld a,$F0;ldh [$1D],a;ld a,$87;ldh [$1E],a;ret')
    else:
        a('xor a;ldh [$25],a;ldh [$26],a;ld a,$80;ldh [$26],a;ld a,$44;ldh [$24],a;xor a;ldh [$25],a;ld a,$C0;ldh [$11],a;ldh [$16],a;xor a;ldh [$10],a')
        a('ld a,$B8;ldh [$12],a;ldh [$17],a;ld a,$C0;ldh [$13],a;ldh [$18],a;ld a,$87;ldh [$14],a;ldh [$19],a') # one step of the wave takes 64 cycles
        n=a.new(); a.t=0; a(f'ld b,{(58*(2 if col else 1))};{n}:;dec b;jr nz,{n}') # 3.6 steps on
        a('ld a,$FF;ldh [$13],a;ldh [$18],a;ld a,$87;ldh [$14],a;ldh [$19],a') # the highest pitch, far above hearing: a restart need not put the wave back to its beginning (mGBA doesn\'t do that)
        n=a.new(); a(f'ld c,$30;ld a,$FF;{n}:;ldc;inc c;bit 6,c;jr z,{n};ld a,$80;ldh [$1A],a;xor a;ldh [$1C],a;ld a,$F0;ldh [$1D],a;ld a,$87;ldh [$1E],a;ldh a,[$%02X];cp 4;jr z,_silent;ld a,$77;ldh [$25],a;_silent:'%SCN) # the wave channel plays a straight line
    a('ret')
    # black pictures
    if col:
        a.label('black'); a('halt;nop;ld a,$80;ldh [$68],a;ld b,64;_b1:;xor a;ldh [$69],a;dec b;jr nz,_b1;ret')
    # a scene is over: how long, the check, black, the next one. 30 display pictures all in all
    a.label('done')
    if col: a('ld a,$80;ldh [$68],a;ld hl,$FF69;xor a;'+';'.join(['ld [hl],a']*64)) # black before the first line of the next picture
    a('ld sp,$DFF0;ld a,%d;ldh [$%02X],a;xor a;ldh [$0F],a;ldh [$25],a;ld a,1;ldh [$FF],a;ld a,$91;ldh [$40],a;ei'%(HOLD,TICK))
    if not col: a('xor a;ldh [$47],a')
    a('ldh a,[$%02X];cp 5;jp z,nohash;cp 6;jp z,again'%SCN)
    # keep the clock of this scene
    a('add a;add a;ld e,a;ld d,$C7;ld hl,$FF%02X;ld b,4;_k1:;ld a,[hl+];ld [de],a;inc de;dec b;jr nz,_k1'%ACC)
    # two sums over the whole picture memory: bc adds up the words, $A0 adds up the sums. 32 (Game Boy: 16) bytes in the pause of a line
    a('ld bc,0;xor a;ldh [$A0],a;ldh [$A1],a')
    for b in ((0,1) if col else (0,)):
        if col: a(f'ld a,{b};ldh [$4F],a')
        o=a.new(); a(f'xor a;ldh [$A2],a;ld a,$80;ldh [$A3],a;{o}:;di;ldh a,[$A2];ld l,a;ldh a,[$A3];ld h,a;ld sp,hl;ld hl,0'); wait()
        a(';'.join(['pop de;add hl,de']*(16 if col else 8))+';ld sp,$DFF0;ei')
        a('add hl,bc;ld b,h;ld c,l;ldh a,[$A0];add c;ldh [$A0],a;ldh a,[$A1];adc b;ldh [$A1],a')
        a(f'ldh a,[$A2];add %d;ldh [$A2],a;ldh a,[$A3];adc 0;ldh [$A3],a;cp $9C;jp nz,{o}'%(32 if col else 16))
    a('ldh a,[$A0];ld e,a;ldh a,[$A1];ld d,a;push bc') # mix with what was there: turned by five bits
    h=HA
    a('ld b,5;_r1:;ldh a,[$%02X];rla;ldh a,[$%02X];rla;ldh [$%02X],a;ldh a,[$%02X];rla;ldh [$%02X],a;ldh a,[$%02X];rla;ldh [$%02X],a;ldh a,[$%02X];rla;ldh [$%02X],a;dec b;jr nz,_r1'%(h+3,h,h,h+1,h+1,h+2,h+2,h+3,h+3))
    a('ldh a,[$%02X];xor e;ldh [$%02X],a;ldh a,[$%02X];xor d;ldh [$%02X],a;pop hl;ldh a,[$%02X];xor l;ldh [$%02X],a;ldh a,[$%02X];xor h;ldh [$%02X],a'%(h,h,h+1,h+1,h+2,h+2,h+3,h+3))
    a.label('nohash')
    # which one now: 5 title, 0-3, 4 results
    a.label('load'); a('ldh a,[$%02X];inc a;cp 6;jr nz,_l1;xor a;_l1:;ldh [$%02X],a'%(SCN,SCN))
    a('cp 6;ld l,a;add a;add l;ld l,a;ld h,0;ld de,where;add hl,de;ld a,[hl+];ld [$2000],a;ld a,[hl+];ld [$3000],a;ld h,[hl];ld l,0') # bank and page
    a('push hl;ld a,[$DFFE];cp $14;jr nz,_l2;ldh a,[$%02X];swap a;ld e,a;ld d,0;ld hl,colours;add hl,de;call packet;_l2:;pop hl'%SCN)
    # every scene: the first picture (5760), then for the colour one its cells and palettes, then the start
    if col:
        a('ld a,h;ldh [$51],a;xor a;ldh [$52],a;ldh [$4F],a;ld a,$80;ldh [$53],a;xor a;ldh [$54],a;ld de,360')
        a('_g1:;%s;and 3;jr z,_g1;_g2:;%s;and 3;jr nz,_g2'%(STAT,STAT)) # the start of a pause
        a('xor a;ldh [$55],a;dec de;ld a,e;cp 104;jr nz,_g3;ld a,d;or a;jr nz,_g3;ld a,1;ldh [$4F],a;ld a,$80;ldh [$53],a;xor a;ldh [$54],a;_g3:;ld a,d;or e;jr nz,_g1')
        a('ld de,5760;add hl,de;ld de,$C000;ld bc,$800;_c1:;ld a,[hl+];ld [de],a;inc de;ld a,d;cp $C7;jr nz,_c1;ld bc,-1792+2048;ld de,$D000;_c2:;ld a,[hl+];ld [de],a;inc de;ld a,d;cp $D2;jr nz,_c2;_c3:;ld a,[hl+];ld [de],a;inc de;ld a,e;cp $68;jr nz,_c3'.replace('ld bc,$800;','').replace('ld bc,-1792+2048;',''))
        a('push hl')
        # the map as well
        for b,s in ((0,'C0'),(1,'C4')):
            a(f'ld a,{b};ldh [$4F],a;ld a,${s};ldh [$51],a;xor a;ldh [$52],a;ldh [$54],a;ld a,$98;ldh [$53],a;ld b,36;_h{b}:;%s;and 3;jr z,_h{b};_i{b}:;%s;and 3;jr nz,_i{b};xor a;ldh [$55],a;dec b;jr nz,_h{b}'%(STAT,STAT))
    else:
        a('ld d,h;ld e,l;ld hl,$8100;_g1:'); wait(); a(';'.join(['ld a,[de];inc de;ld [hl+],a']*8)); a('ld a,h;cp $8C;jr nz,_g2;ld a,l;cp $40;_g2:;ld a,h;cp $97;jr nz,_g1;ld a,l;cp $80;jr nz,_g1;push de')
    a('ldh a,[$%02X];cp 4;call z,numbers'%SCN)
    a.label('again') if 0 else None
    a('_w2:;halt;nop;ldh a,[$%02X];cp 30;jr c,_w2;di'%TICK)
    a('ldh a,[$%02X];cp 5;jr nz,_z1;_z1:'%SCN)
    # colours on, sparks away, the clock at zero, and off at a counted moment
    a('ld hl,$FE00;ld de,4;ld b,40;xor a;_s1:;ld [hl],a;add hl,de;dec b;jr nz,_s1')
    if col: a('ld a,$80;ldh [$68],a;ld hl,$D000;ld b,64;_p1:;ld a,[hl+];ldh [$69],a;dec b;jr nz,_p1;ld a,$80;ldh [$6A],a;ld b,8;_p2:;ld a,[hl+];ldh [$6B],a;dec b;jr nz,_p2'.replace('ld a,$80;ldh [$6A],a;','ld a,$40;ld [$C7F2],a;ld a,$D0;ld [$C7F3],a;ld hl,$D260;ld a,$80;ldh [$6A],a;'))
    else: a('ld a,$E4;ldh [$47],a')
    if col: a('call voice')
    a('pop bc;xor a;ldh [$%02X],a;ldh [$%02X],a;ldh [$%02X],a;ldh [$%02X],a'%(ACC,ACC+1,ACC+2,WORST))
    if col:
        a('ld a,2;ldh [$FF],a;_v1:;ldh a,[$44];cp 152;jr nz,_v1;ld a,$93;ldh [$40],a;ldh a,[$05];ldh [$%02X],a'%PREV); header(a,col); start(a); a('xor a;ldh [$0F],a;jp first')
    else: # from the start of line 144 on, counted
        a('ld a,1;ldh [$FF],a;xor a;ldh [$0F],a;halt;nop'); a.t=3; a('ldh a,[$%02X];ld h,$77;cp 4;JRNZ1;ld h,0'%SCN); a.t-=2; a('ld a,h;ldh [$25],a;ld a,$93;ldh [$40],a;ldh a,[$05];ldh [$%02X],a'%PREV); header(a,col); a.pad(LINE0-4-LEAD); a('jp first')
    a.label('again'); a('jr again')
    # ---- the numbers of the last page: b = character, c = colours, de = place on the screen (pointer into the table)
    a.label('numbers'); a('ld hl,fields;xor a;ldh [$%02X],a'%CNT)
    if col: a('xor a;ldh [$4F],a')
    a.label('_n0'); a('push hl;ldh a,[$%02X];ld hl,$C7E0'%CNT) # speed of one scene: 24576000 / clock by taking away
    a('add a;add a;ld e,a;ld d,$C7;ld a,[de];ld c,a;inc de;ld a,[de];ld b,a;inc de;ld a,[de];ld e,a') # e:b:c
    N=(600+HOLD)*40960*(2 if col else 1); a('ld hl,$FF%02X;ld a,$%02X;ld [hl+],a;ld a,$%02X;ld [hl+],a;ld a,$%02X;ld [hl+],a;ld a,$%02X;ld [hl],a;ld d,0;push de;ld de,0'%(0xA0,N&255,N>>8&255,N>>16&255,N>>24))
    a('pop hl') # l = high part of the clock
    a('_q1:;ldh a,[$A0];sub c;ldh [$A0],a;ldh a,[$A1];sbc b;ldh [$A1],a;ldh a,[$A2];sbc l;ldh [$A2],a;ldh a,[$A3];sbc 0;ldh [$A3],a;jr c,_q2;inc de;ld a,d;cp 4;jr nz,_q1;_q2:')
    # de = ten times the speed: hundreds, tens, ones
    a('ld h,d;ld l,e;ld de,-100;ld b,47;_q3:;inc b;add hl,de;jr c,_q3;ld de,100;add hl,de;ld a,b;ldh [$A4],a;ld a,l;ld b,47;_q4:;inc b;sub 10;jr nc,_q4;add 58;ldh [$A7],a;ld a,b;ldh [$A5],a;ld a,46;ldh [$A6],a')
    # the longest picture: 60, 30 or 20
    a('ldh a,[$%02X];add a;add a;add 3;ld e,a;ld d,$C7;ld a,[de];ld b,54;cp %d;jr c,_q5;ld b,51;cp %d;jr c,_q5;ld b,50;_q5:;ld a,b;ldh [$A8],a;ld a,48;ldh [$A9],a'%(CNT,103*(2 if col else 1),min(255,172*(2 if col else 1))))
    a('pop hl;ld b,6;ld de,$FFA0;ld a,e;add 4;ld e,a;_n1:;push bc;push de;ld a,[de];call sign;pop de;inc de;pop bc;dec b;jr nz,_n1')
    a('ldh a,[$%02X];inc a;ldh [$%02X],a;cp 4;jp nz,_n0'%(CNT,CNT))
    # the check, and what it has to be
    a('ld de,$FF%02X;call hex8;ld de,right;call hex8;ret'%(HA+3))
    a.label('hex8'); a('ld b,4;_x1:;push bc;ld a,[de];swap a;call hex;ld a,[de];call hex;dec de;pop bc;dec b;jr nz,_x1;ret')
    a.label('hex'); a('push de;and 15;add 48;cp 58;jr c,_x2;add 7;_x2:;call sign;pop de;ret')
    # sign: a = character, hl = entry (address low, high, flags): 12 rows of points straight into the cell
    a.label('sign'); a('push hl;sub 32;ld l,a;ld h,0;add hl,hl;add hl,hl;ld d,h;ld e,l;add hl,hl;add hl,de;ld de,font;add hl,de;ld d,h;ld e,l;pop hl;ld c,[hl];inc hl;ld b,[hl];inc hl')
    # bc = place, bit 0 of c: gold
    a('push hl;ld h,b;ld l,c;res 0,l;ld b,12;ld a,c;and 1;jr z,_y0;ld a,$FF;_y0:;ld c,a;_y1:;push bc;ld a,[de];inc de;ld b,a')
    wait()
    if col: a('ld a,c;or a;jr z,_y2;ld a,b;ld [hl+],a;xor a;ld [hl+],a;jr _y3;_y2:;xor a;ld [hl+],a;ld a,b;ld [hl+],a;_y3:')
    else: a('ld a,c;and b;ld [hl+],a;ld a,b;ld [hl+],a')
    a('pop bc;ld a,l;and 15;jr nz,_y4;push de;ld de,%d;add hl,de;pop de;_y4:;dec b;jr nz,_y1;pop hl;ret'%(19*16))
    # ---- the Super Game Boy: packets of 16 bytes over the wires of the buttons, and blocks of 4096 bytes that it takes from the screen
    a.label('packet'); a('xor a;ldh [$00],a;nop;nop;nop;ld a,$30;ldh [$00],a;ld b,16;_pk1:;ld a,[hl+];ld e,a;ld c,8;_pk2:;srl e;ld a,$20;jr nc,_pk3;ld a,$10;_pk3:;ldh [$00],a;nop;nop;ld a,$30;ldh [$00],a;nop;nop;dec c;jr nz,_pk2;dec b;jr nz,_pk1;ld a,$20;ldh [$00],a;nop;nop;ld a,$30;ldh [$00],a;ret')
    a.label('pictures'); a('_f1:;ldh a,[$44];cp 144;jr nz,_f1;_f2:;ldh a,[$44];cp 144;jr z,_f2;dec d;jr nz,_f1;ret') # waits d pictures
    a.label('sgb_start'); a('ld a,$91;ldh [$40],a;xor a;ldh [$47],a;ld d,8;call pictures;ld hl,freeze;call packet;ld d,5;call pictures;ld b,5;ld hl,blocks')
    a('_b1:;push bc;_f3:;ldh a,[$44];cp 144;jr nz,_f3;xor a;ldh [$40],a;ld a,[hl+];ld [$2000],a;ld a,[hl+];ld [$3000],a;ld a,[hl+];push hl;ld h,a;ld l,0;ld de,$8000;_b2:;ld a,[hl+];ld [de],a;inc de;ld a,d;cp $90;jr nz,_b2')
    a('ld hl,$9800;ld b,13;xor a;_b3:;ld c,20;_b4:;ld [hl+],a;inc a;dec c;jr nz,_b4;ld de,12;add hl,de;dec b;jr nz,_b3;ld a,$E4;ldh [$47],a;ld a,$91;ldh [$40],a;ld d,2;call pictures;pop hl;push hl;call packet;ld d,7;call pictures;pop hl;ld de,16;add hl,de;pop bc;dec b;jr nz,_b1')
    a('_f4:;ldh a,[$44];cp 144;jr nz,_f4;xor a;ldh [$40],a;ldh [$47],a;ret')
    pk=lambda *v: bytes(v)+bytes(16-len(v))
    a.label('freeze'); a.bytes(pk(0xB9,1))
    a.label('blocks'); a.bytes(b''.join(bytes(3)+pk(c,v) for c,v in ((0x99,0),(0x99,1),(0xA1,0),(0x59,0),(0xA9,0))))
    a.label('colours'); a.bytes(b''.join(pk(0x51,*sum(([n*4+k,0] for k in range(4)),[]),0xC0|n) for n in range(6)))
    for n in ('sparks','cells','where','fields','font'): a.label(n); a.bytes(I[n])
    a.label('right_'); a.bytes(I['right']); a.lab['right']=a.lab['right_']+3
