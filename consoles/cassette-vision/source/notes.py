# the riff: 32 notes of the Dreamcast version's song, a third of a second each
RIFF=[4,4,4,15,16,9,9,8,8,7,7,7,11,8,13,13,7,13,13,11,8,8,7,7,6,6,13,11,7,7,15,11]
NOTE=[round(15734/(55*2**((n+12)/12)))+1 for n in RIFF]
assert max(NOTE)<128
