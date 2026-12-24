/* pages20.h : the title and the results, 20 letters a line */
static void result(void) { u8 i; hush(); blank(); look(4); PAGE(); text(0,0,C_T1,MACHINE ": RESULTS"); text(0,2,C_T2,"Scene    FPS  lowest"); for (i=0;i<4;++i) { text(0,3+i,C_T0,NAME[i]); number(12,3+i,C_T0,fps[i],1); number(20,3+i,C_T0,low[i],0); }
	text(0,8,C_T1,"Score: 42000/seconds"); text(0,9,C_T0,"with a watch, first"); text(0,10,C_T0,"scene to this page."); text(0,11,C_T0,"42 seconds are 1000."); text(0,13,C_T2,"Check"); hex(6,13,C_T0,ch); hex(10,13,C_T0,ck);
	if (ch==(u16)(EXPECT>>16)&&ck==(u16)(EXPECT)) text(0,14,C_T3,"as it should be"); else text(0,14,C_T4,"NOT AS IT SHOULD BE"); text(0,15,C_T2,"Version"); number(9,15,C_T2,VERSION,0);
#ifdef TIMES
	for (i=0;i<4;++i) number(11+i*3,15,C_T0,most[i],0);
#endif
	show(); }
static void title(void) { look(4); PAGE(); text(0,1,C_T1,MACHINE " BENCHMARK"); text(0,3,C_T0,"Four scenes,"); text(0,4,C_T0,"10 seconds each."); text(0,6,C_T0,"It plays by itself,"); text(0,7,C_T0,"nothing to press."); text(0,9,C_T2,"Take the time with"); text(0,10,C_T2,"a watch from the"); text(0,11,C_T2,"first scene to the"); text(0,12,C_T2,"result page."); text(0,14,C_T2,"Version"); number(9,14,C_T2,VERSION,0); show(); }
