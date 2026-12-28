#!/usr/bin/env python3
"""music.py IN.wav OUT.adp : the track as 32000 Hz stereo, 4 bits a sample (left in the low half of each byte). Needs ffmpeg"""
import sys,subprocess,array
d=array.array('h',subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-af','volume=-2dB','-ar','32000','-ac','2','-f','s16le','-'],stdout=subprocess.PIPE,check=True).stdout)
T=[230,230,230,230,307,409,512,614]; out=bytearray(len(d)//2); err=0
for c in range(2):
    x=0; s=127
    for i in range(len(d)//2):
        v=d[i*2+c]-x; n=0
        if v<0: n=8; v=-v
        q=(v*8//s-1+1)//2 if v*8>=s else 0
        q=min(7,max(0,q)); e=((1+2*q)*s)>>3; x+=-e if n else e; x=min(32767,max(-32768,x)); s=min(24576,max(127,s*T[q]>>8)); out[i]|=(n|q)<<(4*c); err+=(d[i*2+c]-x)**2
import math; p=sum(v*v for v in d[::7])*7
print('bytes',len(out),'signal to noise %.1f dB'%(10*math.log10(p/max(err,1))))
open(sys.argv[2],'wb').write(out)
