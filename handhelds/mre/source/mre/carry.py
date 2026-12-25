# carry.py game.s : VxpEmu throws away what the two commands "add with carry" and "subtract with carry" calculate, so each is written with a jump instead
import sys,re
o=[]; n=0
for l in open(sys.argv[1]):
    m=re.match(r'\s+(adc|sbc)s?\s+(r\d),\s*(r\d)(?:,\s*(r\d))?\s*(?:@.*)?$',l)
    if not m: assert not re.match(r'\s+(adc|sbc)',l),l; o.append(l); continue
    k,d,*r=m.groups(); a,b=(d,r[0]) if not r[1] else (r[0],r[1]); n+=1
    if a!=d: assert k=='adc' and b==d,l; a,b=b,a
    if k=='adc': t=f'bcc .Lk{n}\n adds {d},{d},{b}\n adds {d},{d},#1\n b .Lk{n}e\n.Lk{n}: adds {d},{d},{b}\n.Lk{n}e:\n'
    elif d==b: t=f'bcs .Lk{n}\n movs {d},#0\n mvns {d},{d}\n b .Lk{n}e\n.Lk{n}: movs {d},#0\n.Lk{n}e:\n'
    else: t=f'bcs .Lk{n}\n subs {d},{d},#1\n.Lk{n}: subs {d},{d},{b}\n'
    o.append(' '+t)
open(sys.argv[1],'w').write(''.join(o))
