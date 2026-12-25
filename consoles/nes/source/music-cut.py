# music-cut.py : makes the 50 seconds of music with quiet farts out of the whole track (needs numpy, scipy, ffmpeg)
#   NES=1 QUIET=10 python3 music-cut.py "RIFFAGE v1.mp3" gastricdistress_bylfa_0.wav OUTDIR
# QUIET=10: every fart is 10 dB below what the band plays at that moment, and the band no longer steps back. NES=1: measured in what sound.py leaves of the sound
# Every benchmark: title 4 s, FLIGHT 4.0, RACE 14.5, CROWD 25.0, BATTLE 35.5, result page 46.0. All cuts lie on a beat of the track.
import sys,subprocess,wave,numpy as np
R=48000; x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-f','s16le','-ac','2','-ar',str(R),'-'],stdout=-1,check=True).stdout,'<i2').reshape(-1,2).astype(np.float32)/32768
LEAD=.004 # a hit begins a little before its loudest place
# The song has four riffs. A: 0 to 42.7, B: 49 to 81, C: 81 to 113, and D, two bars that answer A four times (8, 18.7, 29.3, 40). Each scene has one of them, and no scene has a piece of another's
PARTS=[(0,45.096,14.5),   # title and FLIGHT: the break, then riff B begins with the first scene
       (14.5,10.667,8),(22.5,21.333,2.5),       # RACE: riff A, 180 beats a minute, without the answer D
       (25,8,8/3),(25+8/3,56/3,8/3),(25+16/3,88/3,8/3),(33,40,2.5),   # CROWD: riff D, all four times it is played
       (35.5,102.592,14.5)]# BATTLE: riff C, to the end of the track
out=np.zeros((50*R,2),np.float32); F=int(.004*R); up=np.linspace(0,1,F,dtype=np.float32)[:,None]
for at,src,l in PARTS:
    a=int(round(at*R)); s=int(round((src-LEAD)*R)); n=min(int(round(l*R)),len(x)-s,len(out)-a); p=x[s:s+n].copy(); p[:F]*=up; out[a:a+n]+=p
    if at+l<50: out[a+n-F:a+n]*=up[::-1]
# CROWD: the band plays on, a little quieter, and steps back whenever the microphone speaks
out[int(25*R):int(35.5*R)-int(LEAD*R)]*=.76
# every scene fades in and out; between two scenes, and on the result page, the band is silent
env=np.zeros(len(out),np.float32); T=np.arange(len(out),dtype=np.float32)/R
for a,b,i,o in ((0,3.95,.5,.9),(4,14.05,.7,1.1),(14.5,24.55,.7,1.1),(25,35.05,.7,1.1),(35.5,45.55,.7,1.1)): env=np.maximum(env,np.sin(np.clip(np.minimum((T-a)/i,(b-T)/o),0,1)*np.pi/2)**2)
out*=env[:,None]
# CROWD: what the microphone says. "Gastric Distress" by LFA (opengameart.org, CC0), made with mouth and hands
g=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',sys.argv[2],'-f','s16le','-ac','1','-ar',str(R),'-'],stdout=-1,check=True).stdout,'<i2').astype(np.float32)/32768
VOICE=[(10.41,.46),(8.41,.38),(11.47,.28),(19.49,.30),(17.03,.60),(2.27,.70)]   # where each sound lies in the recording, and how long it is
JOKES=[ # second of the scene, sound, speed, loudness
 (.35,0,1.05,.8),(.80,1,1.1,.8),(1.12,2,.95,.6),(1.42,3,1.0,.7),(1.80,1,.9,.8),(2.35,4,.78,1),           # a joke; at 3.3 they laugh
 (3.85,1,1.15,.7),(4.18,3,1.2,.7),(4.45,2,1.1,.6),(4.75,0,1.0,.8),(5.25,5,.85,1),(6.35,2,.8,.6),          # another one; nobody laughs
 (8.95,2,1.35,.4)]                                                                                        # they all look at you
