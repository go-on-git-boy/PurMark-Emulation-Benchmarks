; dsp.s: plays the music from the cartridge, 16 bits, one value a sample on both sides (26590906 / (64 * 19) = 21867 a second). After the program of version 2.
; Between the samples it runs the game's rules, the very same sums as logic() in scenes.h (the SAME RUN CHECK proves it): the 68000 asks for some steps and waits.
; The 24 springs and the 96 sparks live here; the 68000 takes a copy after each call.
.org 0xF1B000
X_POS = 0xF1CC00          ; address of the next sample
X_END = 0xF1CC04          ; address after the last one; at or past it: silence
X_CMD = 0xF1CC10          ; 1: run. 0 again: done
X_PART = 0xF1CC14
X_STEP = 0xF1CC18         ; the first step
X_N = 0xF1CC1C            ; how many steps
X_RS = 0xF1CC20           ; the number the chance comes from
X_SHAKE = 0xF1CC24
X_SINT = 0xF1CC28         ; where the tables lie
X_PUSH = 0xF1CC2C
X_GS = 0xF1B600           ; 24 longs
X_GV = 0xF1B660           ; 24 longs
X_BITS = 0xF1B6C0         ; 96 times x y z vx vy vz life, a long each
part = r20
step = r21
left = r22
rs = r23
 movei #start,r0
 jump (r0)
 nop
.org 0xF1B010             ; I2S
sp = r31
fl = r29
 movei #0xF1A100,fl
 load (fl),r28           ; the flags, before anything here changes them: the rules are running
 movei #X_POS,r1
 load (r1),r2
 movei #X_END,r3
 load (r3),r4
 moveq #0,r5
 cmp r4,r2                ; r2 - r4
 jr pl,out
 nop
 loadw (r2),r5
 addqt #2,r2
 store r2,(r1)
out:
 movei #0xF1A148,r0
 store r5,(r0)
 addqt #4,r0
 store r5,(r0)
 bclr #3,r28
 bset #10,r28
 load (sp),r27
 addqt #2,r27
 addqt #4,sp
 jump (r27)
 store r28,(fl)
start:
 movei #0xF1A100,r0
 movei #0xF1CBF0,sp
 moveta sp,sp
 movei #0xF1A150,r1
 moveq #18,r2
 store r2,(r1)
 movei #0xF1A154,r1
 moveq #0x15,r2
 store r2,(r1)
 movei #0x4020,r2         ; sample interrupt on, the other half of the registers for it
 store r2,(r0)
 nop
 nop
idle:
 movei #X_CMD,r0
w1:
 load (r0),r1
 cmpq #0,r1
 jr eq,w1
 nop
 movei #X_PART,r0
 load (r0),part
 addqt #4,r0
 load (r0),step
 addqt #4,r0
 load (r0),left
 addqt #4,r0
 load (r0),rs
onestep:
; --- a new spark, on every every[part]th step: every = 4 2 4 1 ---
 movei #noborn,r1
 moveq #3,r2
 btst #0,part
 jr eq,m0
 nop
 moveq #1,r2
 cmpq #1,part
 jr eq,m0
 nop
 moveq #0,r2
m0:
 and step,r2
 jump ne,(r1)
 nop
 movei #X_BITS+24,r10    ; the first life
 movei #96,r11
 cmpq #3,part
 jr ne,find
 nop
 movei #72,r11
find:
 load (r10),r2
 cmpq #0,r2
 jr eq,born
 nop
 jr mi,born
 nop
 addqt #28,r10
 subq #1,r11
 jr ne,find
 nop
 jump (r1)
 nop
born:
 subq #24,r10            ; x
 movei #rnd,r1
 move pc,r30
 addqt #8,r30
 jump (r1)
 nop
 move r4,r12             ; a
 movei #rnd,r1
 move pc,r30
 addqt #8,r30
 jump (r1)
 nop
 move r4,r13             ; b
 movei #4095,r2
 and r2,r12
 and r2,r13
 movei #2048,r2
 sub r2,r12
 sub r2,r13
 movei #4096,r2          ; life
 move r10,r3
 addqt #24,r3
 store r2,(r3)
 movei #52429,r9         ; a tenth is 52429 / 524288
 move r12,r7             ; vx = a * 6 / 10, cut toward 0
 moveq #6,r2
 imult r2,r7
 move r7,r8
 abs r7
 mult r9,r7
 shrq #19,r7
 btst #31,r8
 jr eq,v1
 nop
 neg r7
v1:
 move r10,r3
 addqt #12,r3
 store r7,(r3)
 move r13,r7             ; vz = b * 6 / 10
 moveq #6,r2
 imult r2,r7
 move r7,r8
 abs r7
 mult r9,r7
 shrq #19,r7
 btst #31,r8
 jr eq,v2
 nop
 neg r7
v2:
 addqt #8,r3
 store r7,(r3)
 movei #p1,r1
 cmpq #1,part
 jump eq,(r1)
 nop
 movei #p2,r1
 cmpq #2,part
 jump eq,(r1)
 nop
 movei #p3,r1
 cmpq #3,part
 jump eq,(r1)
 nop
