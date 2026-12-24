# mkstart.py FOLDER : our own test start file and machine description for openMSX: an MSX turbo R with nothing in it but what the game asks for
# FOLDER/machines/own-turboR.xml, FOLDER/systemroms/own-turboR.rom . Calls: 0024 (choose slot, already done here), 0180 (change to the R800)
import sys,os
d=sys.argv[1]; [os.makedirs(d+"/"+x,exist_ok=True) for x in ("machines","systemroms")]
b=bytearray(b"\xFF"*0x4000)
def at(a,*x): b[a:a+len(x)]=bytes(x)
# 0000: di; is this the R800 (mulub a,b gives 6)? then back to the caller
at(0,0xF3,0x21,0,0,0x3E,2,0x06,3,0xED,0xC1,0x7D,0xFE,6,0xCA,0x40,0x01,0xC3,0,1)
at(0x24,0xC9); at(0x2D,3); at(0x38,0xFB,0xC9)
# 0100: im 1; the 8255 gives out the slots; sp = F380; slots: page 0 = 0, pages 1 and 2 = 1 (cartridge), page 3 = 3-0 (memory); FCC1.. = 0; ld hl,(4002); call it; wait
at(0x100,0xED,0x56,0x3E,0x82,0xD3,0xAB,0x3E,1,0xD3,0xFE,0x3D,0xD3,0xFF,0x3E,0xD4,0xD3,0xA8,0xAF,0x32,0xFF,0xFF,0x31,0x80,0xF3,0x32,0xC1,0xFC,0x32,0xC2,0xFC,0x32,0xC3,0xFC,0x32,0xC4,0xFC,0x2A,2,0x40,0xCD,0x38,1,0x18,0xFE)
at(0x138,0xE9)
# 0140 (R800): ld sp,(F400); ret
at(0x140,0xED,0x7B,0,0xF4,0xC9)
# 0180: ld (F400),sp; S1990 register 6 = 0: R800, memory in place of the ROM not needed: 40
at(0x180,0xED,0x73,0,0xF4,0x3E,6,0xD3,0xE4,0x3E,0x40,0xD3,0xE5,0,0,0x18,0xFE)
open(d+"/systemroms/own-turboR.rom","wb").write(bytes(b))
open(d+"/machines/own-turboR.xml","w").write('''<?xml version="1.0" ?>
<!DOCTYPE msxconfig SYSTEM 'msxconfig2.dtd'>
<msxconfig>
 <info><manufacturer>own</manufacturer><code>turboR</code><release_year>1990</release_year><description>turbo R for tests</description><type>MSXturboR</type></info>
 <MapperReadBackBits>5</MapperReadBackBits>
 <devices>
  <S1990 id="S1990"><io base="0xE4" num="2"/></S1990>
  <T9769 id="T9769"><subtype>C</subtype></T9769>
  <PPI id="ppi"><sound><volume>16000</volume></sound><io base="0xA8" num="4"/><keyboard_type>jp_jis</keyboard_type><has_keypad>true</has_keypad><key_ghosting_sgc_protected>false</key_ghosting_sgc_protected><code_kana_locks>true</code_kana_locks><graph_locks>false</graph_locks></PPI>
  <VDP id="VDP"><version>V9958</version><vram>128</vram><io base="0x98" num="4" type="O"/><io base="0x98" num="2" type="I"/></VDP>
  <PSG id="PSG"><keyboardlayout>JIS</keyboardlayout><mirrored_registers>false</mirrored_registers><sound><volume>21000</volume></sound><io base="0xA0" num="4" type="IO"/><ignorePortDirections>true</ignorePortDirections></PSG>
  <E6Timer id="Turbo-R timer"><io base="0xE6" num="2"/></E6Timer>
  <primary slot="0"><secondary slot="0"><ROM id="start"><rom><filename>own-turboR.rom</filename></rom><mem base="0x0000" size="0x4000"/></ROM></secondary></primary>
  <primary external="true" slot="1"/>
  <primary external="true" slot="2"/>
  <primary slot="3"><secondary slot="0"><MemoryMapper id="Main RAM"><size>256</size><mem base="0x0000" size="0x10000"/></MemoryMapper></secondary></primary>
 </devices>
</msxconfig>
'''.replace("<filename>own","<filename>"+os.path.abspath(d)+"/systemroms/own"))
