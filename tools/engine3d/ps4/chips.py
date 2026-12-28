#!/usr/bin/env python3
# chips.py OUT : chip.cl -> chips.h, the programs as the PlayStation 4's picture chip reads them, each with its register numbers
import subprocess, sys, re, struct, hashlib, os
from concurrent.futures import ThreadPoolExecutor
O = sys.argv[1]; CL = ['-target', 'amdgcn--', '-mcpu=bonaire']
def run(*a): subprocess.run(a, check=True, stderr=subprocess.DEVNULL)
run('clang', *CL, '-x', 'cl', '-cl-std=CL2.0', '-Xclang', '-finclude-default-header', '-O1', '-ffast-math', '-Wno-everything', '-emit-llvm', '-S', 'chip.cl', '-o', f'{O}/chip.ll')
src = open(f'{O}/chip.ll').read()
progs = [m[1] for m in re.finditer(r'^define [^\n]*@(\w+_[vf])\(', src, re.M)]
run('llvm-link', f'{O}/chip.ll', 'gcn.ll', '-o', f'{O}/all.bc')
def make(p):
    if p.endswith('_v'): w = f'define amdgpu_vs void @main(i32 inreg %a,i32 inreg %b,i32 %id) #9 {{ call void @{p}(i32 %a,i32 %b,i32 %id) ret void }}\n'
    else: w = (f'define amdgpu_ps void @main(i32 inreg %a,i32 inreg %b,i32 inreg %m,<2 x float> %x0,<2 x float> %ij,<2 x float> %x1,<3 x float> %x2,<2 x float> %x3,<2 x float> %x4,<2 x float> %x5,float %x6,float %px,float %py) #9 '
               f'{{ %u=insertelement <2 x float> undef,float %px,i32 0\n %v=insertelement <2 x float> %u,float %py,i32 1\n call void @{p}(i32 %a,i32 %b,i32 %m,<2 x float> %ij,<2 x float> %v) ret void }}\n')
    d = next(m[0] for m in re.finditer(r'^define [^\n]*', src, re.M) if f'@{p}(' in m[0]); arg = re.sub(r'%\d+', '', re.search(r'\((.*?)\)(?: local| #| )', d)[1])
    w += f'declare void @{p}({"i32,i32,i32" if p.endswith("_v") else "i32,i32,i32,<2 x float>,<2 x float>"})\n' + 'attributes #9 = { "InitialPSInputAddr"="2" "target-cpu"="bonaire" "denormal-fp-math-f32"="preserve-sign,preserve-sign" "amdgpu-ieee"="false" "no-nans-fp-math"="true" "unsafe-fp-math"="true" }\n'
    f = f'{O}/{p}'; open(f + '.ll', 'w').write('target triple="amdgcn--"\n' + w)
    run('llvm-link', f'{O}/all.bc', f + '.ll', '-o', f + '.0'); run('opt', '-passes=internalize,default<O3>', '-internalize-public-api-list=main', f + '.0', '-o', f + '.bc')
    run('llc', '-march=amdgcn', '-mcpu=bonaire', '-filetype=obj', f + '.bc', '-o', f + '.o'); run('llvm-objcopy', '-O', 'binary', '--only-section=.text', f + '.o', f + '.bin'); run('llc', '-march=amdgcn', '-mcpu=bonaire', f + '.bc', '-o', f + '.s')
    c = open(f + '.bin', 'rb').read()
    n = len(c) // 4; w = list(struct.unpack(f'<{n}I', c[:n * 4]))
    while w and w[-1] in (0xBF9F0000, 0xBF800000, 0): w.pop()                      # filling behind the end
    assert 0xBF810000 in w, p
    w = [0xBEEB03FF, 0] + w; w += [0xBF800000] * (len(w) % 2); w[1] = len(w) // 2 - 1; h = hashlib.sha1(c).digest()
    # behind the program: the mark every program for this console has
    w += list(struct.unpack('<7I', b'OrbShdr\x07' + struct.pack('<IBBBB', (1 if p.endswith('_f') else 0) << 2 | len(w) * 4 << 8, 0, 0, 0, 0) + h[:8] + h[8:12]))
    t = open(f + '.s').read(); assert 'gotpcrel' not in t and '.rodata' not in t, p
    v = [int(x) for x in re.findall(r'\.long\t(\d+)', t.split('.text', 2)[1])]; g = dict(zip(v[::2], v[1::2]))
    return p, w, g
with ThreadPoolExecutor(4) as e: res = list(e.map(make, progs))
with open(f'{O}/chips.h', 'w') as f:
    f.write('/* made by chips.py from chip.cl */\ntypedef struct { const U32* code; int n; U32 r1,r2,ena,addr; } Chip;\nenum { ' + ','.join(p.upper() for p, _, _ in res) + ',PROGS };\n')
    for p, w, g in res: f.write(f'static const U32 {p}_[]={{' + ','.join(map(hex, w)) + '};\n')
    f.write('static const Chip CHIP[PROGS]={' + ','.join('{%s_,sizeof %s_,%#x,%#x,%#x,%#x}' % (p, p, g.get(0xB128 if p.endswith('_v') else 0xB028, 0), g.get(0xB12C if p.endswith('_v') else 0xB02C, 0), g.get(0x286CC, 0), g.get(0x286D0, 0)) for p, _, g in res) + '};\n')

