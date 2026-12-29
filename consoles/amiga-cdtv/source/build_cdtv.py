# build_cdtv.py PROG ROM FILM OUT.cue : writes the disc (OUT.cue, OUT.iso: one data track with the program BENCH and from sector 100 the film with its music) and kick34005.A500, our own start ROM
import sys,os,subprocess,tempfile,shutil
prog,rom,film,cue=sys.argv[1:5]; cue=os.path.abspath(cue); out=os.path.splitext(cue)[0]; DATA=100 # sectors before the film; make_cdtv.py says the same
b=open(rom,'rb').read(); open(os.path.join(os.path.dirname(cue),'kick34005.A500'),'wb').write(b.ljust(262128,b'\0')+bytes([0,24,0,25,0,26,0,27,0,28,0,29,0,30,0,31]))
d=tempfile.mkdtemp(); shutil.copy(prog,d+'/BENCH')
for p in (d+'/BENCH',d): os.utime(p,(1798502400,)*2)
subprocess.run(["genisoimage","-quiet","-V","PURMARK","-sysid","CDTV","-appid","","-p","","-publisher","","-o",out+".iso",d],check=True,env={**os.environ,"SOURCE_DATE_EPOCH":"1798502400","TZ":"UTC"}); shutil.rmtree(d)
b=bytearray(open(out+".iso","rb").read())
for k in range(4): b[0x8000+813+k*17:0x8000+813+k*17+17]=(b"2026122900000000" if k<2 else b"0"*16)+b"\0"
b[0x8000+574:0x8000+702]=b" "*128; i=b.find(b'BENCH',0x8800); n=os.path.getsize(prog); at=int.from_bytes(b[i-33+6:i-33+10],'big'); assert at*2048+n<=DATA*2048,(at,n); b=bytes(b[:DATA*2048]).ljust(DATA*2048,b"\0")
f=open(film,'rb').read(); b+=f+bytes(150*2048); open(out+".iso","wb").write(b) # and two seconds of nothing
open(cue,"w").write('FILE "%s.iso" BINARY\n  TRACK 01 MODE1/2048\n    INDEX 01 00:00:00\n'%os.path.basename(out)); print('game: program',n//1024,'KB, disc',len(b)>>20,'MB')
