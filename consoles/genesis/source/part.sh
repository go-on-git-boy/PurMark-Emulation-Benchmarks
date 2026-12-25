# part.sh NAME : draws only one scene's pictures, to look for mistakes quickly
cd "$(dirname "$0")"; python3 - $1 <<'P'
import re,sys
s=open('gen.py').read(); n=sys.argv[1]; k=s.index("exec(open('flight.py')"); exec(compile(s[:k]+f"exec(open('{n}.py').read()); {n}()\n",'part','exec'))
P
