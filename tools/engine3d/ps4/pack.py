#!/usr/bin/env python3
# The console's program file, made from an ordinary linked one:  pack.py stubs out.s   |   pack.py pack in.elf eboot.bin
# Every function of the console's own system is known by an eleven letter code. Nothing of the console's own files is needed.
import struct, sys, hashlib

IMPORTS = {                                   # library -> functions we call
 'libkernel': {
  'sceKernelAllocateDirectMemory': 'rTXw65xmLIA', 'sceKernelMapDirectMemory': 'L-Q3LEjIbgA', 'sceKernelGetDirectMemorySize': 'pO96TwzOm5E',
  'sceKernelGetProcessTime': '4J2sUJmuHZQ', 'sceKernelUsleep': '1jfXLRVzisc',
  'scePthreadCreate': '6UgtwV+0zb4', 'scePthreadYield': 'T72hz6ffq08',
  'sceKernelOpen': '1G3lF1Gg1k8', 'sceKernelRead': 'Cg4srZ6TKbU', 'sceKernelWrite': '4wSze92BhLI', 'sceKernelClose': 'UK2Tl2DWUns' },
 'libSceGnmDriver': {
  'sceGnmSubmitCommandBuffers': 'zwY0YV91TTI', 'sceGnmSubmitAndFlipCommandBuffers': 'xbxNatawohc', 'sceGnmSubmitDone': 'yvZ73uQUqrk',
  'sceGnmDrawInitDefaultHardwareState350': 'yb2cRhagD1I', 'sceGnmSetVsShader': 'gAhCn6UiU4Y', 'sceGnmSetPsShader350': '5uFKckiJYRM',
  'sceGnmDrawIndex': 'HlTPoZ-oY7Y', 'sceGnmDrawIndexAuto': 'GGsn7jMTxw4', 'sceGnmInsertWaitFlipDone': '1qXLHIpROPE' },
 'libSceVideoOut': {
  'sceVideoOutOpen': 'Up36PTk687E', 'sceVideoOutRegisterBuffers': 'w3BY+tAEiQY', 'sceVideoOutSetBufferAttribute': 'i6-sR91Wt-4',
  'sceVideoOutSetFlipRate': 'CBiu4mCE1DA', 'sceVideoOutIsFlipPending': 'zgXifHT9ErY', 'sceVideoOutSubmitFlip': 'U46NwOiJpys',
  'sceVideoOutGetVblankStatus': '1FZBKy8HeNU' },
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
    for l in libs: dyn.append((1, name(l + '.prx')))
    dyn.append((0x6100000d, name('eboot') | 0x0101 << 32))                         # this program: number 0
    for i, l in enumerate(libs): dyn.append((0x6100000f, name(l) | 0x0101 << 32 | (i + 1) << 48))
    for i, l in enumerate(libs): o = name(l); dyn.append((0x61000015, o | 1 << 32 | (i + 1) << 48)); dyn.append((0x61000019, 9 | (i + 1) << 48))
    dyn.append((0x61000009, name('eboot.elf')))
    syms = bytearray(24); rela = bytearray(); keys = ['']
    if '.rela.dyn' in names:
        r = names['.rela.dyn']
        for o in range(r[4], r[4] + r[5], 24):
            a, inf, add = struct.unpack_from('<QQq', e, o); assert inf == 8, hex(inf); rela += struct.pack('<QQq', a, inf, add)
    for i, l in enumerate(libs):
        c = chr(65 + i + 1)
        for f, nid in IMPORTS[l].items():
            k = f'{nid}#{c}#{c}'; keys.append(k); syms += struct.pack('<IBBHQQ', name(k), 0x12, 0, 0, 0, 0)
            rela += struct.pack('<QQq', addr['__imp_' + f], (len(syms) // 24 - 1) << 32 | 1, 0)
    n = len(syms) // 24; nb = 17; bucket = [0] * nb; chain = [0] * n
    for i in range(1, n): h = elfhash(keys[i].split('#')[0]) % nb; chain[i] = bucket[h]; bucket[h] = i
    hsh = struct.pack(f'<{2 + nb + n}I', nb, n, *bucket, *chain)
    d = bytearray(hashlib.sha1(e).digest()); d += bytes(-len(d) % 16)                # fingerprint first
    def put(x):
        o = len(d); d.extend(x); d.extend(bytes(-len(d) % 16)); return o
    tab = []; ot = put(s); os_ = put(syms); oj = put(bytes(24)); oz = 0; orl = put(rela); oh = put(hsh)
    for t, v in ((0x61000007, 0), (0x61000025, oh), (0x6100003d, len(hsh)), (0x61000035, ot), (0x61000037, len(s)), (0x61000039, os_), (0x6100003f, len(syms)),
                 (0x6100003b, 24), (0x61000027, addr['pltgot']), (0x61000029, oj), (0x6100002d, 24), (0x6100002b, 7), (0x6100002f, orl), (0x61000031, len(rela)), (0x61000033, 24)):
        tab.append((t, v))
    dyn = tab + dyn + [(0, 0)]                                                      # the tables first: names are looked up while reading
    room = addr['dynroom_end'] - addr['dynroom']; dy = b''.join(struct.pack('<qQ', *x) for x in dyn); assert len(dy) <= room, (len(dy), room)
    # file: head, text, data (with the dynamic table inside), tables
    tx, da = load; ft = PAGE; fd = up(ft + tx[5], PAGE); fl = up(fd + da[5], 16)
    data = bytearray(e[da[2]:da[2] + da[5]]); o = addr['dynroom'] - da[3]; data[o:o + len(dy)] = dy
    ph = [(1, 5, ft, tx[3], tx[3], tx[5], tx[6], PAGE), (1, 6, fd, da[3], da[3], da[5], da[6], PAGE),
          (0x61000001, 4, fd + addr['procparam'] - da[3], addr['procparam'], addr['procparam'], 0x60, 0x60, 8),
          (2, 6, fd + o, addr['dynroom'], addr['dynroom'], len(dy), len(dy), 8), (0x61000000, 4, fl, 0, 0, len(d), 0, 16)]
    head = b'\x7fELF\x02\x01\x01\x09' + bytes(8) + struct.pack('<HHIQQQIHHHHHH', 0xfe10, 62, 1, entry, 64, 0, 0, 64, 56, len(ph), 0, 0, 0)
    out = bytearray(fl + len(d)); out[0:64] = head
    for i, p in enumerate(ph): out[64 + 56 * i:120 + 56 * i] = struct.pack('<IIQQQQQQ', *p)
    out[ft:ft + tx[5]] = e[tx[2]:tx[2] + tx[5]]; out[fd:fd + len(data)] = data; out[fl:] = d
    open(dst, 'wb').write(out); print(dst, len(out), 'bytes')

stubs(sys.argv[2]) if sys.argv[1] == 'stubs' else pack(sys.argv[2], sys.argv[3])
