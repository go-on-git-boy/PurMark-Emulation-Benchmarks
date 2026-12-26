# music.py DIR RATE music.wav gain : five pieces (title and four scenes), left and right, in the console's own 4 bits a number
import sys,numpy as np,subprocess
D=sys.argv[1]
# the music: five pieces, left and right, in the console's own 4 bits a number
ST=[7,8,9,10,11,12,13,14,16,17,19,21,23,25,28,31,34,37,41,45,50,55,60,66,73,80,88,97,107,118,130,143,157,173,190,209,230,253,279,307,337,371,408,449,494,544,598,658,724,796,876,963,1060,1166,1282,1411,1552,1707,1878,2066,2272,2499,2749,3024,3327,3660,4026,4428,4871,5358,5894,6484,7132,7845,8630,9493,10442,11487,12635,13899,15289,16818,18500,20350,22385,24623,27086,29794,32767]
RATE=int(sys.argv[2])
m=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",sys.argv[3],"-af",f"lowpass=f={RATE*0.44:.0f}","-ar",str(RATE),"-ac","2","-f","s16le","-"],stdout=subprocess.PIPE,check=True).stdout,"<i2").reshape(-1,2)*float(sys.argv[4])
open(D+"/adpcm.c","w").write(r'''#include <stdio.h>
#include <stdlib.h>
static const int ST[89]={'''+",".join(map(str,ST))+r'''}; int main(int c,char**v){ int n=atoi(v[1]); short*x=malloc(n*2); fread(x,2,n,stdin); int p=x[0],i=30; int h=(p&65535)|i<<16; fwrite(&h,4,1,stdout); int b=0; for(int k=0;k<n;k++){ int best=0,be=1<<30,bp=0; for(int q=0;q<16;q++){ int s=ST[i],d=s>>3; if(q&1)d+=s>>2; if(q&2)d+=s>>1; if(q&4)d+=s; int r=q&8?p-d:p+d; r=r>32767?32767:r<-32767?-32767:r; int e=abs(r-x[k]); if(e<be){be=e;best=q;bp=r;} } p=bp; static const int A[8]={-1,-1,-1,-1,2,4,6,8}; i+=A[best&7]; i=i<0?0:i>88?88:i; if(k&1){ putchar(b|best<<4);} else b=best; } return 0; }''')
subprocess.run(["gcc","-O2","-w",D+"/adpcm.c","-o",D+"/adpcm"],check=True); at=[]; body=b""
for a,b in ((0,4),(4,14.5),(14.5,25),(25,35.5),(35.5,46)):
    for s in (0,1):
        x=np.clip(m[round(a*RATE):round(b*RATE),s]*(1 if a else .85),-32768,32767).astype("<i2"); x=x[:len(x)//8*8]; r=subprocess.run([D+"/adpcm",str(len(x))],input=x.tobytes(),stdout=subprocess.PIPE,check=True).stdout; assert len(r)==len(x)//2+4; at+=[len(body),len(r)//4]; body+=r
open(D+"/music.bin","wb").write(np.array(at,"<u4").tobytes()+body)
open(D+"/rate.h","w").write(f"#define RATE {RATE}\n"); open(D+"/assets.s","w").write("".join(f"\t.section .rodata\n\t.balign 32\n\t.global {n}_bin\n{n}_bin:\n\t.incbin \"{D}/{n}.bin\"\n" for n in ("pics","pals","music")))
