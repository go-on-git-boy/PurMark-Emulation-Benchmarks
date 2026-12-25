# own.py MACHINE FOLDER : makes the machine's game file from game.c, with the lines that only its result page has
import sys,conf,cc
m,b=sys.argv[1:]; p=conf.load(m)
if m=="z":
    T=["42 SECONDS FROM THE FIRST SCENE TO THIS PAGE","ARE FULL SPEED.","SPEED IN PER CENT = 4200 / SECONDS","(10 PICTURES A SECOND, 420 IN ALL)","THIS MACHINE HAS NO CLOCK, SO USE A WATCH.","THIS PLAYER CAN'T WAIT, SO IT RAN AS FAST AS","IT COULD. SHORTER TIME = FASTER PLAYER."]
    t=[p.text(x) for x in T]; o=[f"Constant T_{i+1} {v};" for i,v in enumerate(t)]+cc.Inform(p).o; open(b+"/game.inf","w").write("\n".join(o)+"\n")
if m=="glulx":
    T=["SCENE         FPS        SLOWEST PICTURE, MS","FULL SPEED SHOWS 29.9 OR 30.0 IN EVERY SCENE.","THE TIMES ARE REAL TIME.","THIS PLAYER HAS NO CLOCK. THE NUMBERS MEAN NOTHING."]
    t=[p.text(x) for x in T]; o=[f"Constant T_{i+1} {v};" for i,v in enumerate(t)]+["Constant STEPS_ %d;"%p.D["STEPS"]]+cc.Inform(p).o; open(b+"/game.inf","w").write("\n".join(o)+"\n")
if m=="tads":
    import t3,subprocess; subprocess.run([sys.executable,"mus.py",b],check=True); open(b+"/game.t3","wb").write(t3.T3(p,"start").image([(f"m{i}.ogg",open(f"{b}/m{i}.ogg","rb").read()) for i in (1,2,3,4)]))
