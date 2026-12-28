# imports.py > imports.s : the ways into the console's system. A program names a function only by its number
F = dict(DbgPrint=0x3, KeDelayExecutionThread=0x5A, KeQueryPerformanceFrequency=0x83, MmAllocatePhysicalMemoryEx=0xBA, MmGetPhysicalAddress=0xBE, VdEnableRingBufferRPtrWriteBack=0x1B6, VdGetSystemCommandBuffer=0x1BD, VdInitializeEngines=0x1C2, VdInitializeRingBuffer=0x1C3, VdSetDisplayMode=0x1D3, VdSetGraphicsInterruptCallback=0x1D5, XAudioRegisterRenderDriverClient=0x1F3, XAudioSubmitRenderDriverFrame=0x1F5, VdSwap=0x25B, KeQuerySystemTime=0x84, NtClose=0xCF, NtCreateFile=0xD2, NtReadFile=0xF0, NtWriteFile=0xFF)
print('\t.section .imports,"ax"\n\t.balign 16\n\t.globl _imports,_nimports')
for n, o in F.items(): print(f'\t.globl {n}\n{n}:\t.long {0x01000000 | o:#x},{0x02000000 | o:#x}\n\tmtctr 11\n\tbctr')
print('_imports:'); [print(f'__imp_{n}:\t.long {o:#x}') for n, o in F.items()]
print('\t.section .names,"a"')
for n in F: print(f'\t.long __imp_{n},{n}')
