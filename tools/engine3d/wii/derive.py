"""derive.py DREAMCAST_SOURCE OUT : the source for the Wii. The Wii's graphics, sound and video chips are the GameCube's, a faster copy, and are asked
the same way, so this is the GameCube's source: its derive.py changes the Dreamcast's files, its drawing and sound layers are taken as they are,
and only the name is put right here. build.sh here builds with libogc's Wii library."""
import sys,os,subprocess,shutil
E=os.path.dirname(os.path.abspath(__file__)); G=E+'/../gamecube/'; dc,out=sys.argv[1],sys.argv[2]+'/'
subprocess.run([sys.executable,G+'derive.py',dc,sys.argv[2]],check=True)
for f in ('gc.h','gcsound.h'): shutil.copy(G+f,out)
def sub(s,a,b):
    assert a in s,a[:70]; return s.replace(a,b,1)
m=open(out+'main.c').read()
m=sub(m,'Benchmarks: GameCube. The Dreamcast','Benchmarks: Wii. The Dreamcast'); m=sub(m,'gc.h is this console\'s way','gc.h (the GameCube\'s, which the Wii\'s chips understand) is this console\'s way')
m=sub(m,'#define CONSOLE "GAMECUBE"','#define CONSOLE "WII"')
open(out+'main.c','w').write(m)
