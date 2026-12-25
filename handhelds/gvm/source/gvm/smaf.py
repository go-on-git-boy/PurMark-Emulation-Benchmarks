#!/usr/bin/env python3
# smaf.py : the tune of ../common/music.h as four SMAF sounds (one for each scene, 10 seconds), written as songs.h
import struct
chords=[[0,3,7,10],[-4,0,3,8],[-2,2,5,10],[-5,-1,2,7]]
lead=[[12,-1,15,-1,19,-1,15,12,10,-1,12,-1,7,-1,-1,-1],[12,-1,15,-1,20,-1,19,15,12,-1,8,-1,10,-1,12,-1],[14,-1,17,-1,22,-1,17,14,12,-1,14,-1,10,-1,-1,-1],[11,-1,14,-1,19,-1,17,14,11,-1,14,-1,7,-1,11,-1]]
def var(v):
	o=[v&127]; v>>=7
	while v: o.insert(0,v&127|128); v>>=7
	return bytes(o)
def chunk(t,d): return t+struct.pack('>I',len(d))+d
def song(scene):
	ev=[]; k=scene*2; note=lambda t,ch,n,vel,gate: ev.append((t,1,bytes([0x90|ch,max(0,min(127,n)),vel])+var(gate)))
	for ch,prog,vol in ((0,89,80),(1,38,100),(2,80,80),(3,81,100)): ev.append((0,0,bytes([0xC0|ch,prog]))); ev.append((0,0,bytes([0xB0|ch,7,vol])))
	ev.append((0,0,bytes([0xB9,7,110])))
	for n in range(66): # a step of the tune is 9/60 s, the time base 10 ms
		t=n*15; bar=n//16%4; q=n%16; c=chords[bar]; left=990-t
		if q==0:
			for i in range(4): note(t,0,69+c[i]-12+k,60,min(238,left))
		note(t,1,69+c[0]-36+(12 if q&3==3 else 0)+k,100 if q&1==0 else 76,13); note(t,2,69+c[n&3]+(12 if q&4 else 0)+k,56,13)
		if lead[bar][q]>=0: note(t,3,69+lead[bar][q]+k,90,24)
		if q&3==0: note(t,9,36,120,6)
		if q&7==4: note(t,9,38,100,6)
		note(t,9,42,60 if q&1 else 84,4)
		if scene==2 and n%5==0: note(t,9,37,90,4)
		if scene==3 and n&7==0: note(t,9,49,100,40)
	ev.sort(key=lambda e:(e[0],e[1])); s=b''; at=0
	for t,_,d in ev: s+=var(t-at)+d; at=t
	s+=var(990-at)+b'\xff\x2f\x00'; status=bytes([1]*9+[3]+[1]*6)
	track=bytes([2,0,0x10,0x10])+status+chunk(b'Mtsq',s); body=chunk(b'CNTI',bytes([0,0,0,0,0]))+chunk(b'MTR\x05',track); data=b'MMMD'+struct.pack('>I',len(body)+2)+body
	crc=0xffff
	for b in data:
		crc^=b<<8
		for _ in range(8): crc=(crc<<1^0x1021 if crc&0x8000 else crc<<1)&0xffff
	return data+struct.pack('>H',crc^0xffff)
if __name__=='__main__':
	print('/* made by smaf.py: the tune of the four scenes */')
	S=[song(i) for i in range(4)]
	for i,s in enumerate(S): print('static const unsigned char song%d[%d]={%s};'%(i,len(s),','.join(map(str,s))))
	print('static const unsigned char* const songs[4]={song0,song1,song2,song3}; static const int songlen[4]={%s};'%','.join(str(len(s)) for s in S))
