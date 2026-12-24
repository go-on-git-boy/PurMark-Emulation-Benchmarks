# mkroms.py ROM OUT : the start files the emulator MAME wants: our own start ROM and files full of zeros
import sys,os
o=sys.argv[2]; os.makedirs(o,exist_ok=True); r=open(sys.argv[1],"rb").read()
for n,s in (("varom00.rom",524288),("varom08.rom",131072),("soundbios.rom",8192),("kbd.rom",4096),("vafont.rom",327680),("vadic.rom",524288),("ym2608_adpcm_rom.bin",8192)): open(o+"/"+n,"wb").write(bytes(s))
open(o+"/varom1.rom","wb").write(r)
