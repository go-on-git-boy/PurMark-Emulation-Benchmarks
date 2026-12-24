# chips.py > chips.h : the programs of the picture chip, written here in its own steps and turned into its numbers
# A step: name, where the result goes, what it is made from. r: registers, c: numbers from outside, {..}: fixed numbers, oPos, oI0.. and oC: results
import re, struct
VEC = dict(add=0, mul=1, max=2, min=3, sge=6, frc=8, floor=10, mad=11, cndge=13, cndgt=14, dp4=15, dp3=16, killgt=25)
SCA = dict(exp=14, log=16, rcp=19, rsq=22, sqrt=40, sin=48, cos=49, movs=5)
FMT = dict(u8x4=(6, 0), s16x2=(25, 1), s16x4=(26, 1), f2=(37, 1), f4=(38, 1)); C = 'xyzw'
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
def unit(r, t=None): return f'dp3 {r}.w, {r}, {r}\nrsq {r}.w, {r}.w\nmul {r}.xyz, {r}, {r}.w\n'
# points: c0-3 the place on the screen, c4-6 the place in the world, c7-8 look up by the normal, c9 how solid, fog, fog; c10 kinds; c11-13 what the lamp sees; c14.x a step off the surface
POINT = '''
vf r1.yxw1, r0.x, s16x4, 0, 4
vf r2.wzyx, r0.x, u8x4, 2, 4
vf r3.yx00, r0.x, s16x2, 3, 4
mad r2, r2, {0.007874016,0.007874016,0.007874016,0.003921569}, {-1.007874,-1.007874,-1.007874,0}
mul r3.xy, r3, {0.00024414062}
dp4 r5.x, r1, c4
dp4 r5.y, r1, c5
dp4 r5.z, r1, c6
mov r5.w, {1}
'''
solid_v = POINT + '''
dp4 r4.x, r1, c0
dp4 r4.y, r1, c1
dp4 r4.z, r1, c2
dp4 r4.w, r1, c3
mov oPos, r4
dp3 r6.x, r2, c4
dp3 r6.y, r2, c5
dp3 r6.z, r2, c6
''' + unit('r6') + '''
dp3 r7.x, r2, c7
dp3 r7.y, r2, c8
add r7.xy, r7, {0.5}
add r7.xy, r7, -r3
mad r3.xy, r7, c10.x, r3
mad r3.z, r4.w, c9.y, c9.z
max r8.x, r2.w, c10.y
mul r3.w, r8.x, c9.x
mad r7.xyz, r6, c14.x, r5
mov r7.w, {1}
dp4 r8.x, r7, c11
dp4 r8.y, r7, c12
dp4 r8.z, r7, c13
mad r8.xy, r8, {0.5,-0.5}, {0.5,0.5}
mov r8.w, r4.w
max r5.w, r2.w, c10.z
mov oI0, r3
mov oI1, r5
mov oI2, r6
mov oI3, r8
'''
shadow_v = POINT + '''
dp4 r4.x, r5, c11
dp4 r4.y, r5, c12
dp4 r4.z, r5, c13
mov r4.w, {1}
mov oPos, r4
mov oI0, r3
'''
flat_v = '''
vf r1, r0.x, f4, 0, 7
vf r2.xy00, r0.x, f2, 4, 7
vf r3, r0.x, u8x4, 6, 7
mul r3, r3, {0.003921569}
mov oPos, r1
mov oI0, r2
mov oI1, r3
'''
# surfaces. c0 light everywhere, w how tight the shine; c1 colour of the fog, w how strong the shine; c2-4 colours of the lamps, c5-7 where they are, c8 eye, w: 1 when there are shadows; c9 water: time; c10.. points of light: place and reach, colour
def solid(holes=0, lights=0, water=0):
    t = 'tex r4, r0.xy, tf0\n' + ('killgt r0, {0.25}, r4.w\n' if holes else '')
    if water: t = '''
mad r4.xy, r0, {0.37}, c9
mad r4.zw, r0.xxxy, {1.7}, c9
mad r5.xy, r0, {0.09}, c9.zwzw
tex r6, r4.xy, tf1
tex r7, r4.zw, tf1
tex r5, r5.xy, tf1
add r6.xyz, r6, r7
mad r5.xyz, r5, {3}, {-3.514}
mad r5.xyz, r6, {2}, r5
mul r5.z, r5, {1.1}
mul r4.xy, r0, {0.5}
mad r4.xy, r5, {0.05}, r4
tex r4, r4.xy, tf0
'''
    else: t += 'tex r5, r0.xy, tf1\nmad r5.xyz, r5, {2}, {-1.00392}\n'
    t += unit('r2') + 'mul r6.xyz, r2.zxy, {0.1,0.95,0.3}\nmad r6.xyz, r2.yzx, {0.95,0.3,0.1}, -r6\n' + unit('r6') + 'mul r7.xyz, r2.zxy, r6.yzx\nmad r7.xyz, r2.yzx, r6.zxy, -r7\nmul r8.xyz, r6, r5.x\nmad r8.xyz, r7, r5.y, r8\nmad r8.xyz, r2, r5.z, r8\n' + unit('r8')
    t += 'add r9.xyz, c8, -r1\n' + unit('r9') + 'mul r10.xyz, r4, r4\nmul r10.xyz, r10, {2.2}\nmad r11.w, r8.y, {0.28}, {0.72}\nmul r11.w, r11.w, r1.w\nmul r11.xyz, c0, r11.w\n'
    t += '''
mul r12.xy, r3, {1024}             ; the shadow: four points of the lamp's picture, mixed
add r12.xy, r12, {-0.5}
frc r12.zw, r12.xxxy
add r12.xy, r12, -r12.zwzw
mad r12.xy, r12, {0.00097656}, {0.00048828}
tex r13.x___, r12.xy, tf2
tex r13._x__, r12.xy, tf2, x=1
tex r13.__x_, r12.xy, tf2, y=1
tex r13.___x, r12.xy, tf2, x=1, y=1
add r3.z, r3.z, {-0.0016}
sge r13, r13, r3.z
add r13.zw, r13, -r13.xxxy
mad r13.xy, r13, {1}, {0}
mad r13.x, r13.z, r12.w, r13.x
mad r13.y, r13.w, r12.w, r13.y
add r13.y, r13.y, -r13.x
mad r13.x, r13.y, r12.z, r13.x
add r12.xy, r3, {-0.5}             ; none outside of that picture
max r12.xy, r12, -r12
max r12.x, r12.x, r12.y
mad_sat r12.x, r12.x, {-24}, {12}
mul r12.x, r12.x, c8.w
add r13.x, r13.x, {-1}
mad r3.w, r13.x, r12.x, {1}
'''.replace('mad r13.xy, r13, {1}, {0}\n', '')
    t += 'add r12.xyz, r9, c5\n' + unit('r12') + '''
dp3_sat r12.w, r12, r8
log r12.w, r12.w
mul r12.w, r12.w, c0.w
exp r12.w, r12.w
dp3_sat r13.w, r8, c5
mul r13.w, r13.w, r3.w
mul r13.w, r13.w, r1.w
mul r12.w, r12.w, r13.w
mad r11.xyz, c2, r13.w, r11
mul r14.xyz, c2, r12.w
dp3_sat r13.w, r8, c6
mul r13.w, r13.w, r1.w
mad r11.xyz, c3, r13.w, r11
dp3_sat r13.w, r8, c7
mul r13.w, r13.w, r1.w
mad r11.xyz, c4, r13.w, r11
'''
    for i in range(lights): t += f'''
add r12.xyz, c{10 + i * 2}, -r1
dp3 r12.w, r12, r12
mad_sat r13.x, -r12.w, c{10 + i * 2}.w, {{1}}
rsq r12.w, r12.w
mul r12.xyz, r12, r12.w
mul r13.x, r13.x, r13.x
dp3 r13.y, r8, r12
mad_sat r13.y, r13.y, {{0.85}}, {{0.15}}
mul r13.x, r13.x, r13.y
mad r11.xyz, c{11 + i * 2}, r13.x, r11
add r12.xyz, r12, r9
''' + unit('r12') + f'''
dp3_sat r12.w, r12, r8
log r12.w, r12.w
mul r12.w, r12.w, c0.w
exp r12.w, r12.w
mul r12.w, r12.w, r13.x
mad r14.xyz, c{11 + i * 2}, r12.w, r14
'''
    t += 'dp3_sat r9.w, r8, r9\nadd r9.w, {1}, -r9.w\nmul r13.w, r9.w, r9.w\nmul r13.w, r13.w, r13.w\nadd r12.w, r4.y, {0.3}\nmul r12.w, r12.w, c1.w\nmul r14.xyz, r14, r12.w\nmul r10.xyz, r10, r11\nmul r10.xyz, r10, {1.9}\nmad r10.xyz, r14, {2}, r10\n'
    if water: t += '''
mad r13.w, r13.w, {0.9}, {0.05}
add r12.xyz, {0.1,0.26,0.62}, -c1
mad r12.xyz, r12, {0.6}, c1
add r12.xyz, r12, -r10
mad r10.xyz, r12, r13.w, r10
mad r10.xyz, r14, {4}, r10
mad r0.w, r0.w, r4.w, r13.w
mad_sat r0.w, r0.w, {1}, {0.1}
'''
    else: t += 'mul r13.w, r13.w, {0.22}\nmul r13.w, r13.w, r1.w\nmad r10.xyz, c1, r13.w, r10\nmul r0.w, r0.w, r4.w\nadd_sat r0.w, r0.w, r0.w\n'
    return t + 'mov_sat r0.z, r0.z\nadd r10.xyz, r10, -c1\nmad r0.xyz, r10, r0.z, c1\nmov oC, r0\n'
