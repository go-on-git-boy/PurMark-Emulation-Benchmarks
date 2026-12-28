# progs.py > progs.h : the two little programs of the picture chip (one for points, one for dots), written here in its own steps and turned into its numbers
# A step: name, where the result goes, what it is made from. r: registers, c: numbers from outside, {..}: fixed numbers, oPos, oI0.. and oC: results
import re, struct
VEC = dict(add=0, mul=1, max=2, min=3, sge=6, frc=8, floor=10, mad=11, cndge=13, cndgt=14, dp4=15, dp3=16, killgt=25)
SCA = dict(exp=14, log=16, rcp=19, rsq=22, sqrt=40, sin=48, cos=49, movs=5)
FMT = dict(u8x4=(6, 0), s16x2=(25, 1), s16x4=(26, 1), f2=(37, 1), f4=(38, 1), f3=(57, 1)); C = 'xyzw'
pool = {'v': [], 'f': []}                                     # fixed numbers, shared by all programs of one kind
def fixed(kind, v):
    v = tuple((v * 4)[:4]) if len(v) == 1 else tuple((v + [0] * 4)[:4])
    if v not in pool[kind]: pool[kind].append(v)
    return 128 + pool[kind].index(v)
def swz(s): s = s or C; s += s[-1] * (4 - len(s)); return [C.index(c) for c in s]
def bits(*f):                                                 # (value, width) from the lowest bit up
    r = a = 0
    for v, w in f: r |= (int(v) & ((1 << w) - 1)) << a; a += w
    assert a == 32, a; return r
def operand(kind, x):
    neg = x[0] == '-'; x = x[neg:]
    if x[0] == '{':
        b, _, s = x.partition('}'); return 0, fixed(kind, [float(v) for v in b[1:].split(',')]), swz(s[1:]), neg
    n, _, s = x.partition('.'); return n[0] == 'r', int(n[1:]), swz(s), neg
