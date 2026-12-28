"""words.py : NOWORDS=1 leaves the small words of the title page out, so that a small console can write them in its own letters"""
h=open('build/show.h').read(); a='static void middle(float y,float s,u32 c,const char* t) { '; assert a in h and 'text(24,452' in h
h=h.replace(a,'static int NOWORDS; '+a+'if (NOWORDS) return; ').replace('text(24,452','if (!NOWORDS) text(24,452'); open('build/show.h','w').write(h)
s=open('host.c').read(); s=s.replace('env_(CT);','env_(CT); env_(NOWORDS);'); assert 'env_(NOWORDS)' in s; open('host.c','w').write(s)
