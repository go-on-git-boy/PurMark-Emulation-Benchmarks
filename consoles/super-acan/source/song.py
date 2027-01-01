"""song.py : the show's own song in 8 bits, 256 samples a sixtieth of a second -> song.pcm"""
import sys,os,subprocess,numpy as np; from scipy import signal as S; T=os.environ.get('TOOLS') or os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../tools')
PITCH=351; RATE=53693175/1200*PITCH*64/65536; LEAD=3
def song(ticks,gain=1.):
    m=os.environ.get('MUSIC') or T+'/show/out/music.wav'
    s=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',m,'-t','47','-ac','1','-ar','%d'%round(RATE*4),'-af',"volume='if(between(t,25,35.5),0.87,1)':eval=frame",'-f','f32le','-'],capture_output=True,check=True).stdout,'<f4').astype(float)
    X=np.fft.rfft(s); f=np.fft.rfftfreq(len(s),1/round(RATE*4)); s=np.fft.irfft(X/np.sinc(np.minimum(f,7000)/RATE)**1.5,len(s)) # what the console's own steps take from the high notes
    s=S.resample_poly(s,1,4,window=('kaiser',9)); s=np.concatenate([s[LEAD*256:],np.zeros(ticks*256)])[:ticks*256]; k=np.percentile(abs(s),99.95); s=s/k*.95*gain
    s=np.where(abs(s)>.8,np.sign(s)*(.8+.18*np.tanh((abs(s)-.8)/.18)),s); n=int(.4*RATE); s[-n:]*=np.linspace(1,0,n); s[:400]*=np.linspace(0,1,400)
    return np.clip(np.round(s*127)+128,1,255).astype(np.uint8)
