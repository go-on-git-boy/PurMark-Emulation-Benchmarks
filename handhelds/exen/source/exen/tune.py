# tune.py : the tune of the games for a phone that plays one note at a time: pairs of note and length. A step lasts 0.15 seconds: the melody for 0.09, an accompanying note for 0.06
chords=[[0,3,7,10],[-4,0,3,8],[-2,2,5,10],[-5,-1,2,7]]
lead=[[12,-1,15,-1,19,-1,15,12,10,-1,12,-1,7,-1,-1,-1],[12,-1,15,-1,20,-1,19,15,12,-1,8,-1,10,-1,12,-1],[14,-1,17,-1,22,-1,17,14,12,-1,14,-1,10,-1,-1,-1],[11,-1,14,-1,19,-1,17,14,11,-1,14,-1,7,-1,11,-1]]
L90,L60=10,11
def song(scene):
    o=b''; k=69+scene*2-12; hold=12
    for n in range(66):
        bar=n//16%4; q=n%16; c=chords[bar]; hold=lead[bar][q] if lead[bar][q]>=0 else hold
        o+=bytes([k+(c[0]-12 if q%4==0 and lead[bar][q]<0 else hold),L90,k+(c[0]-12 if q%4==0 else c[n&3]),L60])
    return o+bytes(4)
