/* Run.java : the course of a run, its pages, the letters and the sound, from ../common/run.h and ../common/music.h */
import java.io.ByteArrayInputStream;
import javax.microedition.media.Manager;
import javax.microedition.media.Player;

final class Run extends Draw {
	static final String NAME="JAVA PHONE BENCHMARK",VERSION="VERSION 1",FULL="60.0 60.0 60.0 60.0"; static final int EXPECT=0xDD029536;
	static final String[] names={"FLIGHT","RACE","CROWD","BATTLE"}; static final int[] drawn=new int[4],lowest=new int[4];
	static final int STEPS=600,CATCHUP=4,PAUSE=28,WHITE=0xffffff,YELLOW=0xf8d830,GRAY=0x9098a0,GREEN=0x80e080,PAPER=0x121824,LINE=18;
	static long began; static int ticks() { return (int)((System.currentTimeMillis()-began)*60/1000); }
	static void rest(int until) { while (ticks()<until) { try { Thread.sleep(2); } catch (InterruptedException e) { } } }

	/* ---- letters: 7 points apart, 12 high ---- */
	static void text(int x,int y,int size,String s,int c) { for (int n=0;n<s.length();n++,x+=7*size) { int g=(s.charAt(n)-32)*12; for (int j=0;j<12;j++) { int b=Font.ROWS.charAt(g+j)-48; for (int i=0;i<6;i++) if ((b>>i&1)!=0) for (int k=0;k<size;k++) for (int l=0;l<size;l++) { int px=x+i*size+l,py=y+j*size+k; if (px>=0&&px<W&&py>=0&&py<H) picture[py*W+px]=c; } } } }
	static void centre(int y,int size,String s,int c) { text((W-s.length()*7*size+size)/2,y,size,s,c); }
	static void shadowed(int x,int y,int size,String s,int c) { text(x+size,y+size,size,s,0x101020); text(x,y,size,s,c); }
	static void paper() { for (int i=0;i<W*H;i++) picture[i]=PAPER; }
	static String right(String s,int n) { while (s.length()<n) s=" "+s; return s; }
	static String tenth(int v,int n) { return right(v/10+"."+v%10,n); }
	static String hex(int v) { String s=""; for (int i=28;i>=0;i-=4) s+="0123456789ABCDEF".charAt(v>>>i&15); return s; }
	static void title(Screen to) { paper(); centre(70,2,"JAVA PHONE",WHITE); centre(98,2,"BENCHMARK",WHITE); centre(130,1,VERSION,GRAY); centre(166,1,"FOUR SCENES, 46 SECONDS.",WHITE); centre(184,1,"IT PLAYS BY ITSELF AND",WHITE); centre(202,1,"ENDS ON THE RESULT PAGE.",WHITE); centre(230,1,"REAL FPS: PICTURES IN ONE",YELLOW); centre(248,1,"SECOND OF REAL TIME.",YELLOW); to.show(picture); }
	static void results(Screen to,int tk) { paper(); int x=12,y=14; centre(y,2,"JAVA PHONE",WHITE); y+=26; centre(y,2,"BENCHMARK",WHITE); y+=28; centre(y,1,VERSION,GRAY); y+=26; text(x,y,1,"SCENE     REAL FPS   LOWEST",GRAY); y+=LINE;
		for (int i=0;i<4;i++) { text(x,y,1,names[i],WHITE); text(x+7*12,y,1,tenth(drawn[i],5),YELLOW); text(x+7*23,y,1,right(""+lowest[i],3),WHITE); y+=LINE; }
		text(x,y,1,"FULL    "+FULL,GRAY); y+=LINE+8; int sec=(tk*1000+3000)/6000; text(x,y,1,"THE RUN TOOK",WHITE); text(x+7*12,y,1,tenth(sec,6),YELLOW); text(x+7*19,y,1,"SECONDS.",WHITE); y+=LINE; text(x,y,1,"FULL SPEED TAKES 42 SECONDS.",WHITE); y+=LINE+8;
		text(x,y,1,"SAME RUN CHECK",WHITE); text(x+7*15,y,1,hex(check),YELLOW); y+=LINE; if (check==EXPECT) text(x,y,1,"IS RIGHT.",GREEN); else text(x,y,1,"IS WRONG. RIGHT: "+hex(EXPECT),YELLOW); y+=LINE+6; text(x,y,1,"FINISHED. THIS PAGE STAYS.",GRAY); to.show(picture); }

