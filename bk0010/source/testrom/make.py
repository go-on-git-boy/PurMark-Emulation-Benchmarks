# make.py DIR : MONIT10.ROM and FOCAL10.ROM, own ones (one endless loop and zeros), only good for starting a program in the emulator
import sys
open(sys.argv[1]+"/MONIT10.ROM","wb").write(b"\xff\x01"+bytes(8190)); open(sys.argv[1]+"/FOCAL10.ROM","wb").write(bytes(24576))
