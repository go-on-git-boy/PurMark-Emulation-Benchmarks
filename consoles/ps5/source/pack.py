#!/usr/bin/env python3
# The console's program file, made from an ordinary linked one:  pack.py stubs out.s   |   pack.py pack in.elf eboot.bin
# Every function of the console's own system is known by an eleven letter code. Nothing of the console's own files is needed.
import struct, sys

IMPORTS = {                                   # library -> functions we call
 'libkernel': {
  'sceKernelAllocateDirectMemory': 'rTXw65xmLIA', 'sceKernelMapDirectMemory': 'L-Q3LEjIbgA', 'sceKernelGetDirectMemorySize': 'pO96TwzOm5E',
  'sceKernelUsleep': '1jfXLRVzisc', 'scePthreadCreate': '6UgtwV+0zb4' },
 'libSceAgc': { 'sceAgcInit': '23LRUSvYu1M', 'sceAgcDcbSetFlip': 'YUeqkyT7mEQ', 'sceAgcSuspendPoint': 'h9z6+0hEydk' },
 'libSceAgcDriver': { 'sceAgcDriverSubmitDcb': 'UglJIZjGssM' },
 'libSceVideoOut': {
  'sceVideoOutOpen': 'Up36PTk687E', 'sceVideoOutRegisterBuffers2': 'rKBUtgRrtbk', 'sceVideoOutSetBufferAttribute2': 'PjS5uASwcV8',
  'sceVideoOutSetFlipRate': 'CBiu4mCE1DA', 'sceVideoOutIsFlipPending': 'zgXifHT9ErY', 'sceVideoOutGetVblankStatus': '1FZBKy8HeNU' },
 'libSceAudioOut': {
  'sceAudioOutInit': 'JfEPXVxhFqA', 'sceAudioOutOpen': 'ekNvsT22rsY', 'sceAudioOutOutput': 'QOQtbeDqsT4' },
}
PAGE = 0x4000

def stubs(out):
    t = '.text\n'; d = '.data\n.balign 8\n'
    for lib in IMPORTS.values():
        for f in lib:
            t += f'.globl {f}\n{f}: jmp *__imp_{f}(%rip)\n'; d += f'.globl __imp_{f}\n__imp_{f}: .quad 0\n'
    open(out, 'w').write(t + d)

def cstr(b, o): return b[o:b.index(0, o)].decode()
def up(x, a): return (x + a - 1) // a * a
def elfhash(s):
    h = 0
    for c in s.encode():
        h = (h << 4) + c; g = h & 0xf0000000; h = (h ^ (g >> 24)) & ~g & 0xffffffff
    return h

