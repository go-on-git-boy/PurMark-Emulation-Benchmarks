#!/usr/bin/env python3
# chips.py OUT : chip.cl -> chips.h, the programs as the PlayStation 5's picture chip reads them, each with its register numbers
import subprocess, sys, re, struct
from concurrent.futures import ThreadPoolExecutor
O = sys.argv[1]; CPU = 'gfx1030'; CL = ['-target', 'amdgcn--', '-mcpu=' + CPU]
def run(*a): subprocess.run(a, check=True, stderr=subprocess.DEVNULL)
run('clang', *CL, '-x', 'cl', '-cl-std=CL2.0', '-Xclang', '-finclude-default-header', '-O1', '-ffast-math', '-Wno-everything', '-emit-llvm', '-S', 'chip.cl', '-o', f'{O}/chip.ll')
src = open(f'{O}/chip.ll').read()
progs = [m[1] for m in re.finditer(r'^define [^\n]*@(\w+_[vf])\(', src, re.M)]
run('llvm-link', f'{O}/chip.ll', 'gcn.ll', '-o', f'{O}/all.bc')
# A program for corners runs in groups that hold corners and triangles. The first wave of a group asks for room, then the triangles are handed on, then the corners are worked out.
CORNER = '''declare void @llvm.amdgcn.s.sendmsg(i32 immarg,i32)
declare i32 @llvm.amdgcn.mbcnt.lo(i32,i32)
declare void @llvm.amdgcn.exp.i32(i32 immarg,i32 immarg,i32,i32,i32,i32,i1 immarg,i1 immarg)
define amdgpu_gs void @main(i32 inreg %s0,i32 inreg %s1,i32 inreg %tg,i32 inreg %wave,i32 inreg %s4,i32 inreg %s5,i32 inreg %s6,i32 inreg %s7,i32 inreg %a,i32 inreg %b,i32 %prim,i32 %v1,i32 %v2,i32 %v3,i32 %v4,i32 %id,i32 %v6,i32 %v7,i32 %v8) #9 {
 %n0=lshr i32 %wave,24
 %n=and i32 %n0,15
 %first=icmp eq i32 %n,0
 br i1 %first,label %ask,label %go
ask: %vc0=lshr i32 %tg,12
 %vc=and i32 %vc0,511
 %pc0=lshr i32 %tg,22
 %pc1=and i32 %pc0,511
 %pc=shl i32 %pc1,12
 %m=or i32 %pc,%vc
 call void @llvm.amdgcn.s.sendmsg(i32 9,i32 %m)
 br label %go
go: %me=call i32 @llvm.amdgcn.mbcnt.lo(i32 -1,i32 0)
 %np0=lshr i32 %wave,8
 %np=and i32 %np0,255
 %isp=icmp ult i32 %me,%np
 br i1 %isp,label %p,label %v
p: call void @llvm.amdgcn.exp.i32(i32 20,i32 1,i32 %prim,i32 undef,i32 undef,i32 undef,i1 1,i1 0)
 br label %v
v: %nv=and i32 %wave,255
 %isv=icmp ult i32 %me,%nv
 br i1 %isv,label %c,label %end
c: call void @PROG(i32 %a,i32 %b,i32 %id)
 br label %end
end: ret void }
declare void @PROG(i32,i32,i32)
'''
def make(p):
    if p.endswith('_v'): w = CORNER.replace('PROG', p)
    else: w = (f'define amdgpu_ps void @main(i32 inreg %a,i32 inreg %b,i32 inreg %m,<2 x float> %x0,<2 x float> %ij,<2 x float> %x1,<3 x float> %x2,<2 x float> %x3,<2 x float> %x4,<2 x float> %x5,float %x6,float %px,float %py) #9 '
               f'{{ %u=insertelement <2 x float> undef,float %px,i32 0\n %v=insertelement <2 x float> %u,float %py,i32 1\n call void @{p}(i32 %a,i32 %b,i32 %m,<2 x float> %ij,<2 x float> %v) ret void }}\n'
               f'declare void @{p}(i32,i32,i32,<2 x float>,<2 x float>)\n')
    w += f'attributes #9 = {{ "InitialPSInputAddr"="2" "target-cpu"="{CPU}" "target-features"="+wavefrontsize32" "denormal-fp-math-f32"="preserve-sign,preserve-sign" "amdgpu-ieee"="false" "no-nans-fp-math"="true" "unsafe-fp-math"="true" }}\n'
    f = f'{O}/{p}'; open(f + '.ll', 'w').write('target triple="amdgcn--"\n' + w)
    run('llvm-link', f'{O}/all.bc', f + '.ll', '-o', f + '.0'); run('opt', '-passes=internalize,default<O3>', '-internalize-public-api-list=main', f + '.0', '-o', f + '.bc')
    run('llc', '-march=amdgcn', '-mcpu=' + CPU, '-filetype=obj', f + '.bc', '-o', f + '.o'); run('llvm-objcopy', '-O', 'binary', '--only-section=.text', f + '.o', f + '.bin'); run('llc', '-march=amdgcn', '-mcpu=' + CPU, f + '.bc', '-o', f + '.s')
    c = open(f + '.bin', 'rb').read(); n = len(c) // 4; w = list(struct.unpack(f'<{n}I', c[:n * 4]))
    while w and w[-1] != 0xBF810000: w.pop()                                       # filling behind the end
    assert w, p
    w += [0xBF9F0000] * 48                                                         # the chip reads ahead: end marks for it
    t = open(f + '.s').read(); assert 'gotpcrel' not in t and '.rodata' not in t, p
    v = [int(x) for x in re.findall(r'\.long\t(\d+)', t.split('.text', 2)[1])]; g = dict(zip(v[::2], v[1::2]))
    return p, w, g
with ThreadPoolExecutor(4) as e: res = list(e.map(make, progs))
with open(f'{O}/chips.h', 'w') as f:
    f.write('/* made by chips.py from chip.cl */\ntypedef struct { const U32* code; int n; U32 r1,r2,ena,addr; } Chip;\nenum { ' + ','.join(p.upper() for p, _, _ in res) + ',PROGS };\n')
    for p, w, g in res: f.write(f'static const U32 {p}_[]={{' + ','.join(map(hex, w)) + '};\n')
    f.write('static const Chip CHIP[PROGS]={' + ','.join('{%s_,sizeof %s_,%#x,%#x,%#x,%#x}' % (p, p, g.get(0xB228 if p.endswith('_v') else 0xB028, 0), g.get(0xB22C if p.endswith('_v') else 0xB02C, 0), g.get(0x286CC, 0), g.get(0x286D0, 0)) for p, _, g in res) + '};\n')
