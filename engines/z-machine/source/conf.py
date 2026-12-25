# conf.py : how much every machine has to do, and its check number
C={ # STEPS of the game in a scene (30 a second), PER = steps for one picture
 "z": dict(TXNAME="Z-MACHINE BENCHMARK",STEPS=315,PER=3,N_SHIP=40,N_FLAKE=60,N_CAR=16,N_TREE=60,N_MAN=48,N_CRYS=40,N_ROBOT=12,N_SPARK=80,EXP=0x0F0D2A0F),
 "glulx": dict(TXNAME="GLULX BENCHMARK",STEPS=315,PER=1,N_SHIP=80,N_FLAKE=100,N_CAR=24,N_TREE=80,N_MAN=90,N_CRYS=80,N_ROBOT=28,N_SPARK=100,N_COL=160,EXP=0x14A82513),
 "tads": dict(TXNAME="TADS BENCHMARK",STEPS=315,PER=3,N_SHIP=40,N_FLAKE=60,N_CAR=16,N_TREE=60,N_MAN=48,N_CRYS=40,N_ROBOT=12,N_SPARK=80,EXP=0x0F0D2A0F),
}
import re
def load(m,src="game.c",ref=0):
    import tables,cc
    T,D=tables.tables(); c=dict(C[m]); w=("ITSELF. TAKE THE TIME WITH A WATCH FROM THE","FIRST SCENE TO THE RESULTS.") if m=="z" else ("ITSELF AND MEASURES THE TIME OF EVERY SCENE.","THE LAST PAGE SHOWS THE RESULTS."); D.update(TX1=w[0],TX2=w[1]); x=c.pop("EXP"); D.update(c); D["EXP1"]=x>>16; D["EXP2"]=x&65535
    s=open(src).read(); drop=()
    if m=="glulx" and not ref: # its own pictures in place of those made of letters
        import pics; drop=("flight_draw","race_draw","crowd_draw","battle_draw","robot","sprite","put"); D.update(pics.names()); T={k:v for k,v in T.items() if k not in("CLOUD","HILL","SO","SP","GR","KR")}
        s=re.sub(r"/\*.*?\*/","",s,flags=re.S)
        for f in drop: s=re.sub(r"int %s\(.*?\n}\n"%f,"",s,flags=re.S)
        s+=open("glulx.c").read()
    if m=="tads" and not ref: s+=open("tads.c").read(); T["RGB"]=[0,0xd02020,0x20a030,0xe0c820,0x2040b0,0xb030b0,0x30c0c8,0xf0f0f0]
    p=cc.P(s,D,{**T,"TXS":[0]*4}); p.arr["TXS"]=[p.text(n) for n in ("FLIGHT","RACE","CROWD","BATTLE")]; return p