bus=np.zeros(11*R,np.float32)
for t,v,sp,vol in JOKES:
    a,l=VOICE[v]; q=g[int(a*R):int((a+l)*R)]; q=q/np.abs(q).max(); n=int(len(q)/sp); q=np.interp(np.arange(n)*sp,np.arange(len(q)),q).astype(np.float32); k=int(.012*R); q[:k//4]*=np.linspace(0,1,k//4); q[-k:]*=np.linspace(1,0,k); i=int(t*R); bus[i:i+n]+=q*vol*.5
loud=np.sqrt(np.convolve(bus**2,np.ones(R//15)/(R//15),'same')); duck=1-.5*np.clip(np.convolve(loud,np.ones(R//5)/(R//5),'same')/.08,0,1)
at=25*R; out[at:at+int(10.5*R)]*=duck[:int(10.5*R),None]; room=np.roll(bus,int(.047*R))*.22+np.roll(bus,int(.083*R))*.13; room[:R//10]=0
import os
QUIET=float(os.environ.get('QUIET','0'))
if QUIET: out[at:at+int(10.5*R)]/=duck[:int(10.5*R),None]   # the farts are quiet: the band need not step back
FA=np.stack([bus+room,bus+np.roll(room,int(.009*R))],1)
from scipy import signal as SG
so=lambda b,o,k: SG.butter(o,b,k,fs=R,output='sos')
def ear(q): return SG.sosfilt(so(60,2,'hp'),q,axis=0)+.58*SG.sosfilt(so(1500,1,'hp'),q,axis=0)
def nes_(q): z=SG.sosfilt(so(130,2,'hp'),q,axis=0); z=z+1.2*SG.sosfilt(so([500,2600],1,'bp'),z,axis=0); return SG.sosfilt(so(4500,2,'lp'),z,axis=0) # what sound.py leaves of it
def kw(q): return ear(nes_(q.mean(1)) if os.environ.get('NES') else q)
on=np.zeros(len(bus),bool)
for t,v,sp,vol in JOKES: on[int(t*R):int((t+VOICE[v][1]/sp)*R)]=1
mu=out[at:at+len(bus)]
def lev(q): return 10*np.log10((kw(q)[on]**2).mean())
if QUIET:
    # every fart by itself: QUIET dB below what the band plays at that moment
    b2=np.zeros(len(bus),np.float32); FA0=FA; FA=np.zeros_like(FA)
    for t,v,sp,vol in JOKES:
        i=int(t*R); n=int(VOICE[v][1]/sp*R)+1; o=np.zeros(len(bus),np.float32); p,q_=VOICE[v]; q=g[int(p*R):int((p+q_)*R)]; q=q/np.abs(q).max(); m_=int(len(q)/sp); q=np.interp(np.arange(m_)*sp,np.arange(len(q)),q).astype(np.float32); k=int(.012*R); q[:k//4]*=np.linspace(0,1,k//4); q[-k:]*=np.linspace(1,0,k); o[i:i+m_]=q
        r_=np.roll(o,int(.047*R))*.22+np.roll(o,int(.083*R))*.13; F1=np.stack([o+r_,o+np.roll(r_,int(.009*R))],1); z=slice(i,i+m_)
        FA+=F1*np.sqrt((kw(mu)[z]**2).mean()/(kw(F1)[z]**2).mean())*10**(-QUIET/20)
print('farts against music while they sound: %.1f dB'%(lev(FA)-lev(mu)))
for t,v,sp,vol in JOKES:
    z=slice(int(t*R),int((t+VOICE[v][1]/sp)*R)); print('  at %.2f s: %.1f'%(t,10*np.log10((kw(FA)[z]**2).mean()/(kw(mu)[z]**2).mean())),end='')
print(); full=out.copy(); out[at:at+len(bus)]+=FA
np.save(sys.argv[3]+'/parts.npy',np.stack([mu.mean(1),FA.mean(1)]))
# every scene gets the same loudness, measured like television does (LUFS), farts and music together, and nothing comes near the limit
LOUD,PEAK=-18.,.5   # in the file. The console turns it down to -20 LUFS, see README.md of the template
def lufs(q): r=subprocess.run(['ffmpeg','-hide_banner','-f','f32le','-ar',str(R),'-ac','2','-i','-','-af','ebur128','-f','null','-'],input=q.astype('<f4').tobytes(),capture_output=True).stderr.decode().split('Summary')[-1]; return float(r.split('I:')[1].split()[0])
for name,a,b in (('title',0,4),('FLIGHT',4,14.5),('RACE',14.5,25),('CROWD',25,35.5),('BATTLE',35.5,46)):
    q=out[int(a*R):int(b*R)]; w=slice(int(.7*R),int(-1.4*R))
    for _ in range(4): q*=10**((LOUD-lufs(q[w]))/20); h=np.abs(q); q[:]=np.where(h>PEAK*.7,np.sign(q)*(PEAK*.7+PEAK*.3*np.tanh((h-PEAK*.7)/(PEAK*.3))),q)   # soft at the top
    print(name,'loudness %.1f LUFS, loudest point %.1f dB'%(lufs(q[w]),20*np.log10(np.abs(q).max())))
m=[int(min(255,255*(loud[int((k+.5)*R/30)]/loud.max())**.6)) for k in range(300)]
with open(sys.argv[3]+'/jokes.h','w') as f:
    f.write('/* jokes.h : made by cut.py. What the microphone says in CROWD: 30 steps a second, counted from the start of the scene */\n'
     '/* for a console that plays the sounds itself: step, which of the six sounds, speed (4096 is 1.0), loudness (128 is 1.0) */\nstatic const short JOKE[][4]={'+','.join('{%d,%d,%d,%d}'%(round(t*30),v,round(sp*4096),round(vol*128)) for t,v,sp,vol in JOKES)+'};\n'
     '/* how far its mouth is open in every step, 0 to 255 */\nstatic const unsigned char MOUTH[300]={'+','.join(map(str,m))+'};\n')
for k,(a,l) in enumerate(VOICE):
    q=g[int(a*R):int((a+l)*R)]; q=np.convolve(q,np.sinc(np.arange(-24,25)/4.35)*np.hamming(49)/4.35,'same'); n=int(len(q)*11025/R); q=np.interp(np.arange(n)*R/11025,np.arange(len(q)),q); q[-120:]*=np.linspace(1,0,120); (q/np.abs(q).max()*125).round().astype(np.int8).tofile(sys.argv[3]+f'/joke{k}.raw')   # signed, 8 bit, 11025 a second
print('loudest',float(np.abs(out).max()))
with wave.open(sys.argv[3]+'/benchmark-cut-48000.wav','wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(R); f.writeframes((np.clip(out,-1,1)*32767).round().astype('<i2').tobytes())
