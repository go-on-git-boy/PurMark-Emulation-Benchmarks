"""signs.py VPP_CSET_C : the built-in signs of the second picture chip, from O2EM's source file vpp_cset.c -> cset.h, for opt"""
import re,sys
t=open(sys.argv[1]).read(); v=[int(x,0) for x in re.findall(r'0x[0-9a-fA-F]+|\b\d+\b',t[t.index('{'):])]; assert len(v)==2560; a=[[v[e*1280+i*10:e*1280+i*10+10] for i in range(128)] for e in (0,1)]
use=[0x27,0x2c,0x2d,0x2e,0x2f,0x5c,0x5f,0x60,0x7b,0x7c,0x7d,0x7e,0x7f]; j=lambda r:'{'+','.join(map(str,r))+'}'
open('cset.h','w').write('static const u8 CS1[128][10]={'+','.join(map(j,a[1]))+'};\nstatic const int CN0=%d; static const u8 CS0[][11]={'%len(use)+','.join(j([u]+a[0][u]) for u in use)+'};\n')
