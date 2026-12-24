# pack.py MAIN SOUND WAVE OUTDIR : the files for the emulator Supermodel, under a name of our own
import sys,zipfile
m=open(sys.argv[1],"rb").read(); s=bytearray(open(sys.argv[2],"rb").read()); w=open(sys.argv[3],"rb").read(); out=sys.argv[4]
m=(bytes(0x100)+m); assert len(m)<=1<<20; main=bytes(7<<20)+m.ljust(1<<20,b"\xff")
head=open("rom68.bin","rb").read().ljust(0x40,b"\0"); assert len(head)==0x40 and len(s)<=0x1800; snd=(head+bytes(s).ljust(0x2000,b"\0")+w); assert len(snd)<=0x20040; snd=snd.ljust(1<<19,b"\0")
with zipfile.ZipFile(f"{out}/model3bench.zip","w",zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for n,d in (("main.bin",main),("sound.bin",snd),("empty.bin",bytes(1<<16))): i=zipfile.ZipInfo(n,(2026,12,24,0,0,0)); i.compress_type=zipfile.ZIP_DEFLATED; i.external_attr=0o644<<16; z.writestr(i,d)
f=lambda r,n,o='0',more='': f'      <region name="{r}" stride="1" chunk_size="1"{more}><file offset="{o}" name="{n}" /></region>\n'
open(f"{out}/model3bench.xml","w").write('''<!-- tells Supermodel about our benchmark; use it with -game-xml-file=model3bench.xml -->
<games>
  <game name="model3bench">
    <identity><title>Model 3 Benchmark</title><version>1</version><manufacturer>own work, not a Sega product</manufacturer><year>2026</year></identity>
    <hardware><platform>Sega Model 3</platform><stepping>2.1</stepping><inputs><input type="common" /></inputs></hardware>
    <roms>
'''+f("crom","main.bin")+f("banked_crom","empty.bin")+f("vrom","empty.bin")+f("sound_program","sound.bin")+f("sound_samples","empty.bin")+'''    </roms>
  </game>
</games>
''')