	/* ---- sound: the tune of every scene is worked out before the run and given to the phone as a WAV file, 11025 points a second ---- */
	static final int FS=11025,VOICES=14,W_PAD=0,W_BASS=1,W_LEAD=2,W_KICK=3,W_SNARE=4,W_HAT=5,W_BOOM=6; static final byte[][] wave=new byte[7][]; static final Player[] player=new Player[4];
	static final int[] vw=new int[VOICES],vat=new int[VOICES],vadd=new int[VOICES],vl=new int[VOICES],half12=new int[12],cent=new int[16];
	static void waves() { for (int k=0;k<3;k++) { wave[k]=new byte[64]; for (int i=0;i<64;i++) { int a=i*1024; wave[k][i]=(byte)(k==0?(fsin(a)*5+fsin(a*2)*3+fsin(a*3)*2+fsin(a*5))*10>>12:k==1?(fsin(a)*6+fsin(a*2)*4-fsin(a*4)*2)*9>>12:(fsin(a)*8+fsin(a*3)*3+fsin(a*5)*2+fsin(a*7))*8>>12); } }
		int[] len={4096,2048,2048,6144}; int r=5; for (int k=0;k<4;k++) { byte[] p=wave[3+k]=new byte[len[k]]; int ph=0,lp=0; for (int i=0;i<len[k];i++) { int e=(len[k]-i)*4096/len[k]; e=e*e>>12; r=r*1103515245+12345; int n=((r>>>16)&8191)-4096,v; if (k==0) { ph+=220+(e*e>>12)/3; v=fsin(ph); } else if (k==1) { ph+=1000; v=n*3/4+fsin(ph)/3; } else if (k==2) { v=n-lp; lp=n; v/=2; } else { lp+=(n-lp)/6; ph+=90+e/40; v=lp*2+fsin(ph)/3; } v=(v*e>>12)*110>>12; p[i]=(byte)(v>127?127:v<-127?-127:v); } }
		half12[0]=65536; for (int i=1;i<12;i++) half12[i]=(int)((long)half12[i-1]*69433>>16); cent[0]=65536; for (int i=1;i<16;i++) cent[i]=(int)((long)cent[i-1]*65773>>16); }
	static int pitch(int t) { int o=0; while (t<0) { t+=192; o--; } while (t>=192) { t-=192; o++; } int f=(int)((long)half12[t>>4]*cent[t&15]>>16); return o<0?f>>-o:f<<o; }
	static void play(int v,int w,int tone,int loud) { int p=pitch(tone); vadd[v]=w<3?(int)((long)p*(440*64)/FS):(int)((long)p*16384/FS); vl[v]=loud; if (!(w<3&&vw[v]==w)) { vat[v]=0; vw[v]=w; } }
	static final int[][] chords={{0,3,7,10},{-4,0,3,8},{-2,2,5,10},{-5,-1,2,7}},lead={{12,-1,15,-1,19,-1,15,12,10,-1,12,-1,7,-1,-1,-1},{12,-1,15,-1,20,-1,19,15,12,-1,8,-1,10,-1,12,-1},{14,-1,17,-1,22,-1,17,14,12,-1,14,-1,10,-1,-1,-1},{11,-1,14,-1,19,-1,17,14,11,-1,14,-1,7,-1,11,-1}};
	static void tune(int sc,int t) { if (t%9!=0) { if (sc==1&&t%3==0) play(12,W_BASS,-24*16+110+(fsin(t*110)>>7),26); return; } int n=t/9,bar=(n>>4)&3,q=n&15,k=sc*2; int[] c=chords[bar];
		if (q==0) for (int i=0;i<4;i++) play(i,W_PAD,(c[i]-12+k)*16+(i&1)*2,24); play(4,W_BASS,(c[0]-36+((q&3)==3?12:0)+k)*16,(q&1)!=0?30:44); play(5+(n&1),W_LEAD,(c[n&3]+((q&4)!=0?12:0)+k)*16,16);
		if (lead[bar][q]>=0) play(7+((n>>1)&1),W_LEAD,(lead[bar][q]+k)*16,30); if ((q&3)==0) play(9,W_KICK,0,80); if ((q&7)==4) play(10,W_SNARE,0,56); play(11,W_HAT,0,(q&1)!=0?14:24);
		if (sc==0&&(q&7)==0) play(12,W_PAD,(-20+(fsin(t*50+16384)*3/4>>9))*16,22); if (sc==2&&n%5==0) play(13,W_SNARE,16*((n*7)%9-14),40); if (sc==3&&(n&7)==0) play(13,W_BOOM,-64,90); }
	static void le(byte[] b,int at,int v,int n) { for (int i=0;i<n;i++) b[at+i]=(byte)(v>>(i*8)); }
	static byte[] song(int sc) { int n=FS*STEPS/60; byte[] b=new byte[44+n*2]; String h="RIFF    WAVEfmt "; for (int i=0;i<16;i++) b[i]=(byte)h.charAt(i); le(b,4,36+n*2,4); le(b,16,16,4); le(b,20,1,2); le(b,22,1,2); le(b,24,FS,4); le(b,28,FS*2,4); le(b,32,2,2); le(b,34,16,2); h="data"; for (int i=0;i<4;i++) b[36+i]=(byte)h.charAt(i); le(b,40,n*2,4);
		for (int v=0;v<VOICES;v++) vw[v]=-1; int at=0; int[] m=new int[FS/60+2]; for (int t=0;t<STEPS;t++) { tune(sc,t); int e=(int)((long)FS*(t+1)/60),k=e-at; for (int i=0;i<k;i++) m[i]=0; for (int v=0;v<VOICES;v++) { if (vw[v]<0) continue; byte[] w=wave[vw[v]]; int a=vat[v],d=vadd[v],l=vl[v]; if (vw[v]<3) for (int i=0;i<k;i++) { m[i]+=w[a>>16&63]*l; a+=d; } else { int end=w.length<<16; for (int i=0;i<k;i++) { if (a>=end) { vw[v]=-1; break; } m[i]+=w[a>>16]*l; a+=d; } } vat[v]=a; }
			for (int i=0;i<k;i++) { int s=m[i]*3>>2; s=s>32767?32767:s<-32768?-32768:s; int left=n-1-at-i; if (left<400) s=s*left/400; b[44+(at+i)*2]=(byte)s; b[45+(at+i)*2]=(byte)(s>>8); } at=e; } return b; }
	static void sounds() { waves(); for (int i=0;i<4;i++) try { player[i]=Manager.createPlayer(new ByteArrayInputStream(song(i)),"audio/x-wav"); player[i].prefetch(); } catch (Throwable e) { player[i]=null; } } /* a phone without sound plays on in silence */

