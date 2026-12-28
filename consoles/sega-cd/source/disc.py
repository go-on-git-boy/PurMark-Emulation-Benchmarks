# disc.py OUT : the disc. Track 1: a line of text, nothing of the system's. Track 2: the music, 46 seconds as on every PurMark benchmark
import sys,subprocess,numpy as np,os
o=sys.argv[1]; name=os.path.basename(o)
bcd=lambda v:v//10<<4|v%10
t=b"PURMARK FOR SEGA CD: THE PROGRAM IS IN THE .GEN FILE, KEEP THE THREE FILES TOGETHER. ".ljust(2048,b" ")
d=b"".join(b"\0"+b"\xff"*10+b"\0"+bytes([bcd((i+150)//4500),bcd((i+150)//75%60),bcd((i+150)%75),1])+t+bytes(288) for i in range(300))
a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','music.flac','-f','s16le','-ac','2','-ar','44100','-'],capture_output=True,check=True).stdout,'<i2').astype(np.float32)
a=np.clip(np.round(a*10**(float(os.environ.get('MUSIC_DB','3'))/20)),-32768,32767).astype('<i2').tobytes(); a+=bytes(-len(a)%2352)
open(o+'.bin','wb').write(d+a)
open(o+'.cue','w',newline='').write('FILE "%s.bin" BINARY\r\n  TRACK 01 MODE1/2352\r\n    INDEX 01 00:00:00\r\n  TRACK 02 AUDIO\r\n    PREGAP 00:02:00\r\n    INDEX 01 00:04:00\r\n'%name)
