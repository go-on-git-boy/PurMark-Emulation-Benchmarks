/* narrow.h : the title page and the result page for upright and small screens; the widest line has 22 letters */
#ifndef GAP
#define GAP (LINE/2) /* between groups of lines */
#endif
static void title(void) { pagebegin(); int y=(SH-LH*(BIG+BIG)-4-LINE*6-GAP*3)/2; centre(y,BIG,NAME1,WHITE); y+=LH*BIG+4; centre(y,BIG,"BENCHMARK",WHITE); y+=LH*BIG+GAP; centre(y,SMALL,VERSION,GRAY); y+=LINE+GAP; centre(y,SMALL,"4 SCENES, 46 SECONDS.",WHITE); y+=LINE; centre(y,SMALL,"IT PLAYS BY ITSELF AND",WHITE); y+=LINE; centre(y,SMALL,"ENDS ON A RESULT PAGE.",WHITE); y+=LINE+GAP; centre(y,SMALL,"REAL FPS: PICTURES IN",YELLOW); y+=LINE; centre(y,SMALL,"ONE REAL SECOND.",YELLOW); pageend(); }
static void results(u32 tk) { char q[16]; pagebegin(); int c=LW*SMALL,x=(SW-22*c)/2,y=(SH-LINE*11-GAP*4)/2; if (x<0) x=0; centre(y,SMALL,NAME1 " BENCHMARK",WHITE); y+=LINE; centre(y,SMALL,VERSION,GRAY); y+=LINE+GAP; text(x,y,SMALL,"SCENE",GRAY); text(x+8*c,y,SMALL,"REAL",GRAY); text(x+14*c,y,SMALL,"LOWEST",GRAY); y+=LINE;
	for (int i=0;i<4;i++) { text(x,y,SMALL,names[i],WHITE); tenth(q,drawn[i],4); text(x+8*c,y,SMALL,q,YELLOW); num(q,lowest[i],3); text(x+15*c,y,SMALL,q,WHITE); y+=LINE; } y+=GAP;
	int sec=(int)((tk*1000+RATE/2)/RATE); text(x,y,SMALL,"THE RUN TOOK",WHITE); tenth(q,sec,5); text(x+13*c,y,SMALL,q,YELLOW); text(x+19*c,y,SMALL,"S.",WHITE); y+=LINE; text(x,y,SMALL,"FULL SPEED: 42 S.",GRAY); y+=LINE+GAP;
	hex(q,check); text(x,y,SMALL,"CHECK",WHITE); text(x+6*c,y,SMALL,q,YELLOW); if (EXPECT) text(x+15*c,y,SMALL,check==EXPECT?"RIGHT":"WRONG",check==EXPECT?GREEN:YELLOW); y+=LINE; text(x,y,SMALL,"FINISHED. PAGE STAYS.",GRAY);
#ifdef TIME
	hook_time(x,y+LINE);
#endif
	pageend(); }
