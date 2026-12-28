"""derive.py DREAMCAST_SOURCE OUT : the 3DO has no hardware for numbers with a point, so it takes the Dreamcast staging in whole numbers, which is the PlayStation version's
(consoles/ps1/source: scenes.h, the things of models.py, load.h, the name, the letters, what the microphone says, the music with the quiet farts, and the drawing of its textures, skies and screen film).
Those files are taken as they are; what belongs to the 3DO is in the files of this folder. Stops with an error if one of them is no longer there."""
import sys,os,shutil
dc=sys.argv[1]; out=sys.argv[2]+'/'; ps1=os.path.join(dc,'..','..','ps1','source')
for f,g in (('scenes.h',0),('models.py',0),('load.h',0),('logo.py',0),('letters.py',0),('jokes.h',0),('music.wav',0),('gen.py','ps1art.py')):
    shutil.copy(os.path.join(ps1,f),out+(g or f))
# pm3 copies the Dreamcast's own files of these names first; the whole-number ones take their place above. The rest of them is not used here
for f in ('models.h','colormap.h','font.h','music.adp'):
    if os.path.exists(out+f): os.remove(out+f)
