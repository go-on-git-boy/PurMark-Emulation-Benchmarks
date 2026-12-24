# film.py FRAMES SOUND OUT.ogv : the disc, from the pictures (vi-N.ppm, 60 a second) and the sound of a run of our Viper benchmark in MAME
import json,subprocess,sys,os,tempfile,numpy as np
F,S,O=sys.argv[1:4]; L=json.load(open(F+"/u.json")); black=[k for k,(i,b) in enumerate(L) if b][2:]; dark=bytes((16,24,40))*(640*480)
pic=lambda i: open(f"{F}/vi-{i}.ppm","rb").read()[-640*480*3:]
snd=np.fromfile(S,np.int16).reshape(-1,2); rate=len(snd)/3300        # pairs for each picture of the run
frames=[dark]*150; audio=[np.zeros((44100*5,2),np.int16)]
for b in black:
    u=[i for i,_ in L[b+1:b+301]]; assert len(u)==300
    frames+=u+[dark]*15; at=int(u[0]*rate); a=snd[at:at+441000].astype(np.float32); fade=np.ones(len(a),np.float32); fade[:400]=np.linspace(0,1,400); fade[-400:]=np.linspace(1,0,400); audio+=[(a*fade[:,None]).astype(np.int16),np.zeros((22050,2),np.int16)]
# 30 dark seconds: once DirkSimple's film reader has read ahead to the end of the film, it can't jump any more
frames+=[dark]*900; audio.append(np.zeros((44100*30,2),np.int16)); w=tempfile.mktemp(".raw"); np.concatenate(audio).tofile(w)
p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","640x480","-r","30","-i","-","-f","s16le","-ar","44100","-ac","2","-i",w,"-c:v","libtheora","-q:v","8","-g","15","-pix_fmt","yuv420p","-c:a","libvorbis","-q:a","5","-fflags","+bitexact","-flags:v","+bitexact","-flags:a","+bitexact","-map_metadata","-1",O],stdin=subprocess.PIPE)
for f in frames: p.stdin.write(f if isinstance(f,bytes) else pic(f))
p.stdin.close(); p.wait(); os.remove(w); print(len(frames),"pictures",os.path.getsize(O))
