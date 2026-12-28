#!/bin/bash
# level.sh SOUND [RATE] : is the sound of a whole run at the shared level? SOUND is a .wav, or the raw 16 bit stereo sound of the emulator (RATE, else 44100)
# The run has to begin at the start of the program. Needs ffmpeg and python3 with numpy.
python3 -I - "$1" "${2:-44100}" <<'P'
import sys,subprocess,numpy as np
F,R=sys.argv[1],int(sys.argv[2]); TARGET,OFF,PEAK=-20.,1.5,-4.
ff=lambda a,d=None: subprocess.run(['ffmpeg','-hide_banner','-nostdin']+a if d is None else ['ffmpeg','-hide_banner']+a,input=d,capture_output=True)
if F.lower().endswith('.wav'): R=44100; x=np.frombuffer(ff(['-v','error','-i',F,'-f','s16le','-ar',str(R),'-ac','2','-']).stdout,'<i2').reshape(-1,2)
else: x=np.fromfile(F,'<i2'); x=x[:len(x)//2*2].reshape(-1,2)
a=np.abs(x.astype(int)); t0=int(np.argmax(a.max(1)>200))/R-.05; bad=0
print('sound begins at %.2f s, highest peak %.1f dBFS'%(t0,20*np.log10(max(1,a.max())/32768)))
for n,b,e in (('title',.3,3.7),('FLIGHT',4.5,13.5),('RACE',15,24),('CROWD',25.5,34.5),('BATTLE',36,45),('results',46.5,50)):
    q=x[int((t0+b)*R):int((t0+e)*R)]
    if len(q)<R: print(f'{n:8s} not in the recording'); bad=1; continue
    l=float(ff(['-f','s16le','-ar',str(R),'-ac','2','-i','-','-af','ebur128','-f','null','-'],q.tobytes()).stderr.decode().split('Summary')[-1].split('I:')[1].split()[0]); p=20*np.log10(max(1,np.abs(q.astype(int)).max())/32768)
    w='too loud' if l>TARGET+OFF or p>PEAK else 'too quiet' if l<TARGET-OFF and n not in('title','results') else 'good'; bad|=w!='good'
    print(f'{n:8s} {l:6.1f} LUFS  peak {p:6.1f} dBFS  {w}')
sys.exit(bad)
P
