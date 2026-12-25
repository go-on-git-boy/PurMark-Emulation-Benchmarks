# music.py MUSIC.wav : the recording as the sound processor reads it. music.bin, songs.h
import sys,wave,numpy as np
RATE=3579545/176; f=wave.open(sys.argv[1]); R=f.getframerate(); x=np.frombuffer(f.readframes(f.getnframes()),'<i2').reshape(-1,f.getnchannels()).mean(1)/32768
PARTS=[(0,4),(4,14.5),(14.5,25),(25,35.5),(35.5,46)]
def down(x): # to the rate of the console
    n=int(len(x)*RATE/R); k=RATE/R*.92; h=np.arange(-160,161); h=np.sinc(h*k)*k*np.kaiser(321,7); y=np.convolve(x,h,'same'); t=np.arange(n)*R/RATE; return np.interp(t,np.arange(len(y)),y)
GAIN=[float(v) for v in sys.argv[2].split(',')] if len(sys.argv)>2 else [3.0,4.95,4.5,3.95,4.95] # title and the four scenes, so that all come out at -20 LUFS
def soft(q): a=np.abs(q); return np.sign(q)*np.where(a<.7,a,.7+.3*np.tanh((a-.7)/.3)) # the loudest points are bent, not cut
y=down(x); out=bytearray(); song=[]
for k,(a,b) in enumerate(PARTS):
    out+=bytes((-len(out))%32768); song.append(len(out)//32768); q=y[int(a*RATE):int(b*RATE)]; L=np.abs(q*GAIN[k]).max(); q=soft(q*GAIN[k]); r=np.random.RandomState(k); v=np.clip(np.round(128+q*126+(r.rand(len(q))-r.rand(len(q)))*.35),0,255).astype(np.uint8); out+=v.tobytes()
out+=bytes([128])*65536; open('music.bin','wb').write(out); open('songs.h','w').write("static const u16 SONG[6]={"+",".join(map(str,song+[99]))+"};\n"); print(len(out),'bytes',song)
