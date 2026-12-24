/* Run.java : the course of a run, its pages, the letters and the sound, from ../common/run.h and ../common/music.h */
final class Run extends Draw {
	static final String NAME="DOJA PHONE BENCHMARK",VERSION="VERSION 1",FULL="60.0 60.0 60.0 60.0"; static final int EXPECT=0xDD029536;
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
	static void title(Screen to) { paper(); centre(70,2,"DOJA PHONE",WHITE); centre(98,2,"BENCHMARK",WHITE); centre(130,1,VERSION,GRAY); centre(166,1,"FOUR SCENES, 46 SECONDS.",WHITE); centre(184,1,"IT PLAYS BY ITSELF AND",WHITE); centre(202,1,"ENDS ON THE RESULT PAGE.",WHITE); centre(230,1,"REAL FPS: PICTURES IN ONE",YELLOW); centre(248,1,"SECOND OF REAL TIME.",YELLOW); to.show(picture); }
	static void results(Screen to,int tk) { paper(); int x=12,y=14; centre(y,2,"DOJA PHONE",WHITE); y+=26; centre(y,2,"BENCHMARK",WHITE); y+=28; centre(y,1,VERSION,GRAY); y+=26; text(x,y,1,"SCENE     REAL FPS   LOWEST",GRAY); y+=LINE;
		for (int i=0;i<4;i++) { text(x,y,1,names[i],WHITE); text(x+7*12,y,1,tenth(drawn[i],5),YELLOW); text(x+7*23,y,1,right(""+lowest[i],3),WHITE); y+=LINE; }
		text(x,y,1,"FULL    "+FULL,GRAY); y+=LINE+8; int sec=(tk*1000+3000)/6000; text(x,y,1,"THE RUN TOOK",WHITE); text(x+7*12,y,1,tenth(sec,6),YELLOW); text(x+7*19,y,1,"SECONDS.",WHITE); y+=LINE; text(x,y,1,"FULL SPEED TAKES 42 SECONDS.",WHITE); y+=LINE+8;
		text(x,y,1,"SAME RUN CHECK",WHITE); text(x+7*15,y,1,hex(check),YELLOW); y+=LINE; if (check==EXPECT) text(x,y,1,"IS RIGHT.",GREEN); else text(x,y,1,"IS WRONG. RIGHT: "+hex(EXPECT),YELLOW); y+=LINE+6; text(x,y,1,"FINISHED. THIS PAGE STAYS.",GRAY); to.show(picture); }

	/* ---- the run ---- */
	static void scene(Screen to,int sc) { int t0=ticks(); begin(sc); rest(t0+PAUSE); Sound.start(sc); int t1=ticks(),last=t1,n=0,sec=0,low=999,from=0,done=0,secfrom=t1; while (done<STEPS) { int now=ticks(),k=now-last; last=now; if (k<1) k=1; if (k>CATCHUP) k=CATCHUP; while (k-->0&&done<STEPS) { tick(); done++; }
			draw(); shadowed(8,290,2,names[sc],WHITE); shadowed(192,300,1,(sc+1)+" OF 4",YELLOW); to.show(picture); rest(last+1); n++; sec++; if (done-from>=60) { int t=ticks(),f=sec*60/(t-secfrom>0?t-secfrom:1); if (f<low) low=f; sec=0; from=done; secfrom=t; } }
		int t2=ticks(); drawn[sc]=n*600/(t2-t1>0?t2-t1:1); if (drawn[sc]>600) drawn[sc]=600; lowest[sc]=low>60?60:low; Sound.stop(); rest(t1+602); }
	static void whole(Screen to) { began=System.currentTimeMillis(); title(to); sines(); models(); world(); forest(); ready(); Sound.make(); rest(240); int a=ticks(); for (int i=0;i<4;i++) scene(to,i); results(to,ticks()-a); for (;;) { rest(ticks()+15); to.show(picture); } }
}
