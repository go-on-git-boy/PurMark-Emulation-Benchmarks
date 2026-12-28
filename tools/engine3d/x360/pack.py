#!/usr/bin/env python3
# pack.py in.elf out.xex : puts our program into the form the console's system loads: a head, a list of the functions it calls, and the memory picture as it is
import struct, sys
B = lambda *a: struct.pack(f'>{len(a)}I', *a)
e = open(sys.argv[1], 'rb').read(); assert e[:6] == b'\x7fELF\x01\x02'
entry, ph, sh = struct.unpack('>3I', e[24:36]); n, _, shn, sx = struct.unpack('>4H', e[44:52]); BASE = 0x82000000; PG = 0x10000
S = [struct.unpack('>10I', e[sh + i * 40:sh + i * 40 + 40]) for i in range(shn)]; nm = lambda s: e[S[sx][4] + s[0]:].split(b'\0')[0].decode(); S = {nm(s): s for s in S}
def part(k): s = S[k]; return e[s[4]:s[4] + s[5]]
t, d, b = S['.text'], S['.data'], S['.bss']; end = max(b[3] + b[5], d[3] + d[5]) - BASE; full = d[3] + d[5] - BASE; full = (full + 15) & ~15; size = (end + PG - 1) & ~(PG - 1)
img = bytearray(full); img[t[3] - BASE:t[3] - BASE + t[5]] = part('.text'); img[d[3] - BASE:d[3] - BASE + d[5]] = part('.data')
# the memory picture begins with the usual head of a program file, numbers with the small end first
dos = bytearray(128); dos[0:2] = b'MZ'; dos[60:64] = struct.pack('<I', 128)
secs = [(b'.text', t[3] - BASE, t[5], 0x60000020), (b'.data', d[3] - BASE, end - (d[3] - BASE), 0xC0000040)]
pe = b'PE\0\0' + struct.pack('<HHIIIHH', 0x1F2, len(secs), 0, 0, 0, 224, 0x102) + struct.pack('<HBBIIIIIIIIIHHHHHHIIIIHHIIIIII', 0x10B, 8, 0, t[5], 0, 0, entry - BASE, t[3] - BASE, 0, BASE, PG, 0x200, 0, 0, 0, 0, 4, 0, 0, size, 0x400, 0, 14, 0, 0x40000, 0x40000, 0x100000, 0x1000, 0, 16) + bytes(128)
for name, a, l, f in secs: pe += name.ljust(8, b'\0') + struct.pack('<6IHHI', l, a, l, a, 0, 0, 0, 0, f)[:32]
img[:128] = dos; img[128:128 + len(pe)] = pe
names = part('.names'); lib = b'xboxkrnl.exe\0\0\0\0'; cnt = len(names) // 4
imp = B(0, len(lib), 1) + lib; l = B(0x28 + len(names)) + bytes(20) + B(0, 0x20000000, 0x20000000) + struct.pack('>HH', 0, cnt) + names; imp += l; imp = B(len(imp)) + imp[4:]
fmt = B(16) + struct.pack('>HH', 0, 1) + B(full, size - full)
def pages(a, z, k): return [((z - a + PG - 1) // PG, k)]
pd = pages(0, PG, 3) + pages(t[3] - BASE, d[3] - BASE, 1) + pages(d[3] - BASE, size, 2); assert sum(p for p, _ in pd) * PG == size
exe = B(0, 0x20000000, 0x20000000, 0x50424D31) + bytes([0, 0, 1, 1]) + B(0)
opt = [(0x3FF, fmt), (0x10100, entry), (0x10201, BASE), (0x103FF, imp), (0x20200, 0x40000), (0x30000, 0), (0x40006, exe)]
head = 24 + 8 * len(opt); at = head; body = b''; tab = b''
sec = B(0x184 + 24 * len(pd), size) + bytes(256) + B(0x174, 0x20000000, BASE) + bytes(20) + B(1) + bytes(20) + bytes(16) + bytes(16) + B(0) + bytes(20) + B(0xFFFFFFFF, 0xFFFFFFFF, len(pd)) + b''.join(B(p << 4 | k) + bytes(20) for p, k in pd); assert len(sec) == 0x184 + 24 * len(pd)
soff = at; body = sec; at += len(sec)
for k, v in opt:
    if isinstance(v, int): tab += B(k, v)
    else: tab += B(k, at); body += v; at += len(v)
hs = (at + 4095) & ~4095
x = b'XEX2' + B(1, hs, 0, soff, len(opt)) + tab + body; x += bytes(hs - len(x)); open(sys.argv[2], 'wb').write(x + img); print(sys.argv[2], len(x) + len(img), 'bytes, in memory', size)
