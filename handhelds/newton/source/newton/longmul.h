/* longmul.h : the Newton emulator knows the processor of the first Newtons, which has no 32 x 32 = 64 multiply.
   These assembler macros take the place of the commands the compiler writes. The flags stay as they are.
   Only one jump stays in place, so that the compiler's distances stay right. */
#define LM3(name) asm(".macro " #name " lo,hi,a,b\n b 7001f\n .pushsection .text.lm,\"ax\"\n7001: str lr,[sp,#-12]!\n str \\a,[sp,#4]\n str \\b,[sp,#8]\n bl lm_" #name "\n ldr lr,[sp]\n ldr \\lo,[sp,#4]\n ldr \\hi,[sp,#8]\n add sp,sp,#12\n b 7002f\n .popsection\n7002:\n .endm");
#define LM5(name) asm(".macro " #name " lo,hi,a,b\n b 7001f\n .pushsection .text.lm,\"ax\"\n7001: str lr,[sp,#-20]!\n str \\a,[sp,#4]\n str \\b,[sp,#8]\n str \\lo,[sp,#12]\n str \\hi,[sp,#16]\n bl lm_" #name "\n ldr lr,[sp]\n ldr \\lo,[sp,#4]\n ldr \\hi,[sp,#8]\n add sp,sp,#20\n b 7002f\n .popsection\n7002:\n .endm");
LM3(umull) LM3(smull) LM5(umlal) LM5(smlal)
