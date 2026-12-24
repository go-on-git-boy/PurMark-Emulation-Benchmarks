"""Small assembler for the uPD777 processor of the Cassette Vision.

One instruction per line (or several with ' ; ' between them), comments after '#'.
  name:            label
  @V  @V+2         K=>L,H with the place of variable V (another H may be added)
  =K               K=>M
  A=#K B=#K C=#K D=#K   K=>A1..A4
  a=m m=a a=b ...  moves; "x m,a" exchange; a+=b m-=a ... sums; b=a-b
  shr a|b|m        shift right
  m+=#K m-=#K      five bit constants, the next instruction is skipped on carry
  h+=#K h-=#K
  skz x&y  skn x&y  ske x,y  skne x,y  skb x,y  skge x,y   skip the next instruction
  skb m,#K
  jp L  js L  ret  retskip  nrm  xh  sk4h  skvb  a=>ma  ma=>a  xma  mode a|b|m
  fl m|a|b  fr m|a|b   sound; jpm N; flags D N; half N; l N
Most instructions also set L. ",N" at the end gives it, otherwise L of the last @ is kept.
"""
import re

def nxt(a):
    f = 1 ^ ((a >> 5 & 1) ^ (a >> 6 & 1))
    return ((a << 1 | f) & 0x7F) | (a & 0x780)

PAIR = {'a,a': 0, 'a,b': 0x10, 'b,a': 0x40, 'b,b': 0x50, 'm,a': 0x80, 'm,b': 0x90, 'h,a': 0xC0, 'h,b': 0xD0}
TEST = {'skz': 0x200, 'skn': 0x220, 'ske': 0x208, 'skne': 0x228, 'skb': 0x20C, 'skge': 0x22C}
MOVE = {'a=b': 0x310, 'b=a': 0x340, 'm=a': 0x380, 'm=b': 0x390, 'a=m': 0x38C, 'b=m': 0x39C,
        'h=a': 0x3C0, 'h=b': 0x3D0, 'a=h': 0x3CC, 'b=h': 0x3DC, 'b=a-b': 0x31C,
        'x m,a': 0x384, 'x m,b': 0x394, 'shr a': 0x318, 'shr b': 0x358, 'shr m': 0x398}
ALU = {'aa': 0x320, 'ab': 0x330, 'ba': 0x360, 'bb': 0x370, 'mb': 0x3B0, 'ma': 0x3A0, 'ha': 0x3E0, 'hb': 0x3F0}
OP = {'&': 0, '+': 4, '|': 8, '-': 12}
FIX = {'nop': 0, 'ret': 0x20, 'retskip': 0x60, 'nrm': 8, 'xh': 0x18, 'sk4h': 0x49, 'skvb': 0x4A,
       'a=>ma': 0x54, 'ma=>a': 0x58, 'xma': 0x5C,
       'fl a': 0x308, 'fr a': 0x309, 'fl b': 0x348, 'fr b': 0x349, 'fl m': 0x388, 'fr m': 0x389}

