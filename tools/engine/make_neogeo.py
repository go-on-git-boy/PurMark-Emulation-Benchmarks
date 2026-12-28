"""make_neogeo.py : the part of make.py for the Neo Geo home console (AES). The same pictures, program and sound as on the Neo Geo CD (make_neocd.py, console_neocd.c);
only the start of the program differs and everything is read from the cartridge. A cartridge holds more sprite tiles than the CD console's memory."""
import os,re,shutil
import make_neocd as N
def main(L,limits,O,draft):
    N.SPRITES=L['rom']['tiles']; N.BASE=0x200000
    N.main(L,limits,O,draft); O=os.path.abspath(O)
    for n in os.listdir(O+'/src'):
        if re.fullmatch(r'(start|build|link)_neocd\..*',n): os.remove(O+'/src/'+n)
    for n in os.listdir(N.E):
        if re.fullmatch(r'(start|build|link|bios)_neogeo\..*',n): shutil.copy(N.E+'/'+n,O+'/src/'+n)
    open(O+'/build.sh','w').write(f'#!/bin/bash\n# build.sh [OUT.neo] : makes the game from src/ (with it our start files, aes.zip)\nset -e; O=$(realpath -m "${{1:-$(dirname "$0")/{L["file"]}}}"); cd "$(dirname "$0")/src"; bash build_neogeo.sh "$O"\n')