	/* ---- the run ---- */
	static void scene(Screen to,int sc) { int t0=ticks(); begin(sc); rest(t0+PAUSE); if (player[sc]!=null) try { player[sc].start(); } catch (Throwable e) { } int t1=ticks(),last=t1,n=0,sec=0,low=999,from=0,done=0,secfrom=t1; while (done<STEPS) { int now=ticks(),k=now-last; last=now; if (k<1) k=1; if (k>CATCHUP) k=CATCHUP; while (k-->0&&done<STEPS) { tick(); done++; }
			draw(); shadowed(8,290,2,names[sc],WHITE); shadowed(192,300,1,(sc+1)+" OF 4",YELLOW); to.show(picture); rest(last+1); n++; sec++; if (done-from>=60) { int t=ticks(),f=sec*60/(t-secfrom>0?t-secfrom:1); if (f<low) low=f; sec=0; from=done; secfrom=t; } }
		int t2=ticks(); drawn[sc]=n*600/(t2-t1>0?t2-t1:1); if (drawn[sc]>600) drawn[sc]=600; lowest[sc]=low>60?60:low; if (player[sc]!=null) try { player[sc].stop(); } catch (Throwable e) { } rest(t1+602); }
	static void whole(Screen to) { began=System.currentTimeMillis(); title(to); sines(); models(); world(); forest(); ready(); sounds(); rest(240); int a=ticks(); for (int i=0;i<4;i++) scene(to,i); results(to,ticks()-a); for (;;) { rest(ticks()+15); to.show(picture); } }
}