; part 0: x = a*150+61440, y = -61440-R*50, z = b*150+122880, vy = -1024
 movei #150,r2
 imult r2,r12
 imult r2,r13
 movei #61440,r3
 add r3,r12
 movei #122880,r3
 add r3,r13
 movei #rnd,r1
 move pc,r30
 addqt #8,r30
 jump (r1)
 nop
 movei #4095,r2
 and r2,r4
 moveq #25,r2
 addq #25,r2
 mult r2,r4
 movei #61440,r14
 add r4,r14
 neg r14                 ; y
 movei #-1024,r15        ; vy
 movei #put,r1
 jump (r1)
 nop
p1:                      ; x = (chance ? 61440 : -61440) + a*5, y = -32768, z = R*100-40960, vy = -1638 - R*5/10, vz = -2048
 movei #rnd,r1
 move pc,r30
 addqt #8,r30
 jump (r1)
 nop
 movei #61440,r3
 btst #0,r4
 jr ne,p1x
 nop
 neg r3
p1x:
 moveq #5,r2
 imult r2,r12
 add r3,r12
 movei #rnd,r1
 move pc,r30
 addqt #8,r30
 jump (r1)
 nop
 movei #4095,r2
 and r2,r4
 movei #100,r2
 mult r2,r4
 movei #40960,r13
 neg r13
 add r4,r13              ; z
 movei #rnd,r1
 move pc,r30
 addqt #8,r30
 jump (r1)
 nop
 movei #4095,r2
 and r2,r4
 moveq #5,r2
 mult r2,r4
 movei #52429,r9
 mult r9,r4
 shrq #19,r4             ; R*5/10
 movei #1638,r15
 add r4,r15
 neg r15
 movei #-32768,r14
 movei #-2048,r2
 move r10,r3
 addqt #20,r3
 store r2,(r3)
 movei #put,r1
 jump (r1)
 nop
p2:                      ; x = a*70, y = -R*45-61440, z = b*40+81920, vy = 0
 movei #70,r2
 imult r2,r12
 movei #40,r2
 imult r2,r13
 movei #81920,r3
 add r3,r13
 movei #rnd,r1
 move pc,r30
 addqt #8,r30
 jump (r1)
 nop
 movei #4095,r2
 and r2,r4
 movei #45,r2
 mult r2,r4
 movei #61440,r14
 add r4,r14
 neg r14
 moveq #0,r15
 movei #put,r1
 jump (r1)
 nop
p3:                      ; x = ((chance&3)*2-3)*65536 + a*5, y = -10240, z = 245760, vy = -3481 - R*70/100
 movei #rnd,r1
 move pc,r30
 addqt #8,r30
 jump (r1)
 nop
 moveq #3,r2
 and r2,r4
 shlq #1,r4
 subq #3,r4
 shlq #16,r4
 moveq #5,r2
 imult r2,r12
 add r4,r12
 movei #245760,r13
 movei #rnd,r1
 move pc,r30
 addqt #8,r30
 jump (r1)
 nop
 movei #4095,r2
 and r2,r4
 moveq #7,r2             ; R*70/100 = R*7/10
 mult r2,r4
 movei #52429,r9
 mult r9,r4
 shrq #19,r4
 movei #3481,r15
 add r4,r15
 neg r15
 movei #-10240,r14
put:
 store r12,(r10)
 addqt #4,r10
 store r14,(r10)
 addqt #4,r10
 store r13,(r10)
 addqt #8,r10            ; vy
 store r15,(r10)
noborn:
; --- the sparks fly, fall and bounce: fall = -41 123 41 143 ---
 movei #falls,r2
 move part,r3
 shlq #2,r3
 add r3,r2
 load (r2),r19
 movei #X_BITS,r10
 movei #96,r11
 movei #-2048,r17
 movei #bit,r18
 movei #bnext,r25
bit:
 move r10,r3
 addqt #24,r3
 load (r3),r9            ; life
 cmpq #0,r9
 jump eq,(r25)
 nop
 jump mi,(r25)
 nop
 move r10,r3
 load (r3),r2            ; x
 addqt #12,r3
 load (r3),r4            ; vx
 add r4,r2
 store r2,(r10)
 addqt #4,r3
 load (r3),r5            ; vy
 addqt #4,r3
 load (r3),r6            ; vz
 move r10,r3
 addqt #4,r3
 load (r3),r7            ; y
 add r5,r7
 addqt #4,r3
 load (r3),r8            ; z
 add r6,r8
 store r8,(r3)
 add r19,r5              ; vy falls, 16 bits
 shlq #16,r5
 sharq #16,r5
 cmp r7,r17              ; -2048 - y
 jr pl,nobounce
 nop
 move r17,r7
 moveq #5,r2
 imult r2,r5
 sharq #3,r5
 neg r5
 shlq #16,r5
 sharq #16,r5
