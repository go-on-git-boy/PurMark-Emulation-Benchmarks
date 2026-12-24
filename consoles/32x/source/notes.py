# notes.py > notes.h : tune and drums for the sound processor
import math,random
no=random.Random(5); no=[no.uniform(-1,1) for _ in range(4000)]
kick=[128+int(110*math.sin(2*math.pi*14*(i/2000)**.5)*(1-i/2000)**1.3) for i in range(2000)]; snare=[max(1,min(255,128+int((no[i]*.7+.5*math.sin(i*2*math.pi*180/8000))*100*(1-i/1600)**2))) for i in range(1600)]
TUNE=[0,7,12,7,15,12,7,3, -4,3,8,3,12,8,3,0, -2,5,10,5,14,10,5,2, -5,2,7,2,11,7,2,-1]; BASS=[-24,-24,-28,-28,-26,-26,-29,-29]
def fm(v):
    n=261.6*2**(v/12)*144*(1<<20)/7670454; b=1
    while n>=2048: n/=2; b+=1
    while n<1024 and b>0: n*=2; b-=1
    return b<<11|int(n)
psg=lambda v:round(3579545/(32*261.6*2**(v/12)))
o=[]
def z(n,t,v): o.append(f"static const {t} {n}[]={{{','.join(map(str,v))}}};")
z("kick","unsigned char",kick); z("snare","unsigned char",snare); z("tune","unsigned int",[fm(v) for v in TUNE]); z("tune5","unsigned int",[fm(v+7) for v in TUNE]); z("bass","unsigned int",[fm(v) for v in BASS]); z("arp","unsigned int",[psg(v+12) for v in TUNE])
print("/* made by notes.py */\n"+"\n".join(o))