shadow_f = 'tex r1, r0.xy, tf0\nkillgt r0, {0.25}, r1.w\nmov oC, r1\n'
flat_f = 'tex r2, r0.xy, tf0\nmul r2, r2, r1\nadd_sat r2, r2, r2\nmov oC, r2\n'
puff_f = 'tex r2, r0.xy, tf0\nmul r2, r2, r1\nadd r2, r2, r2\nmul r2.xyz, r2, r2\nmul r2.xyz, r2, {1.35}\nmov oC, r2\n'
# whole screen steps. c0: size of a point of what is read; c1: numbers
bright_f = ''.join(f'mad r3.xy, c0, {{{x},{y}}}, r0\ntex r2, r3.xy, tf0\nmax r2.w, r2.x, r2.y\nmax r2.w, r2.w, r2.z\nadd r3.x, r2.w, -c1.x\nmul_sat r3.x, r3.x, c1.y\nmad r3.y, r2.w, {{0.25}}, {{1}}\nrcp r3.y, r3.y\nmul r3.x, r3.x, r3.y\n' + ('mul r4.xyz, r2, r3.x\n' if i == 0 else 'mad r4.xyz, r2, r3.x, r4\n') for i, (x, y) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1)))) + 'mul r4.xyz, r4, {0.25}\nmov r4.w, {1}\nmov oC, r4\n'
blur_f = 'tex r2, r0.xy, tf0\nmul r2, r2, {0.16}\n' + ''.join(f'mad r3.xy, c1, {{{o}}}, r0\nmad r3.zw, c1.xxxy, {{{-o}}}, r0.xxxy\ntex r4, r3.xy, tf0\ntex r5, r3.zw, tf0\nadd r4, r4, r5\nmad r2, r4, {{{w}}}, r2\n' for o, w in ((1.5, .15), (3, .099), (4.5, .0653), (6, .0431), (7.5, .0285), (9, .0188))) + 'mov oC, r2\n'
# colours for the screen, the light that runs over, darker towards the edges
tone_f = '''
tex r2, r0.xy, tf0
tex r3, r0.xy, tf1
mul r2.xyz, r2, {0.8}
dp3 r2.w, r2, {0.3,0.59,0.11}
add r2.xyz, r2, -r2.w
mad r2.xyz, r2, {1.1}, r2.w
max r2.xyz, r2, {0}
mad r4.xyz, r2, {2.51}, {0.03}
mul r4.xyz, r4, r2
mad r5.xyz, r2, {2.43}, {0.59}
mad r5.xyz, r5, r2, {0.14}
rcp r6.x, r5.x
rcp r6.y, r5.y
rcp r6.z, r5.z
mul_sat r4.xyz, r4, r6
sqrt r2.x, r4.x
sqrt r2.y, r4.y
sqrt r2.z, r4.z
mul_sat r3.xyz, r3, c1.x
add r4.xyz, {1}, -r2
mad r2.xyz, r3, r4, r2
add r4.xy, r0, {-0.5}
mul r4.xy, r4, {1.1,1}
mul r4.xy, r4, r4
add r4.x, r4.x, r4.y
mad r4.x, r4.x, {-0.45}, {1}
mul r2.xyz, r2, r4.x
dp3 r2.w, r2, {0.3,0.59,0.11}      ; how bright, for the next step
mov oC, r2
'''
# smoother edges: looks along the edge that the brightness of the four corners shows
edge_f = '''
tex r2, r0.xy, tf0
mad r3.xy, c0, {-1,-1}, r0
tex r4.w___, r3.xy, tf0
mad r3.xy, c0, {1,-1}, r0
tex r4._w__, r3.xy, tf0
mad r3.xy, c0, {-1,1}, r0
tex r4.__w_, r3.xy, tf0
mad r3.xy, c0, {1,1}, r0
tex r4.___w, r3.xy, tf0
min r5.xy, r4, r4.zwzw
min r5.x, r5.x, r5.y
min r5.x, r5.x, r2.w
max r5.zw, r4, r4.xxxy
max r5.zw, r4.xxzw, r4.xxxy
max r5.y, r5.z, r5.w
max r5.y, r5.y, r2.w
dp4 r6.x, r4, {-1,-1,1,1}
dp4 r6.y, r4, {1,-1,1,-1}
dp4 r6.z, r4, {0.03125,0.03125,0.03125,0.03125}
max r6.z, r6.z, {0.0078}
max r7.xy, r6, -r6
min r7.x, r7.x, r7.y
add r7.x, r7.x, r6.z
rcp r7.x, r7.x
mul r6.xy, r6, r7.x
max r6.xy, r6, {-6}
min r6.xy, r6, {6}
mul r6.xy, r6, c0
mad r3.xy, r6, {0.16667}, r0
mad r3.zw, r6.xxxy, {-0.16667}, r0.xxxy
tex r8, r3.xy, tf0
tex r9, r3.zw, tf0
add r8, r8, r9
mul r8, r8, {0.5}
mad r3.xy, r6, {0.5}, r0
mad r3.zw, r6.xxxy, {-0.5}, r0.xxxy
tex r9, r3.xy, tf0
tex r10, r3.zw, tf0
add r9, r9, r10
mul r9, r9, {0.25}
mad r9, r8, {0.5}, r9
add r10.x, r9.w, -r5.x             ; too far: take the nearer pair
add r10.y, r5.y, -r9.w
min r10.x, r10.x, r10.y
cndge r8, r10.x, r9, r8
add r10.x, r5.y, -r5.x             ; no edge: leave it
add r10.x, r10.x, {-0.06}
cndge r2, r10.x, r8, r2
mov r2.w, {1}
mov oC, r2
'''.replace('max r5.zw, r4, r4.xxxy\n', '')
P = [('solid_v', 'v', solid_v), ('shadow_v', 'v', shadow_v), ('flat_v', 'v', flat_v), ('solid_f', 'f', solid()), ('holes_f', 'f', solid(holes=1)), ('lit_f', 'f', solid(lights=3)), ('wide_f', 'f', solid(lights=8)), ('water_f', 'f', solid(water=1)), ('shadow_f', 'f', shadow_f), ('flat_f', 'f', flat_f), ('puff_f', 'f', puff_f), ('bright_f', 'f', bright_f), ('blur_f', 'f', blur_f), ('tone_f', 'f', tone_f), ('edge_f', 'f', edge_f)]
print('/* made by chips.py */\ntypedef struct { const U32* code; int n,regs,out; } Chip;\nenum { ' + ','.join(p[0].upper() for p in P) + ',PROGS };'); R = []
for n, k, t in P: o, top, ni = program(k, t); print(f'static const U32 {n}_[]={{' + ','.join(map(hex, o)) + '};'); R.append(f'{{{n}_,{len(o)},{top},{ni}}}')
print('static const Chip CHIP[PROGS]={' + ','.join(R) + '};')
for k in 'vf': assert len(pool[k]) <= 128, len(pool[k]); print(f'static const float FIX{k.upper()}[]={{' + ','.join(repr(float(x)) + 'f' for v in pool[k] for x in v) + '};')
