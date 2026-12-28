# imports.py > imports.s : the functions of the console's system that the game calls. Each gets a number made from its name, and a small way in
import hashlib
LIBS={'cellGcmSys':['_cellGcmInitBody','cellGcmGetConfiguration','cellGcmGetControlRegister','cellGcmSetFlipMode','cellGcmSetDisplayBuffer','cellGcmSetPrepareFlip','cellGcmGetFlipStatus','cellGcmResetFlipStatus','cellGcmAddressToOffset','cellGcmGetVBlankCount','cellGcmMapMainMemory','cellGcmGetLabelAddress','cellGcmSetWaitFlip'],
'cellSysutil':['cellVideoOutConfigure','cellVideoOutGetState','cellVideoOutGetResolution','cellSysutilRegisterCallback','cellSysutilCheckCallback'],
'cellAudio':['cellAudioInit','cellAudioPortOpen','cellAudioPortStart','cellAudioGetPortConfig'],
'sysPrxForUser':['sys_ppu_thread_create','sys_process_exit'],
'cellSysmodule':['cellSysmoduleLoadModule']}
END=bytes.fromhex('6759659904250490566427499489741A')
print('# made by imports.py')
for l,fs in LIBS.items():
    nid=[int.from_bytes(hashlib.sha1(f.encode()+END).digest()[:4],'little') for f in fs]
    print(f'.section .stubs,"a"\n.byte 0x2C,0\n.short 1,9,{len(fs)},0,0\n.long 0,{l}_n,{l}_i,{l}_a,0,0,0,0')
    print(f'.section .nids,"a"\n{l}_n: .asciz "{l}"\n.balign 4\n{l}_i: .long '+','.join(hex(n) for n in nid))
    print(f'.section .addrs,"aw"\n.balign 4\n{l}_a:')
    for f in fs: print(f'{f}_p: .long 0')
    for f in fs: print(f'.section .text\n.globl .{f}\n.type .{f},@function\n.{f}: lis 12,{f}_p@ha\n lwz 12,{f}_p@l(12)\n b sys_in\n.section .opd,"aw"\n.globl {f}\n.balign 8\n{f}: .quad .{f},.TOC.@tocbase,0\n.type {f},@function')
