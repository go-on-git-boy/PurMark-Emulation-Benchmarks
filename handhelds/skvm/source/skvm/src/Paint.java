/* Paint.java : the drawing in colours. The logic counts in points of its own, 120 x 152; each is 2 x 2 points of the screen.
   The phone's own commands do the drawing (fillRect, drawImage), because its Java is slow */
import javax.microedition.lcdui.*;

class Paint extends Data {
	static final int S=2,DARK=0x182030; static Image off; static Graphics g; static Image[] things,fields=new Image[16]; static Image hills,slabs,letters; static int tick;
	static final int[] cells=new int[256],was=new int[NB]; static Show show; static Sound sound;
	static void box(int c,int x,int y,int w,int h) { g.setColor(c); g.fillRect(x,y,w,h); }
	static int mixed(int a,int b,int t,int n) { int c=0; for (int s=0;s<24;s+=8) { int p=a>>s&255,q=b>>s&255; c|=p+(q-p)*t/n<<s; } return c; }

	/* ---- made before the run: letters, pictures, the fields in 8 places and both ways round, the hills, the floor ---- */
	static Image load(String n) { try { return Image.createImage("/"+n+".png"); } catch (java.io.IOException e) { throw new RuntimeException(n); } }
	static void prepare() { off=Image.createImage(W*S,H*S); things=new Image[PICTURES]; for (int i=0;i<PICTURES;i++) things[i]=load("p"+i); letters=load("letters");
		for (int i=0;i<16;i++) { fields[i]=Image.createImage(W*S,GROUND*S); g=fields[i].getGraphics(); for (int d=0;d<GROUND;d++) { int a=mixed(0x58a048,0x388838,d,GROUND),b=mixed(0x88c060,0x68b048,d,GROUND); if (i>=8) { int t=a; a=b; b=t; } box(a,0,d*S,W*S,S); int per=(d+3)*W*S/70; if (per<8) continue; for (int x=W*S/2-(i&7)*per/8-(W*S/2/per+1)*per;x<W*S;x+=per) box(b,x,d*S,per/2,S); } }
		hills=load("hills"); slabs=Image.createImage(W*S,(H+32)*S); g=slabs.getGraphics(); for (int y=0;y<H+32;y+=32) for (int x=0;x<W+32;x+=32) { int o=(y>>5&1)*16; box((x+y>>5&1)==0?0xc8b890:0xd8c8a0,(x-o)*S,y*S,64,64); box(0xa89878,(x-o)*S,y*S,64,2); box(0xa89878,(x-o)*S,y*S,2,64); box(0xe8dcb8,(x-o)*S+2,y*S+2,62,2); }
		g=off.getGraphics(); }
	/* ---- what the logic asks for ---- */
	static void text_(int x,int y,int n,int p) { word(x*8,y,n,p); }
	static void word(int x,int y,int n,int p) { for (int i=0;i<n;i++) { char c=TEXT.charAt(p+i); letter(x+i*4,y,c==' '?-1:c=='.'?37:c=='-'?38:c<'A'?c-'0':c-'A'+10); } }
	static void letter(int x,int y,int k) { if (k<0) return; g.setClip(x*S,y*S,8,10); g.drawImage(letters,x*S-8*k,y*S,Graphics.LEFT|Graphics.TOP); g.setClip(0,0,W*S,H*S); }
	static void hexa_(int x,int y,int v) { letter(x*8,y,v>>4); letter(x*8+4,y,v&15); }
	static void fill_(int y,int n,int v) { box(DARK,0,y*S,W*S,n*S); }
	static void page_() { fill_(0,H,0); }
	static void name_() { box(DARK,0,(H-8)*S,W*S,8*S); word(2,H-6,6,PARTP[part_]); box(0x405070,(W-52)*S,(H-5)*S,48*S,3*S); if (gone_>0) box(0xffd040,(W-52)*S,(H-5)*S,8*gone_*S,3*S); }
	static void spr_(int x,int y,int p) { if (p<NSMALL) g.drawImage(things[p],(x-40)*S,(y-47)*S,Graphics.LEFT|Graphics.TOP); else g.drawImage(things[p],(x-48)*S,(y-63)*S,Graphics.LEFT|Graphics.TOP); }
	static void sky() { int n=(HZ+7)/8; for (int i=0;i<n;i++) box(mixed(0x3878d8,0xb8e0f8,i,n-1),0,i*8*S,W*S,8*S); int x=-(hx_&31)*8*S; g.drawImage(hills,x,(HZ-HILL)*S,Graphics.LEFT|Graphics.TOP); if (x+512<W*S) g.drawImage(hills,x+512,(HZ-HILL)*S,Graphics.LEFT|Graphics.TOP); }
	static void land_() { sky(); int ph=cam_>>1&7,d=0; while (d<GROUND) { int f=FAR[d]+pos_&8,e=d+1; while (e<GROUND&&(FAR[e]+pos_&8)==f) e++; g.setClip(0,(HZ+d)*S,W*S,(e-d)*S); g.drawImage(fields[f==0?ph:ph+8],0,HZ*S,Graphics.LEFT|Graphics.TOP); d=e; } g.setClip(0,0,W*S,H*S); }
	static void road__() { sky(); int d=0; while (d<GROUND) { int f=FAR[d]+pos_&8,e=d+1; while (e<GROUND&&(FAR[e]+pos_&8)==f) e++; box(f==0?0x58a048:0x70b850,0,(HZ+d)*S,W*S,(e-d)*S); int way=f==0?0x606470:0x686c78,edge=f==0?0xf0f0f0:0xd03828; for (;d<e;d++) { int m=(mid_[d]-32)*S,w=WIDE[d]*S,s=1+w/12,y=(HZ+d)*S; box(edge,m-w-s,y,2*(w+s),S); box(way,m-w,y,2*w,S); if (f!=0) box(0xf0f0f0,m-s/2,y,s,S); } } }
	static void floor__() { g.drawImage(slabs,0,-(pos_&31)*S,Graphics.LEFT|Graphics.TOP); }
	static void maze__() { for (int i=0;i<5;i++) box(mixed(0x203050,0x101828,i,4),0,i*MID/5*S,W*S,16*S); for (int i=0;i<5;i++) { box(mixed(0x302820,0x786850,i,4),0,(MID+i*MID/5)*S,W*S,16*S); }
		for (int c=0;c<NR;) { int h=hh_[c],w=how_[c],e=c+1; while (e<NR&&hh_[e]==h&&how_[e]==w) e++; int k=mixed(w==0?0x302830:0x282430,w==0?0xe09060:0xa86850,h,MID),x=c*4*S,n=(e-c)*4*S; box(k,x,(MID-h)*S,n,2*h*S); box(DARK,x,(MID-h)*S,n,S); box(DARK,x,(MID+h-1)*S,n,S); if (h>16) { box(mixed(k,DARK,1,3),x,(MID-h/2)*S,n,2); box(mixed(k,DARK,1,3),x,MID*S,n,2); box(mixed(k,DARK,1,3),x,(MID+h/2)*S,n,2); } c=e; } }
	/* a copy of the maze that also knows where the robots stand */
	static void marks_() { if (step_==0) for (int i=0;i<256;i++) cells[i]=MAZE[i]; else for (int i=0;i<NB;i++) cells[was[i]]=MAZE[was[i]]; for (int i=0;i<NB;i++) { was[i]=rob_[i]; cells[was[i]]=2; } }
	static void ray_() { int a=gh_<<8|gl_,b=ih_<<8|il_,da=dh_<<8|dl_,db=eh_<<8|el_,m,n=0; for (;;) { a=a+da&65535; b=b+db&65535; m=b>>8&0xf0|a>>12; if (cells[m]!=0) { if (cells[m]==1) break; for (int i=0;i<NB;i++) if (rob_[i]==m&&seen_[i]==255) { seen_[i]=n; at_c_[i]=c_; } } if (++n>=DEEP) break; } n_=n; gh_=a>>8; o_=a-da>>8&0xf0; }
	static void clear_() { } static void ready_() { }
	static void flip_() { show.show(); }

	/* ---- the clock: 32 beats a second, from the phone's own clock ---- */
	static long began,seen;
	static void start_() { began=System.currentTimeMillis(); seen=0; tick=0; sc_=0; if (sound!=null) sound.play(part_); }
	static int ticks_() { long n=(System.currentTimeMillis()-began)*32/1000; tick+=(int)(n-seen); seen=n; if (tick>255) tick=255; return tick; }
	static void tick0_() { tick=0; }
	static void halt_() { long t=began+((seen+1)*1000+31)/32-System.currentTimeMillis(); if (t>0) try { Thread.sleep(t); } catch (InterruptedException e) { } }
	static void tone_(int v) { }
	static void quiet_() { if (sound!=null) sound.stop(); }
}
