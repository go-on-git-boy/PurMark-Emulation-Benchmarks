# cutmusic.py : cuts the recording into 16 KB pieces of 62 pictures: 262 bytes each, and behind them one byte a picture for the noise channel
m=open('music.bin','rb').read(); n=open('noise.bin','rb').read(); o=b''; F=62
for k in range(0,len(n),F):
    b=bytearray(m[k*262:(k+F)*262]); b+=bytes([0x9F,0xBF]*8192)[:0x3F80-len(b)]; q=n[k:k+F]+b'\xff'*F; c=bytearray(128)
    for i in range(F): c[F-i]=q[i]
    o+=b+c
assert len(o)==45*16384; open('music.pak','wb').write(o)