def pack(src, dst):
    e = open(src, 'rb').read()
    entry, phoff, shoff = struct.unpack_from('<QQQ', e, 24); phn, _, shn, shstr = struct.unpack_from('<4H', e, 56)
    load = [p for p in (struct.unpack_from('<IIQQQQQQ', e, phoff + 56 * i) for i in range(phn)) if p[0] == 1]
    assert len(load) == 2, load
    sec = [struct.unpack_from('<IIQQQQIIQQ', e, shoff + 64 * i) for i in range(shn)]
    names = {cstr(e, sec[shstr][4] + s[0]): s for s in sec}
    sym, st = names['.symtab'], names['.strtab']; addr = {}
    for o in range(sym[4], sym[4] + sym[5], 24):
        n, info, oth, shx, val, size = struct.unpack_from('<IBBHQQ', e, o)
        if shx: addr[cstr(e, st[4] + n)] = val
    # tables
    s = bytearray(b'\0')
    def name(x):
        o = len(s); s.extend(x.encode() + b'\0'); return o
    dyn = []; libs = list(IMPORTS)
    for i, l in enumerate(libs):                                                    # module numbers begin at 1, library numbers at 0
        dyn += [(1, name(l + '.prx')), (0x61000045, name(l) | 0x0101 << 32 | (i + 1) << 48), (0x61000049, name(l) | 1 << 32 | i << 48), (0x61000019, 9 | i << 48)]
    dyn += [(0x61000043, name('eboot') | 0x0101 << 32), (0x61000011, 0), (0x61000041, name('eboot.elf'))]
    syms = bytearray(24); rela = bytearray(); jump = bytearray(); keys = ['']; plain = 0
    if '.rela.dyn' in names:
        r = names['.rela.dyn']
        for o in range(r[4], r[4] + r[5], 24):
            a, inf, add = struct.unpack_from('<QQq', e, o); assert inf == 8, hex(inf); rela += struct.pack('<QQq', a, inf, add); plain += 1
    for i, l in enumerate(libs):
        for f, nid in IMPORTS[l].items():
            k = f'{nid}#{chr(65 + i)}#{chr(66 + i)}'; keys.append(k); syms += struct.pack('<IBBHQQ', name(k), 0x12, 0, 0, 0, 0)
            jump += struct.pack('<QQq', addr['__imp_' + f], (len(syms) // 24 - 1) << 32 | 7, 0)
    n = len(syms) // 24; nb = 17; bucket = [0] * nb; chain = [0] * n
    for i in range(1, n): h = elfhash(keys[i]) % nb; chain[i] = bucket[h]; bucket[h] = i
    hsh = struct.pack(f'<{2 + nb + n}I', nb, n, *bucket, *chain)
    # the tables are a third loaded part behind the data
    tx, da = load; tb = up(da[3] + da[6], PAGE); d = bytearray()
    def put(x):
        o = len(d); d.extend(x); d.extend(bytes(-len(d) % 16)); return tb + o
    ot = put(s); os_ = put(syms); oj = put(jump); orl = put(rela); oh = put(hsh)
    dyn += [(0x15, 0), (7, orl), (8, len(rela)), (9, 24), (0x6ffffff9, plain), (0x17, oj), (2, len(jump)), (3, addr['pltgot']), (0x14, 7), (6, os_), (11, 24), (5, ot), (10, len(s)), (4, oh),
            (0x20, 0), (0x21, 0), (0x19, 0), (0x1b, 0), (0x1a, 0), (0x1c, 0), (0x6100003f, len(syms)), (0x6100003d, len(hsh)), (0, 0)]
    dy = b''.join(struct.pack('<qQ', *x) for x in dyn); od = put(dy)
    ft = PAGE; fd = up(ft + tx[5], PAGE); fl = up(fd + da[5], PAGE)
    ph = [(1, 5, ft, tx[3], tx[3], tx[5], tx[6], PAGE), (1, 6, fd, da[3], da[3], da[5], da[6], PAGE),
          (0x61000001, 4, fd + addr['procparam'] - da[3], addr['procparam'], addr['procparam'], 0x60, 0x60, 8),
          (2, 6, fl + od - tb, od, od, len(dy), len(dy), 8), (1, 6, fl, tb, tb, len(d), len(d), PAGE)]
    head = b'\x7fELF\x02\x01\x01\x09\x02' + bytes(7) + struct.pack('<HHIQQQIHHHHHH', 0xfe10, 62, 1, entry, 64, 0, 0, 64, 56, len(ph), 64, 0, 0)
    out = bytearray(fl + len(d)); out[0:64] = head
    for i, p in enumerate(ph): out[64 + 56 * i:120 + 56 * i] = struct.pack('<IIQQQQQQ', *p)
    out[ft:ft + tx[5]] = e[tx[2]:tx[2] + tx[5]]; out[fd:fd + da[5]] = e[da[2]:da[2] + da[5]]; out[fl:] = d
    open(dst, 'wb').write(out); print(dst, len(out), 'bytes')

stubs(sys.argv[2]) if sys.argv[1] == 'stubs' else pack(sys.argv[2], sys.argv[3])