class Asm:
    def __init__(self, var):
        self.var = var          # name -> (h, l)
        self.secs = []          # (half, [items])
        self.fixed = {}         # address -> code or ('jp', label)
        self.const = {}; self.preset = {}

    def num(self, s):
        s = s.strip()
        return int(eval(s, {}, self.const)) if not s.isdigit() else int(s)

    def add(self, half, text):
        self.bad = set()
        while True:
            n = len(self.bad); r = self.scan(half, text)
            if len(self.bad) == n: break
        self.secs.append(r)

    def scan(self, half, text):
        items = []
        text = '\n'.join(l.split(' #')[0].rstrip() for l in text.split('\n') if l.strip() and not l.strip().startswith('#'))
        # nop after a sum that can not run over is only there for a following label
        text = re.sub(r' ; nop(?= ; )', '', text)
        text = re.sub(r' ; nop\n(?!\w+:)', '\n', text)
        L, src, at, dead = None, {}, {}, True      # L at every jump and label, so that it can be left out
        for line in text.split('\n'):
            line = line.split(' #')[0]
            if line.strip().startswith('#'): continue
            m = re.match(r'\s*(\w+):(.*)', line)
            if m:
                n = m.group(1); items.append(('label', n)); line = m.group(2)
                come = src.get(n, []) + ([] if dead else [L])
                L = come[0] if n not in self.bad and come and all(c == come[0] for c in come) else None
                at[n] = L; dead = False
            for t in line.split(' ; '):
                t = ' '.join(t.split())
                if t == 'NOP': t = 'nop'
                if not t: continue
                try: code, skip, jump, L = self.one(t, L)
                except SystemExit as e: raise SystemExit('%s   after: %s' % (e, ' ; '.join(str(i[-1]) for i in items[-6:])))
                items.append(('op', code, skip, jump, t))
                prev = items[-2] if len(items) > 1 else (0,) * 5
                if t.startswith('jp '):
                    src.setdefault(jump, []).append(L)
                    if at.get(jump) is not None and at[jump] != L: self.bad.add(jump)
                dead = (t.split()[0] in ('jp', 'ret', 'retskip', 'jpm')) and not (prev[0] == 'op' and prev[2])
        return half, items

    def one(self, t, L):
        n0 = None
        m = re.match(r'(.*[^,]),([0-3])$', t)
        if m and not t.startswith('sk') or (m and t.count(',') == 2):
            t, n0 = m.group(1), int(m.group(2))
        def N():
            if n0 is not None: return n0
            if L is None:
                if re.search(r'\bm\b', t): raise SystemExit('L not known: ' + t)
                return 0
            return L
        if t in FIX:
            if t.startswith('fl'): L = 0
            if t.startswith('fr'): L = 1
            if t == 'xh': L = None
            return FIX[t], t in ('sk4h', 'skvb'), None, L
        if t[0] == '@':
            m = re.match(r'@(\w+)(?:\+(.+))?$', t)
            h, l = self.var[m.group(1)]
            if m.group(2): h += self.num(m.group(2))
            assert 0 <= h < 32, t
            return 0x580 | l << 5 | h, False, None, l
        if t[0] == '=':
            k = self.num(t[1:]); assert 0 <= k < 128, t
            return 0x500 | k, False, None, L
        m = re.match(r'([ABCD])=#(.+)', t)
        if m:
            k = self.num(m.group(2)); assert 0 <= k < 128, t
            return 0x600 + 0x80 * 'ABCD'.index(m.group(1)) | k, False, None, L
        if t.startswith('j') and t.split()[0] in ('jp', 'js'):
            w, l = t.split(); return (0x800 if w == 'jp' else 0xC00), False, l, (L if w == 'jp' else None)
        w = t.split()
        if w[0] == 'jpm': return 0x402 | int(w[1]), False, None, 0
        if w[0] == 'half': return 0x400 | int(w[1]), False, None, L
        if w[0] == 'flags': return 0x440 | int(w[1]) << 5 | int(w[2]), False, None, L
        if w[0] == 'l': return 0x300 | int(w[1]), False, None, int(w[1])
        if w[0] == 'mode': return {'a': 0x30A, 'b': 0x34A, 'm': 0x38A}[w[1]], False, None, 2
        if w[0] == 'skb' and '#' in t:
            return 0x80 | self.num(t.split('#')[1]), True, None, L
        if w[0] in TEST:
            p = w[1].replace('&', ',')
            return TEST[w[0]] | PAIR[p] | N(), True, None, N()
        if t in MOVE:
            return MOVE[t] | N(), t == 'b=a-b', None, N()
        m = re.match(r'(\w)([-+&|])=(\w)$', t)
        if m and m.group(1) + m.group(3) in ALU:
            d, o, s = m.groups()
            return ALU[d + s] | OP[o] | N(), (o == '-' or (o == '+' and d in 'mh')), None, N()
        m = re.match(r'([mh])([-+])=#(.+)$', t)
        if m:
            k = self.num(m.group(3)); assert 0 <= k < 32, t
            if m.group(1) == 'm':
                return (0x100 if m.group(2) == '+' else 0x180) | N() << 5 | k, True, None, N()
            return (0x4C0 if m.group(2) == '+' else 0x480) | k, m.group(2) == '-', None, L
        raise SystemExit('unknown: ' + t)

    def link(self, start):
        rom, lab, jumps = {}, dict(self.preset), []
        for a, v in self.fixed.items(): rom[a] = v
        free = {}
        for half in (0, 1):
            # runs of free words in counting order, longest first
            runs = []
            for page in range(half * 8, half * 8 + 8):
                a, seq = page << 7, []
                for _ in range(127): seq.append(a); a = nxt(a)
                run = []
                for a in seq:
                    if a in rom:
                        if run: runs.append(run)
                        run = []
                    else: run.append(a)
                if run: runs.append(run)
            free[half] = runs
        def take(half, first=False):
            r = free[half]
            r.sort(key=lambda x: (-len(x), x[0]))
            return r.pop(0)
        self.stat = {}
        for half in (0, 1):
            secs = [s for h, s in self.secs if h == half]
            cur, pos = None, 0
            for items in secs:
                # split into atoms: an instruction that may skip stays with the next one
                atoms, at, labs = [], [], []
                for it in items:
                    if it[0] == 'label':
                        if at and at[-1][2]: raise SystemExit('label after a skip: ' + it[1])
                        labs.append(it[1]); continue
                    if not at: atlabs = labs; labs = []
                    elif labs: atoms.append((atlabs, at)); at = []; atlabs = labs; labs = []
                    at.append(it)
                    if not it[2]: atoms.append((atlabs, at)); at = []
                assert not at and not labs, (at, labs)
                # does the section end by itself?
                size = sum(len(a) for _, a in atoms)
                if cur is None or len(cur) - pos < size and True:
                    # best fit: the smallest run that holds the whole section, else the longest one
                    if cur is not None and len(cur) - pos > 0:
                        free[half].append(cur[pos:]); 
                    fit = [r for r in free[half] if len(r) >= size]
                    if fit:
                        cur = min(fit, key=lambda x: (len(x), x[0])); free[half].remove(cur)
                    else: cur = take(half)
                    pos = 0
                prevend = True
                for i, (labs, at) in enumerate(atoms):
                    ends = (at[-1][3] and at[-1][1] == 0x800 or at[-1][1] in (0x20, 0x60, 0x402, 0x403) or
                            0x400 <= at[-1][1] <= 0x401) and len(at) == 1
                    need = len(at) + (0 if ends else 1)
                    if len(cur) - pos < need or (prevend and len(cur) == pos):
                        old, op = cur, pos
                        # a jump to the next run
                        new = take(half); 
                        if ends and False: pass
                        if not prevend: rom[old[op]] = 0x800 | (new[0] & 0x3FF); op += 1
                        if len(old) - op > 0: free[half].append(old[op:])
                        cur, pos = new, 0
                        if len(cur) < need: raise SystemExit('half %d is full: %s words' % (half, sum(sum(i[0]=='op' for i in s) for s in secs)))
                    for l in labs:
                        assert l not in lab, l
                        lab[l] = cur[pos]
                    for it in at:
                        rom[cur[pos]] = it[1]
                        if it[2] is not None and it[3]: jumps.append((cur[pos], it[3], it[1]))
                        pos += 1
                    prevend = ends
            if cur is not None: free[half].append(cur[pos:])
            self.stat[half] = sum(len(r) for r in free[half])
        for a, l, base in jumps:
            t = lab[l]
            if base == 0x800 and (t ^ a) & 0x400: raise SystemExit('jump to the other half: ' + l)
            if base == 0xC00 and t & 0x400: raise SystemExit('routine not in the low half: ' + l)
            rom[a] = base | (t & 0x3FF)
        for a, v in list(rom.items()):
            if isinstance(v, tuple): rom[a] = 0x800 | (lab[v[1]] & 0x3FF)
        self.lab = lab

        return rom

def bin777(rom, title):
    h = b'_CassetteVision_' + b'0001' + bytes(4) + bytes([1, 0, 0, 0, 0, 0, 0, 0]) + bytes([0x40, 0x20, 0x10, 8, 4, 2, 1, 0])
    h += title.encode().ljust(216, b'\0')
    for a in sorted(rom): h += a.to_bytes(2, 'little') + rom[a].to_bytes(2, 'little')
    return h

def ptn777(p7, p8, bent):
    h = b'*CassetteVision*' + b'0000' + bytes(12) + bytes(bent + [0xFF]).ljust(16, b'\0')
    out = h
    for ps, w, n in ((p7, 7, 98), (p8, 8, 14)):
        ps = ps + [['.' * w] * 7] * (n - len(ps))
        assert len(ps) == n
        for p in ps:
            assert len(p) == 7 and all(len(r) == w for r in p), p
            for r in p: out += bytes([int(''.join('0' if c in '. ' else '1' for c in r), 2)])
    assert len(out) == 0x340
    return out
