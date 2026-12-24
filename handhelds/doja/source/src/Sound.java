/* Sound.java : the tune of every scene, worked out before the run and given to the phone as an MFi melody: notes for the phone's own sound chip, 60 parts a second */
import com.nttdocomo.ui.AudioPresenter;
import com.nttdocomo.ui.MediaManager;
import com.nttdocomo.ui.MediaSound;

final class Sound {
	static final int W_PAD=0,W_BASS=1,W_LEAD=2,W_KICK=3,W_SNARE=4,W_HAT=5,W_BOOM=6; static final MediaSound[] song=new MediaSound[4]; static AudioPresenter player;
	static int fsin(int a) { return Sim.fsin(a); }
	static final int[][] chords={{0,3,7,10},{-4,0,3,8},{-2,2,5,10},{-5,-1,2,7}},lead={{12,-1,15,-1,19,-1,15,12,10,-1,12,-1,7,-1,-1,-1},{12,-1,15,-1,20,-1,19,15,12,-1,8,-1,10,-1,12,-1},{14,-1,17,-1,22,-1,17,14,12,-1,14,-1,10,-1,-1,-1},{11,-1,14,-1,19,-1,17,14,11,-1,14,-1,7,-1,11,-1}};
	static void tune(int sc,int t) { if (t%9!=0) { if (sc==1&&t%3==0) play(12,W_BASS,-24*16+110+(fsin(t*110)>>7),26); return; } int n=t/9,bar=(n>>4)&3,q=n&15,k=sc*2; int[] c=chords[bar];
		if (q==0) for (int i=0;i<4;i++) play(i,W_PAD,(c[i]-12+k)*16+(i&1)*2,24); play(4,W_BASS,(c[0]-36+((q&3)==3?12:0)+k)*16,(q&1)!=0?30:44); play(5+(n&1),W_LEAD,(c[n&3]+((q&4)!=0?12:0)+k)*16,16);
		if (lead[bar][q]>=0) play(7+((n>>1)&1),W_LEAD,(lead[bar][q]+k)*16,30); if ((q&3)==0) play(9,W_KICK,0,80); if ((q&7)==4) play(10,W_SNARE,0,56); play(11,W_HAT,0,(q&1)!=0?14:24);
		if (sc==0&&(q&7)==0) play(12,W_PAD,(-20+(fsin(t*50+16384)*3/4>>9))*16,22); if (sc==2&&n%5==0) play(13,W_SNARE,16*((n*7)%9-14),40); if (sc==3&&(n&7)==0) play(13,W_BOOM,-64,90); }
	/* four rows of the file with four voices each; the tenth voice (row 2, voice 1) is the drums */
	static final byte[][] row=new byte[4][]; static final int[] at=new int[4],last=new int[4]; static int now;
	static void put(int r,int v) { row[r][at[r]++]=(byte)v; }
	static void wait_(int r) { int d=now-last[r]; last[r]=now; while (d>200) { put(r,200); put(r,255); put(r,0xDE); put(r,0); d-=200; } put(r,d); }
	static void event(int r,int id,int v) { wait_(r); put(r,255); put(r,id); put(r,v); }
	static void note(int ch,int key,int gate,int loud) { int o=0; key+=KEY0; while (key<0) { key+=12; o--; } while (key>62) { key-=12; o++; } if (o<-2) o=-2; int r=ch>>2; wait_(r); put(r,(ch&3)<<6|key); put(r,gate); put(r,(loud>63?63:loud)<<2|(o&3)); }
	static final int KEY0=48;
	static void play(int v,int w,int tone,int loud) { int k=(tone+8+16*64)/16-64; if (w<3) note(v<9?v:v==12?10:11,k,w==W_PAD?140:w==W_BASS?9:16,loud*3/2); else note(9,w==W_KICK?DRUM:w==W_SNARE?DRUM+2:w==W_HAT?DRUM+6:DRUM+13,8,loud*3/4); }
	static final int DRUM=15-KEY0;
	static void be(byte[] b,int at,int v,int n) { while (n-->0) { b[at+n]=(byte)v; v>>=8; } }
	static byte[] melody(int sc) { for (int r=0;r<4;r++) { row[r]=new byte[6000]; at[r]=last[r]=0; } now=0; event(0,0xC3,75); event(0,0xB0,100); for (int ch=0;ch<12;ch++) if (ch!=9) { event(ch>>2,0xE1,(ch&3)<<6|2); event(ch>>2,0xE0,(ch&3)<<6|(ch<4?48:ch==4||ch==10?33:ch<7?11:17)); event(ch>>2,0xE2,(ch&3)<<6|(ch<4?40:56)); }
		for (now=0;now<Run.STEPS;now++) tune(sc,now); now=Run.STEPS; for (int r=0;r<4;r++) event(r,0xDF,0);
		int n=31; for (int r=0;r<4;r++) n+=8+at[r]; byte[] b=new byte[n]; be(b,0,0x6D656C6F,4); be(b,4,n-8,4); be(b,8,21,2); be(b,10,0x0201,2); b[12]=4; /* the head: a melody of four rows, form 4, notes with loudness */
		be(b,13,0x76657273,4); be(b,17,4,2); be(b,19,0x30343030,4); be(b,23,0x6E6F7465,4); be(b,27,2,2); be(b,29,1,2); int p=31; for (int r=0;r<4;r++) { be(b,p,0x74726163,4); be(b,p+4,at[r],4); System.arraycopy(row[r],0,b,p+8,at[r]); p+=8+at[r]; } return b; }
	static void make() { try { player=AudioPresenter.getAudioPresenter(); for (int i=0;i<4;i++) { song[i]=MediaManager.getSound(melody(i)); song[i].use(); } } catch (Throwable e) { player=null; } } /* a phone without sound plays on in silence */
	static void start(int sc) { if (player!=null) try { player.setSound(song[sc]); player.play(); } catch (Throwable e) { } }
	static void stop() { if (player!=null) try { player.stop(); } catch (Throwable e) { } }
}
