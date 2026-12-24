#!/usr/bin/env python3
"""shaders.py : takes the shaders out of r_gl.c, turns them into the Wii U's form and compiles them with CafeGLSL
   use: python3 shaders.py /path/to/glslcompiler   -> shaders.h (already in this folder, so a normal build does not need this)"""
import re,subprocess,sys,os
here=os.path.dirname(os.path.abspath(__file__)); src=open(here+'/../r_gl.c').read()
def get(n):
    m=re.search(r'static const char\* '+n+r'=HEAD (.*?);\n(?=static)',src,re.S); return ''.join(re.findall(r'"((?:[^"\\]|\\.)*)"',m.group(1))).replace('\\n','\n')
LOC=dict(wp=0,wn=1,uv=2,col=3,sp=4); BIND=dict(tx=0,sh=1,b0=1,b1=2,b2=3,b3=4,b4=5)
def conv(s,vs):
    def io(m):
        out=[]
        for v in m.group(2).split(','): out.append('layout(location=%d) %s %s %s;'%(LOC.get(v,0),m.group(1).split()[0],m.group(1).split()[1],v))
        return ' '.join(out)
    s=re.sub(r'(?<!\) )\b((?:in|out) vec[234]) ([a-z,]+);',io,s)
    s=re.sub(r'uniform (sampler2D(?:Shadow)?) ([a-z0-9,]+);',lambda m:' '.join('layout(binding=%d) uniform %s %s;'%(BIND[v],m.group(1),v) for v in m.group(2).split(',')),s)
    return '#version 450 core\n'+s
S={'main':('vs_main','fs_main'),'shadow':('vs_sh','fs_sh'),'sprite':('vs_sp','fs_sp'),'blur':('vs_fu','fs_bl'),'final':('vs_fu','fs_fi')}
o='/* shaders.h : made by shaders.py from r_gl.c with CafeGLSL */\n'
for n,(v,f) in S.items():
    a=conv(get(v),1); b=conv(get(f),0)
    if n=='main': # normal and bone come in one 4-byte value
        a=a.replace('layout(location=1) in vec3 n;','layout(location=1) in vec4 nb;').replace(' layout(location=4) in float b;','').replace('void main(){','void main(){ vec3 n=nb.xyz; float b=nb.w*127.;')
    if n=='main': # Cemu (September 2026) writes a broken shader when fewer than four values go into one dFdx, so always four, all of them used
        old='vec2 ux=dFdx(uv),uy=dFdy(uv);'; old2='vec3 dx=dFdx(wp),dy=dFdy(wp);'; assert old in b and old2 in b
        b=b.replace(old,'vec4 g0=vec4(wp,uv.x),g1=vec4(uv.y,uv.x,wp.xz),gx=dFdx(g0),gy=dFdy(g0),jx=dFdx(g1),jy=dFdy(g1); vec2 ux=vec2((gx.w+jx.y)*.5,jx.x),uy=vec2((gy.w+jy.y)*.5,jy.x);')
        b=b.replace(old2,'vec3 dx=vec3((gx.x+jx.z)*.5,gx.y,(gx.z+jx.w)*.5),dy=vec3((gy.x+jy.z)*.5,gy.y,(gy.z+jy.w)*.5);')
    if n=='shadow':
        a=a.replace('layout(location=2) in vec2 t;','layout(location=1) in vec4 nb; layout(location=2) in vec2 t;').replace(' layout(location=4) in float b;','').replace('void main(){','void main(){ float b=nb.w*127.;')
        b=b.replace('uniform int fl;','uniform int fl; layout(location=0) out vec4 o;').replace('void main(){','void main(){ o=vec4(1.);')
    def number(t): # small whole numbers get lost in some emulators' value registers, so the flags travel as a float
        return t.replace('uniform int fl;','uniform float flags;').replace('void main(){','void main(){ int fl=int(flags+.5);',1) if 'uniform int fl;' in t else t
    a=number(a); b=number(b)
    a=a.replace('uv=a*.5+.5;','uv=vec2(a.x*.5+.5,.5-a.y*.5);') # the first line of a picture is the top one here
    for e,t in (('vert',a),('frag',b)): open('/tmp/%s.%s'%(n,e),'w').write(t)
    subprocess.run([sys.argv[1],'-vs','/tmp/%s.vert'%n,'-ps','/tmp/%s.frag'%n,'-o','/tmp/%s.gsh'%n,'--uniform-mode','register'],check=True)
    d=open('/tmp/%s.gsh'%n,'rb').read(); o+='static const unsigned char sh_%s[%d] __attribute__((aligned(256)))={'%(n,len(d))+','.join(map(str,d))+'};\n'; print(n,len(d))
open(here+'/shaders.h','w').write(o)
