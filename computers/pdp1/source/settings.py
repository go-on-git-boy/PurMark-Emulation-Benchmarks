# settings.py : steps of each scene (measured in MAME: 10.5 seconds each), the FPS that belong to them, the check number
STEPS=[81,87,68,60]; FPS=["8.0","8.6","6.9","5.9"]; TITLE=17; INTRO=25; EXPECT=0x5ACFA391
q='"'
TEXT="static const int STEPS[4]={%s};\n#define FPS %s\n#define TITLE %d\n#define INTRO %d\n#define EXPECT 0x%08XUL\n"%(",".join(map(str,STEPS)),",".join(q+f+q for f in FPS),TITLE,INTRO,EXPECT)