nobounce:
 subq #4,r3
 store r7,(r3)           ; y
 addqt #12,r3
 store r5,(r3)           ; vy
 subq #25,r9
 subq #10,r9             ; life - 35
 addqt #8,r3
 store r9,(r3)
bnext:
 addqt #28,r10
 subq #1,r11
 jump ne,(r18)
 nop
; --- the beat: 40 20 40 15 ---
 movei #40,r2
 cmpq #1,part
 jr ne,b1
 nop
 moveq #20,r2
b1:
 cmpq #3,part
 jr ne,b2
 nop
 moveq #15,r2
b2:
 move step,r3
bm:
 sub r2,r3
 jr pl,bm
 nop
 add r2,r3
 movei #X_SHAKE,r10
 load (r10),r4
 cmpq #0,r3
 jr ne,b3
 nop
 movei #4096,r4
b3:
 movei #3686,r2
 mult r2,r4
 shrq #12,r4
 store r4,(r10)
; --- the springs: each goes after a wave ---
 movei #X_SINT,r0
 load (r0),r16
 movei #X_GS,r10
 movei #X_GV,r11
 moveq #0,r12            ; i
 movei #917,r13          ; step * (218 + 26 i), or step * 917
 moveq #0,r14            ; the wave's place of i: 317 i or 379 i
 movei #317,r15
 movei #218,r17
 movei #want,r18
 cmpq #1,part
 jr ne,want
 nop
 movei #379,r15
want:
 cmpq #1,part
 jr ne,w_other
 move r13,r2
 move r17,r2
w_other:
 mult step,r2
 shrq #8,r2
 add r14,r2
 movei #1023,r3
 and r3,r2
 add r2,r2
 add r16,r2
 loadw (r2),r3
 shlq #16,r3
 sharq #16,r3
 cmpq #1,part
 jr ne,w256
 nop
 movei #666,r2
 imult r2,r3
 jr w_have
 nop
w256:
 shlq #8,r3
w_have:
 load (r10),r4           ; gs
 sub r4,r3
 sharq #8,r3             ; (want - gs) >> 8
 load (r11),r5           ; gv
 move r5,r6
 sharq #4,r6
 sub r6,r3
 add r3,r5
 store r5,(r11)
 addqt #4,r10
 addqt #4,r11
 add r15,r14
 addqt #26,r17
 addqt #1,r12
 movei #24,r2
 cmp r2,r12
 jump ne,(r18)
 nop
; --- and they push each other ---
 movei #X_PUSH,r0
 load (r0),r16
 movei #X_GS,r10         ; a
 movei #X_GV,r11
 moveq #0,r12            ; i
 movei #126,r13
 movei #253,r14
 movei #pair,r18
 movei #pskip,r19
 movei #pdone,r25
 movei #outer,r26
outer:
 load (r10),r2           ; a
 moveq #0,r3             ; f
 movei #X_GS,r4
 movei #X_GV,r5
 move r12,r6             ; j < i
 cmpq #0,r6
 jump eq,(r25)
 nop
pair:
 load (r4),r7
 move r2,r8
 sub r7,r8
 sharq #16,r8
 add r13,r8              ; d + 126 has to be 0 to 252
 cmp r14,r8
 jump cc,(r19)
 nop
 addqt #1,r8
 add r8,r8
 add r16,r8
 loadw (r8),r9
 shlq #16,r9
 sharq #16,r9
 add r9,r3
 load (r5),r7
 sub r9,r7
 store r7,(r5)
pskip:
 addqt #4,r4
 subq #1,r6
 jump ne,(r18)
 addqt #4,r5
pdone:
 load (r11),r7
 add r3,r7
 store r7,(r11)
 addqt #4,r10
 addqt #4,r11
 addqt #1,r12
 movei #24,r2
 cmp r2,r12
 jump ne,(r26)
 nop
 movei #X_GS,r10
 movei #X_GV,r11
 movei #24,r12
move_:
 load (r10),r2
 load (r11),r3
 add r3,r2
 store r2,(r10)
 addqt #4,r10
 addqt #4,r11
 subq #1,r12
 jr ne,move_
 nop
; --- the next step ---
 addqt #1,step
 subq #1,left
 movei #onestep,r1
 jump ne,(r1)
 nop
 movei #X_RS,r0
 store rs,(r0)
 movei #X_CMD,r0
 moveq #0,r1
 store r1,(r0)
 movei #idle,r1
 jump (r1)
 nop

; rs = rs * 1103515245 + 12345, the answer in r4 is its upper half
rnd:
 movei #0x4E6D,r5
 movei #0x41C6,r6
 move rs,r3
 shrq #16,r3
 mult r5,r3              ; high * low
 move rs,r4
 mult r6,r4              ; low * high
 add r4,r3
 shlq #16,r3
 move rs,r4
 mult r5,r4              ; low * low
 add r3,r4
 movei #12345,r3
 add r3,r4
 move r4,rs
 shrq #16,r4
 jump (r30)
 nop
falls:
 .long -41,123,41,143