def program(kind, text):
    I = []; first = True; last = None; top = 0; alloc = []
    for l in text.split('\n'):
        l = l.split(';')[0].strip()
        if not l: continue
        op, rest = l.split(None, 1); a = [x.strip() for x in re.split(r',(?![^{]*})', rest)]; op, _, sat = op.partition('_'); d, _, m = a[0].partition('.'); out = d[0] == 'o'
        for t in re.findall(r'\br(\d+)', rest): top = max(top, int(t) + 1)
        if op in ('vf', 'tex'):
            sw = [dict(x=0, y=1, z=2, w=3, **{'0': 4, '1': 5, '_': 7})[c] for c in (m or C).ljust(4, '_')]; sw = sum(v << i * 3 for i, v in enumerate(sw)); r, _, s = a[1].partition('.')
            if op == 'vf':
                f, sg = FMT[a[2]]; I.append((1, None, [bits((0, 5), (r[1:], 6), (0, 1), (d[1:], 6), (0, 1), (1, 1), (31, 5), (2, 2), (0, 3), (C.index(s or 'x'), 2)), bits((sw, 12), (sg, 1), (1, 1), (0, 1), (0, 1), (f, 6), (0, 2), (0, 6), (0, 1), (0, 1)), bits((a[4], 8), (a[3], 23), (0, 1))]))
            else:
                o = dict(x.split('=') for x in a[3:]); q = swz(s)
                I.append((1, None, [bits((1, 5), (r[1:], 6), (0, 1), (d[1:], 6), (0, 1), (1, 1), (a[2][2:], 5), (0, 1), (q[0] | q[1] << 2 | q[2] << 4, 6)), bits((sw, 12), (3, 2), (3, 2), (3, 2), (7, 3), (0, 3), (3, 2), (3, 2), (1, 1), (0, 1), (0, 1), (0, 1)), bits((0, 1), (1, 1), (0, 7), (0, 5), (1, 2), (int(float(o.get('x', 0)) * 2), 5), (int(float(o.get('y', 0)) * 2), 5), (0, 5), (0, 1))]))
            continue
        if op == 'mov': op = 'max'; a.append(a[1])
        src = [operand(kind, x) for x in a[1:]]; mask = sum(1 << C.index(c) for c in (m or C)) if op != 'killgt' else 0
        ex = d if out else None; n = 62 if d == 'oPos' else 0 if d == 'oC' else int(d[2:]) if out else int(d[1:])
        if out: assert mask == 15, l
        f = [(0, 0, [0, 1, 2, 3], 0)] * 3; vop, sop, vm, sm = 2, 50, 0, 0
        if op in SCA: f = [(1, 0, [0, 1, 2, 3], 0)] * 2 + [(src[0][0], src[0][1], [src[0][2][0]] * 4, src[0][3])]; sop = SCA[op]; sm = mask
        else: vop = VEC[op]; vm = mask; f = [(1, 0, [0, 1, 2, 3], 0)] * 3; f[:len(src)] = src
        rel = [sum(((q[2][i] - i) & 3) << i * 2 for i in range(4)) for q in f]
        I.append((0, ex, [bits((n, 6), (0, 1), (0, 1), (n, 6), (0, 1), (out, 1), (vm, 4), (sm, 4), (sat == 'sat' and vm > 0 or 0, 1), (sat == 'sat' and sm > 0 or 0, 1), (sop, 6)), bits((rel[2], 8), (rel[1], 8), (rel[0], 8), (f[2][3], 1), (f[1][3], 1), (f[0][3], 1), (0, 5)), bits((f[2][1], 8), (f[1][1], 8), (f[0][1], 8), (vop, 5), (f[2][0], 1), (f[1][0], 1), (f[0][0], 1))]))
    ni = len({x[1] for x in I if x[1] and x[1][:2] == 'oI'}); cf = []; seen = set(); i = 0      # the order list: runs of up to six steps, and room for the results before them
    while i < len(I):
        def cls(x): return None if not x else 'p' if x == 'oPos' else 'i' if x[1] == 'I' else 'c'
        k = cls(I[i][1])
        if k and k not in seen: seen.add(k); cf.append(('a', dict(p=1, i=2, c=2)[k], ni - 1 if k == 'i' else 0))
        n = 1
        while i + n < len(I) and n < 6 and not (cls(I[i + n][1]) and cls(I[i + n][1]) not in seen): n += 1
        q = 0
        for j in range(n): t = I[i + j][0]; q |= (t | (2 if i + j and I[i + j - 1][0] != t else 0)) << j * 2
        cf.append(('x', i, n, q)); i += n
    w = []; pairs = (len(cf) + 1) // 2
    for j, x in enumerate(cf): w.append(12 << 44 | x[1] << 41 | x[2] if x[0] == 'a' else (2 if j == len(cf) - 1 else 1) << 44 | x[3] << 16 | x[2] << 12 | (x[1] + pairs))
    if len(w) & 1: w.append(0)
    o = []
    for j in range(0, len(w), 2): v = w[j] | w[j + 1] << 48; o += [v & 0xFFFFFFFF, v >> 32 & 0xFFFFFFFF, v >> 64]
    for x in I: o += x[2]
    return o, max(top, 1), ni
# c0: 2/width, -2/height, -1, 1 of the screen the points are given on   c1: 1/128, a smallest 1/depth   c2: haze (no haze: 1, 0)     dots: c0 colour of the haze
# The points arrive already turned and lit, with 1/depth; here they only get their real depth back, so that pictures on them lie right
points_v = """
vf r1.xyz_, r0.x, f3, 0, 6
vf r2.xy00, r0.x, f2, 3, 6
vf r3.wzyx, r0.x, u8x4, 5, 6
mul r3, r3, {0.003921569}
max r4.z, r1.z, c1.y
rcp r4.w, r4.z
mul r5.xy, r1, c0
add r5.xy, r5, c0.zwzw
mul r6.xy, r5, r4.w
mov r6.z, c1.x
mov r6.w, r4.w
mov oPos, r6
mad r2.z, r4.w, -c2.y, c2.x
mov oI0, r2
mov oI1, r3
"""
points_f = """
tex r2, r0.xy, tf0
mul r2, r2, r1
add_sat r3.x, r0.z, {0}
add r4.xyz, r2, -c0
mad r2.xyz, r4, r3.x, c0
mov oC, r2
"""
P = [('points_v', 'v', points_v), ('points_f', 'f', points_f)]
print('/* made by progs.py */'); R = []
for n, k, t in P:
    o, top, ni = program(k, t); print(f'static const u32 {n}[]={{' + ','.join(map(hex, o)) + '};'); R.append((n, len(o), top, ni))
(_, vn, vr, vo), (_, fn, fr, _) = R
print(f'enum {{ VWORDS={vn}, VREGS={vr}, VOUT={vo}, FWORDS={fn}, FREGS={fr} }};')
for k in 'vf': print(f'static const float FIX{k.upper()}[]={{' + ','.join(repr(float(x)) + 'f' for v in pool[k] for x in v) + '};')
