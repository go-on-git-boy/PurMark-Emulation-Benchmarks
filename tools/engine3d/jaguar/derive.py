"""derive.py DREAMCAST_SOURCE OUT : the Jaguar has no hardware for numbers with a point, so it takes the Dreamcast staging in whole numbers, which is the PlayStation version's
(consoles/ps1/source: scenes.h, the things of models.py, load.h, the name, the letters, what the microphone says, the music with the quiet farts).
Those files are taken as they are; what belongs to the Jaguar is in the files of this folder. Stops with an error if one of them is no longer there."""
import sys,os,shutil
dc=sys.argv[1]; out=sys.argv[2]+'/'; ps1=os.path.join(dc,'..','..','ps1','source')
for f in ('scenes.h','models.py','load.h','logo.py','letters.py','jokes.h','music.wav'):
    shutil.copy(os.path.join(ps1,f),out+f)
# pm3 copies the Dreamcast's own files of these names first; the whole-number ones take their place above. The rest of them is not used here
# the two 32 bit divisions that the 68000 would do hundreds of times a picture, as 16 bit ones (the answers differ by a step at most, in the picture only)
t=open(out+'scenes.h').read()
for a,b in (('(z*z/72727)','dv(ms(z>>1,z>>1),18182)'),('l*l*22/80000','dv(ms(l,l),3636)')):
    if a not in t: sys.exit('derive.py: '+a+' is no longer in scenes.h')
    t=t.replace(a,b)
open(out+'scenes.h','w').write(t)
for f in ('models.h','colormap.h','font.h','music.adp'):
    if os.path.exists(out+f): os.remove(out+f)
