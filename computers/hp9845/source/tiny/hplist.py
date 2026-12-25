# hplist.py ROM : MAME takes plug-in ROMs for the HP-85 only from a list of its own kind. This writes such a list, with our ROM alone in it, beside the folder hp85_rom that holds the ROM
import sys,os,zlib,hashlib
p=os.path.abspath(sys.argv[1]); b=open(p,'rb').read(); d=os.path.dirname(os.path.dirname(os.path.dirname(p))); os.makedirs(d+'/hash',exist_ok=True)
open(d+'/hash/hp85_rom.xml','w').write('''<?xml version="1.0"?>
<!DOCTYPE softwarelist SYSTEM "softwarelist.dtd">
<softwarelist name="hp85_rom" description="HP-85 Benchmark">
<software name="hp85bench"><description>HP-85 Benchmark</description><year>2026</year><publisher>none</publisher>
<part name="rom" interface="hp80_rom"><feature name="sc" value="0xf0"/><dataarea name="rom" size="8192"><rom name="hp85bench.bin" size="8192" crc="%08x" sha1="%s"/></dataarea></part></software>
</softwarelist>
'''%(zlib.crc32(b),hashlib.sha1(b).hexdigest()))
