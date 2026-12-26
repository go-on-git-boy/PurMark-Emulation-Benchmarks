# music.py SONG.wav OUT.raw : the music track, every scene's piece moved to where the scene begins, 6 pictures later as on the card (240 and 4 times 630 pictures at 59.826 a second)
import subprocess,sys,os,numpy as np
LOUD=float(os.environ.get("LOUD","1.42")); x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",sys.argv[1],"-ar","44100","-ac","2","-f","f32le","-"],capture_output=True,check=True).stdout,"<f4").reshape(-1,2)
n=int((240+2520)/59.826*44100); n+=-n%588+588*75; o=np.zeros((n,2))
for a,t,l in [(0,0,4)]+[(4+10.5*i,240+630*i,10.5) for i in range(4)]:
    q=x[round(a*44100):round((a+l)*44100)]; s=round((t+6*(t>0))/59.826*44100); o[s:s+len(q)]=q
o*=LOUD; print("loudest",np.abs(o).max()); np.round(np.clip(o,-1,1)*32767).astype("<i2").tofile(sys.argv[2])
