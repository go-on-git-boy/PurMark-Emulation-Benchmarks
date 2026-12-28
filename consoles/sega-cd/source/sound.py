# sound.py CUTFOLDER : from the 50 seconds that every PurMark benchmark plays (music/cut.tgz) makes music.flac, the track for the disc (stereo, without the voice),
# and fart.raw, CROWD's voice alone for the unit's sound chip. Run only when the recording changes; both files lie beside it
import sys,wave,subprocess,numpy as np
def read(n): w=wave.open(sys.argv[1]+'/'+n); return np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2).astype(np.float32),w.getframerate()
bare,R=read('benchmark-cut-48000-without-farts.wav'); full,_=read('benchmark-cut-48000.wav')
def ff(x,rate,ch,out): return subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(R),'-ac',str(x.shape[1]),'-i','-','-ar',str(rate),'-ac',str(ch)]+out,input=(x/32768).astype(np.float32).tobytes(),capture_output=True,check=True).stdout
ff(bare[:46*R],44100,2,['-sample_fmt','s16','-compression_level','8','music.flac'])
v=(full-bare)[25*R:int(35.5*R)].mean(1,keepdims=True); q=np.frombuffer(ff(v,16006,1,['-f','f32le','-']),'<f4').copy(); peak=np.abs(q).max(); q=np.clip(np.round(q/peak*126),-126,126).astype(int)
b=np.where(q<0,-q,q|128).astype(np.uint8) # sign and size: the highest bit set means up
open('fart.raw','wb').write(b.tobytes()+bytes(-len(b)&31)); print('voice',len(b),'peak',peak*32768,'of 32768')
