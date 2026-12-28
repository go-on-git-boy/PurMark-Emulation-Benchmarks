# gensub.py OUT : the small tables of the CD unit's program
import math,sys,os
P=[0,300,1087,1875,2662] # title and the four scenes, in sectors of the music track (75 a second)
open(sys.argv[1],'w').write("static const s16 SINE[1280]={"+",".join(str(round(16384*math.sin(i*math.pi/512))) for i in range(1280))+"};\n"
 +"#define MUSIC_AT 450\nstatic const u16 PART_AT[5]={"+",".join(map(str,P))+"};\n#define FART_BYTES %dUL\n#define FART_LOUD %s\n"%(os.path.getsize('fart.raw'),os.environ.get('FART_LOUD','60')))
