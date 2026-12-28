; dsp.s: 12 voices from small wave tables, one interrupt per sample. A voice is 4 longs: place, step, loudness left and right, wave address
.org 0xF1B000
X_VOICES = 0xF1CC00
WAVES = 0xF1C000          ; four waves of 128 longs, fifth is noise at 0xF1C800
 movei #start,r0
 jump (r0)
 nop
.org 0xF1B010             ; I2S
sp = r31
fl = r29
 movei #X_VOICES,r14
 moveq #12,r2
 moveq #0,r3              ; left
 jr mix
 moveq #0,r4              ; right
mix:
 load (r14),r5
 load (r14+4),r6
 load (r14+12),r15
 add r6,r5
 store r5,(r14)
 shrq #25,r5
 shlq #2,r5
 load (r15+r5),r7
 load (r14+8),r8
 move r8,r9
 shrq #16,r9
 imult r7,r8
 imult r7,r9
 sharq #7,r8
 sharq #7,r9
 add r9,r3
 add r8,r4
 subq #1,r2
 movei #mix,r10
 jump ne,(r10)
 addqt #16,r14
 movei #0xF1A148,r0
 sharq #4,r3
 sharq #4,r4
 sat16s r3
 sat16s r4
 store r3,(r0)
 addqt #4,r0
 store r4,(r0)
 movei #0xF1A100,fl
 load (fl),r28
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
 movei #0xF1A150,r1       ; 26590906 / (64 * 19) = 21867 samples a second
 moveq #18,r2
 store r2,(r1)
 movei #0xF1A154,r1
 moveq #0x15,r2
 store r2,(r1)
 movei #0x4020,r2         ; sample interrupt on, the other half of the registers for this loop
 store r2,(r0)
 nop
 nop
idle:
 jr idle
 nop
