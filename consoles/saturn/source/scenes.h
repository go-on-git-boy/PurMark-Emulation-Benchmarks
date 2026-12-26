/* scenes.h : the title page, the four scenes and the inside of the mouth, after scenes.h of the DREAMCAST version, which is the master for every console: the same places, sizes, colours, cameras and times, in whole numbers.
   What a console can't do is made simpler here and nothing else is changed. It doesn't touch the hardware; a console has to bring what draw.h and game.c have.
   Every scene has 600 steps of 1/60 second and one picture for each: now is the step. y goes down here, up in the Dreamcast version. 1024 is a full turn, 4096 is 1.0 */
#define U 80 /* one step of the Dreamcast version's world */
#define V(f) ((int)((f)*U))
#define A(f) ((int)((f)*1024))
#define F(f) ((int)((f)*4096))
#define W(f,ph) isin(S8(now*(int)((f)*4369.07f))+(ph)) /* sine of time * f + ph */
#define MU(a,b) (S12((a)*(b)))
static int dice6(int x,int y) { return dice[(y&15)*64+(x&63)]; } /* 0 to 255 */
/* ---- everything that belongs to the SAME RUN CHECK: 24 springs that push each other away, sparks, the beat ---- */
typedef struct { s32 x,y,z; s16 vx,vy,vz,life; } Bit; static Bit bits[96]; /* gs: 1<<20 is 1.0 */
#define GS(i) (gs[i]>>8)
static void logic(int part) { static const s16 fall[4]={-41,123,41,143}; static const u8 every[4]={4,2,4,1},beats[4]={40,20,40,15};
	if (step%every[part]==0) for (int i=0;i<(part==3?72:96);i++) if (bits[i].life<=0) { Bit* p=&bits[i]; int a=(int)(rnd()&4095)-2048,b=(int)(rnd()&4095)-2048; p->life=4096; p->vx=quo(a*6,10); p->vz=quo(b*6,10);
#define B(f) ((int)((f)*20480))
#define R12(f) ((s32)(rnd()&4095)*(int)((f)*5))
		if (part==0) { p->x=a*150+B(3); p->y=-B(3)-R12(10); p->z=b*150+B(6); p->vy=-B(.05f); } else if (part==1) { p->x=(rnd()&1?B(3):-B(3))+a*5; p->y=-B(1.6f); p->z=R12(20)-B(2); p->vy=-B(.08f)-(R12(1)/10); p->vz=-B(.1f); } else if (part==2) { p->x=a*70; p->y=-R12(9)-B(3); p->z=b*40+B(4); p->vy=0; } else { p->x=((int)(rnd()&3)*2-3)*B(3.2f)+a*5; p->y=-B(.5f); p->z=B(12); p->vy=-B(.17f)-R12(1)*14/100; } break; }
	for (int i=0;i<96;i++) { Bit* p=&bits[i]; if (p->life<=0) continue; p->x+=p->vx; p->y+=p->vy; p->z+=p->vz; p->vy+=fall[part]; if (p->y>-B(.1f)) { p->y=-B(.1f); p->vy=-(p->vy*5>>3); } p->life-=35; }
	if (step%beats[part]==0) shake=4096; shake=S12(shake*3686);
	for (int i=0;i<24;i++) { s32 want=part==1?isin((now*(218+i*26)>>8)+i*379)*666:isin((now*917>>8)+i*317)*256; gv[i]+=(want-gs[i]>>8)-(gv[i]>>4); }
	for (int i=0;i<24;i++) { s32 a=gs[i],f=0; for (int j=0;j<i;j++) { s32 d=a-gs[j]>>16; if (d>126||d<-126) continue; s32 q=push[d+127]; f+=q; gv[j]-=q; } gv[i]+=f; }
	for (int i=0;i<24;i++) gs[i]+=gv[i]; }
static void sparks_at(s32 zo,int size,int big,u32 c) { for (int i=0;i<96;i++) { Bit* p=&bits[i]; if (p->life<=0) continue; int l=p->life>>4; sprite((p->x>>8)<<big,(p->y>>8)<<big,((p->z>>8)<<big)+zo,size,7,((c&255)*l>>8)|((c>>8&255)*l>>8)<<8|((c>>16&255)*l>>8)<<16,1); } }
/* ---- poses ---- */
static void pose(M* m,s32 x,s32 y,s32 z,int yaw,int k) { turn(m,0,yaw,0); if (k!=4096) for (int i=0;i<9;i+=2) m->m[i]=S12(m->m[i]*k); place(m,x,-y,z); }
static void child(M* o,const M* p,s32 x,s32 y,s32 z,int rx,int ry,int rz) { M t,r; turn(&t,-rx,ry,-rz); s32 v[3]; mmul(&r,p,&t); mvec_again(x,-y,z,v); for (int i=0;i<3;i++) r.t[i]=p->t[i]+v[i]; *o=r; }
static void at_(const M* p,s32 x,s32 y,s32 z,s32* o) { mvec(p,x,-y,z,o); for (int i=0;i<3;i++) o[i]+=p->t[i]; }
/* seven wound strings, the low one is gold. u: how many units the head's 1.0 has */
static void whiskers(const M* r,int u,int thick,int bend) { if (!thick) { whiskers_thin(r,u,bend); return; } int near_=bend&&thick; s32 o[7][3][3]; setrot(r); for (int i=0;i<7;i++) { int s=i<4?-1:1,q=i<4?i*100:(i-4)*100+50,y=-12-quo(q*12,100); const s16 p[3][3]={{s*35,-25,-104},{s*100,y+2,-100},{s*175,y+18-quo(q*17,100),-75}}; for (int j=0;j<3;j+=2-bend) { mvec_again(quo(p[j][0]*u,100),-quo(p[j][1]*u,100),quo(p[j][2]*u,100),o[i][j]); for (int c=0;c<3;c++) o[i][j][c]+=r->t[c]; } }
	eye(); for (int i=0;i<7;i++) for (int j=0;j<2;j+=2-bend) { u32 c=near_?i==6?0x205C7C:0x544C4C:i==6?0x2890C0:0x908884; if (thick) ribbon(o[i][j],o[i][bend?j+1:2],i==6?thick*3/2:thick,c,j); else wire(o[i][j],o[i][bend?j+1:2],c); } }

/* ---- TITLE: a cat is being measured ---- */
static void title(void) { focal(348); look(0,-90,-2464,0,0,0); shade4(OTN-3,0,0,320,240,0x10040A,0x30184A); M m,q; pose(&m,0,-112,0,S12(W(.07f,0)*20),4096); child(&q,&m,0,0,0,S12(W(.11f,0)*8),0,S12(W(.09f,0)*6)); eye(); thing(&titlehead,&q,4096); whiskers(&q,400,5,1);
	name(96,0); words(160,41,7,BONE,"EMULATION BENCHMARKS",1); words(160,211,7,BONE,CONSOLE,1); words(160,222,7,ROSE,"YOU ARE BEING MEASURED",1); words(12,229,7,GREY,"VERSION " VERSION,0); }

/* ---- FLIGHT: a cat falls upward out of its own mouth, over a land of breathing loudspeakers. Six people are the mountains ---- */
static const Thing* const NEAR_[7]={&chain_near0,&chain_near1,&chain_near2,&chain_near3,&chain_near4,&chain_near5,&chain_near6}; static const Thing* const MID_[7]={&chain_mid0,&chain_mid1,&chain_mid2,&chain_mid3,&chain_mid4,&chain_mid5,&chain_mid6}; static const Thing* const SMALL_[7]={&chain_far0,&chain_far1,&chain_far2,&chain_far3,&chain_far4,&chain_far5,&chain_far6};
static s32 travel;
static void flight_in(void) { land_in(); }
static void flight(void) { travel=quo(now*V(4),60); sun(FLIGHT_L); focal(185); s32 sw=W(.05f,0); look(V(3)+MU(sw,V(3)),-V(7)-(S12(shake*5)),travel-V(17),-31-(S12(sw*14)),-33,-(S12(W(.07f,0)*6)));
	sky(0,now>>4,172); land(); boxes_out();
	T(1) static const Thing* const PE[3]={&person0,&person1,&person2}; M m; for (int i=0;i<7;i++) if (i!=4) { s32 x=(i-3)*V(21),z=V(112)-(i<3?3-i:i-3)*V(4); pose(&m,x,-V(3)+MU(W(.09f,i*307),V(1.2f)),z+travel,(quo(x*13,1000))+(S12(W(.05f,i*205)*20)),4096); thing(PE[i%3],&m,4096);
		s32 h=MU(W(1.3f,i*410),V(1.5f)),a[3]={x,-V(8+i),travel+V(105)},b[3]={quo(x*6,10)+h/2,-V(50),travel+V(68)},c[3]={quo(x,10),-V(100),travel+V(18)}; wire(a,b,0x786C90); wire(b,c,0x786C90); } { s32 a[3]={V(20),V(2),travel+V(106)},b[3]={V(24),-V(11)-MU(W(.2f,0),V(2)),travel+V(100)},c[3]={V(31),-V(5),travel+V(94)}; wire(a,b,0x3888B0); wire(b,c,0x3888B0); }
	T(2) s32 bz=travel+V(34); screen(V(15),-V(15)-MU(W(.13f,0),V(1.2f)),bz,V(9)/2,(S12(W(.07f,0)*30))+31,1);
	/* the chain of heads: each is .6 of the one it falls out of. The chain moves on without end */
	int ph=quo(now*F(.16f),60),first=S12(ph),q=ph&4095; s32 s=MU(18842,grow[q>>6]+((grow[(q>>6)+1]-grow[q>>6])*(q&63)>>6)),x=-V(2.2f),y=V(4.2f),z=V(13)+travel; { s32 a=MU(s-18842,V(2.55f)); y-=quo(a*9,10); x+=quo(a,20); }
	for (int i=0;i<6;i++) { int id=i+first,o=(id&1?-35:31)+(S12(W(.21f,id*307)*8)); M p,h; pose(&p,x,y,z,-quo(o*8,10),s); child(&h,&p,0,0,0,A(.085f),0,o); eye(); thing(i<CLOSE_HEADS?NEAR_[id%7]:i<CLOSE_HEADS+1?MID_[id%7]:SMALL_[id%7],&h,s); s32 n[3],w[3]; at_(&h,0,-V(.82f),-V(1.1f),w); s32 ns=quo(s*6,10),L=MU(ns,U); if (i<3) whiskers(&h,U,0,i<2); else eye();
		n[0]=w[0]-quo(o*L*30,1024); n[1]=-w[1]+MU(s,V(2.05f)); n[2]=w[2]-L*15/100;
		if (i<5&&y<V(34)) { s32 a[3]={w[0],w[1]+L/10,w[2]+L*35/100},b[3]={(w[0]+n[0])/2+(S12(quo(W(.5f,id*379)*L*3,10))),(w[1]-n[1])/2,w[2]-L*3/2},c[3]={n[0],-n[1]+L/2,n[2]+L/10}; pipe_near=2+L/8; pipe(a,b,c,L*44/100,L*38/100,L*42/100,i<2?4:3,i<2?6:5,FURC[(id+1)%7],2); pipe_near=0; }
		x=n[0]; y=n[1]; z=n[2]; s=ns; if (y>V(60)) break; }
	T(3) for (int i=0;i<CLOUDS;i++) { s32 cz_=V(98)-i*V(6); cloud(S8((dice6(i,1)-128)*V(180))+MU(W(.03f,i*102),V(6)),-V(3)-S8(dice6(i,2)*V(9)),cz_+travel,V(14)+S8(dice6(i,3)*V(9)),V(4),0x080A14); }
	sparks_at(travel,V(.26f),0,0x90B8E0); hud(); }

/* ---- RACE: a road made of tongue between teeth. Every car is driven by a smaller car. The finish line apologizes and walks backwards ---- */
static s32 bendx(s32 z) { return MU(isin(z*73>>10),V(7))+(quo(z*z,72727)); } /* 7*sin(z*.00557)+z*z*.0011 */
static s32 bendy(s32 z) { return MU(isin(z*156>>10),V(1.4f)); }
static void race_in(void) { teeth_in(); }
static s32 carz(int i) { static const s16 z0[6]={-V(4.6f),V(1),V(9),V(19),V(31),V(44)}; return z0[i]+MU(W(.07f,i*236),V(2)); }
static void race(void) { travel=quo(now*V(22),60); sun(RACE_L); focal(192); look(bendx(-V(12))+MU(W(.13f,0),V(1.2f)),-V(5.4f)-MU(W(.4f,0),V(.12f))-(S12(shake*4)),-V(13.5f),0,17,-(S12(W(.11f,0)*8))); fill(0x3C1A50); sky(1,now>>4,190);
	road(); T(1) jaws(); T(2)
	static const Thing* const CAR[2][3]={{&truckfar0,&truckfar1,&truckfar2},{&truck0,&truck1,&truck2}}; for (int i=0;i<6;i++) { s32 z=carz(i),l=(i&1?V(2.6f):-V(2.6f))+(S12(GS(i)*36)),k=F(1.45f),h=0; int n=TOWER(i),wob=gv[i]*819>>20; M p,q; pose(&p,bendx(z)+l,bendy(z)+V(1.1f)-quo(l*l*22,80000),z,5+wob,k); dark(p.t[0],p.t[1],z,V(1.3f),V(2.2f));
		for (int j=0;j<n;j++) { s32 hop=MU(ab(isin((now*(5680+j*1748)>>8)+i*307+j*205)),V(.07f))*(j+1); child(&q,&p,0,h+hop,j*V(.1f),S12(W(1.1f,j*205+i*1024)*6*j),wob*2*j+(S12(W(.5f,j*307+i*205)*20*j)),0); eye(); int c=(i+j)%3; thing(CAR[i<CLOSE_TOWERS&&j<2-i][(c+2)%3],&q,k); h=V(1.27f/.62f); k=S12(k*2540); for (int e=0;e<9;e++) q.m[e]=S12(q.m[e]*2540); p=q; } }
	T(3) screen(bendx(V(60))-V(15),-bendy(V(60))-V(19)-MU(W(.17f,0),V(.6f)),V(60),V(11)/2,-20,1);
	/* the finish line */ { int d=quo(now*369,60)&4095; s32 z=V(48)-S12(d*V(16))+(d>3277?S12((d-3277)*V(80)):0),x=bendx(z),y=bendy(z)+V(1); M p,b; pose(&p,x,y,z,S12(W(.2f,0)*12),4096); child(&b,&p,0,V(11.5f)+MU(ab(W(1.4f,0)),V(.4f)),0,0,0,S12(W(.35f,0)*12)); s32 c[4][3]; for (int k=0;k<4;k++) at_(&b,k&1?V(8.5f):-V(8.5f),k&2?-V(1.65f):V(1.65f),-V(.3f),c[k]); s32 L[2][3][3]; for (int s=0;s<2;s++) { int g=s?1:-1; s32 w=MU(W(1.4f,s?512:0),V(1.3f)),u=w>0?quo(w*6,10):0; at_(&p,g*V(7),V(10.2f),0,L[s][0]); at_(&p,g*V(10.4f),V(5.6f)+u,-V(2.4f),L[s][1]); at_(&p,g*V(7.2f),u,w,L[s][2]); } eye(); pane(c,12,0x808080);
		for (int s=0;s<2;s++) { pipe(L[s][0],L[s][1],L[s][2],V(.62f),V(.55f),V(.6f),5,5,0x90A8E0,-1); s32 e[3]={L[s][2][0],L[s][2][1]-V(.1f),L[s][2][2]-V(1.9f)},f[3]={L[s][2][0],L[s][2][1]-V(.3f),L[s][2][2]-V(.8f)}; pipe(L[s][2],f,e,V(.6f),V(.8f),V(.3f),2,5,0x90A8E0,-1); } }
	for (int i=0;i<4;i++) for (int k=0;k<PUFFS;k++) { int a=(quo(now*7427,60))/1+k*(4096/PUFFS)+i*410&4095; s32 z=carz(i)-V(1.6f)-S12(a*V(3.4f)); int l=(4096-a)>>7; cloud(bendx(z)+(i&1?V(2.6f):-V(2.6f))+(S12(GS(i)*36)),-V(1.5f)-S12(a*V(.9f))-bendy(z),z,V(.4f)+S12(a*V(1.1f)),V(.4f)+S12(a*V(.8f)),l*2|l<<8|(l*5/4)<<16); }
	sparks_at(0,V(.12f),0,0x90A8F0); hud(); }

/* ---- CROWD: the microphone tells the jokes, the comedian is its stand, one cat sits there many times ---- */
#undef U
#define U 160 /* nothing is far away here: twice as fine */
#include "jokes.h"
#ifndef NOFART
#define NOFART 0
#endif
static const u8 FART[6]={25,22,36,36,18,28}; /* how loud each of the six sounds is without the disc */
static void crowd_in(void) { room_in(); }
static void crowd(void) { if (!cd_ok) for (int i=0;i<(int)(sizeof JOKE/sizeof*JOKE);i++) if (step==JOKE[i][0]*2) hit(13,16+JOKE[i][1],S12(1024*JOKE[i][2]),NOFART?0:quo(FART[JOKE[i][1]]*JOKE[i][3]*110,100)); /* without the disc the console says it itself */
	sun(CROWD_L); focal(225); s32 sw=W(.06f,0); look(-V(.8f)+MU(sw,V(2.4f)),-V(4.7f)-MU(W(.09f,0),V(.5f)),-V(11.2f),6-(S12(sw*20)),8,0); fill(0x140A17); shade4(OTN-3,0,0,320,60,0x0A0205,0x140A17); room(); T(1)
	int talk=MOUTH[now>>1]<<4; { M p,m,o_; s32 x=MU(W(.21f,0),V(.3f)); pose(&p,x,V(2.2f)+MU(W(1,0),V(.1f)),V(7.6f),S12(W(.5f,0)*12),4096); child(&m,&p,0,V(4.75f),-V(.6f),-31+(S12(talk*30)),S12(W(.17f,0)*92),12+(S12(W(.4f,0)*31))); child(&o_,&m,0,V(.33f),-V(.12f),0,0,0); int k=F(.55f)+talk; for (int i=1;i<9;i+=3) o_.m[i]=S12(o_.m[i]*k); eye(); shadow_on(x+V(2.0f),-V(1.7f),V(11.8f),V(1.5f),V(2.2f)); dark_disc(x+V(.5f),V(.5f),V(8.2f),V(1.1f)); thing(&comedian,&p,4096); thing(&mic,&m,4096); thing(&micmouth,&o_,6300); child(&o_,&p,-V(.15f),V(1.75f),V(.25f)-V(.5f),-90,0,52); whiskers(&o_,V(1),0,0); }
	T(2) /* the laughter */ { int a=now<180?0:now<480?(now-180)*4096/300:4096; s32 x=V(15)-MU(a,V(7.4f)),y=V(1.3f)+MU(ab(W(1.6f,0)),a<4096?V(.3f):V(.08f)); M p,l,q[2]; pose(&p,x,y,V(5.4f),-92-(S12(a*31)),4096); l=p; int o_=F(.7f)+(quo(ab(W(2.3f,0))*4,10)); p.m[4]=S12(p.m[4]*o_); p.t[1]-=MU(4096-o_,V(2.4f)); for (int s=0;s<2;s++) child(&q[s],&l,s?V(.5f):-V(.5f),V(1.7f),0,a<4096?S12(W(1.6f,s*512)*102):0,0,0); eye(); if (now>150) { thing(&laughter,&p,5000); thing(&leg,&q[0],4096); thing(&leg,&q[1],4096); } }
	T(3) seats_out(); T(4)
	ray((s32[3]){V(2),-V(17),-V(1)},(s32[3]){MU(W(.21f,0),V(.4f)),-V(1),V(7.6f)},V(1),V(4.6f),0x384850,0x202A30); ray((s32[3]){-V(9),-V(13),-V(3)},(s32[3]){V(7),-V(2),V(5)},V(.6f),V(2.6f),0x201420,0x140A14); ray((s32[3]){0,-V(14),V(9)},(s32[3]){MU(W(.1f,0),V(6)),0,-V(4)},V(1),V(3),0x301C18,0x060403);
	for (int k=0;k<SMOKE;k++) { int t=now*3+k*700; cloud(((t/2+k*V(9))%V(26))-V(13),-V(3)-(k&1)*V(2.1f)-MU(W(.09f,k*300),V(.5f)),V(3)+(k%3)*V(1.4f),V(5),V(1.3f),0x18100E); }
	for (int i=0;i<FLYING_DUST;i++) { int t=quo(now*205,60)+dice6(i,7)*16&4095; sprite(S8((dice6(i,8)-128)*V(7))+MU(W(.1f,i*102),V(1)),-MU(t,V(9)),V(3)+S8(dice6(i,9)*V(5)),V(.07f),7,0x70A0B0,1); }
	sparks_at(0,V(.1f),1,0x80A0C0); hud(); }

/* ---- BATTLE: a band plays its own funeral. The guitar is as tall as a church, its strings hold seven small cats ---- */
static void battle_in(void) { stage_in(); }
static void kitten(int i,s32* p) { static const s16 e[7]={V(1.6f),V(3.2f),V(1.2f),V(4.6f),V(1.4f),V(3),V(1.9f)}; int s=i-3; p[0]=s*V(3.05f)+(S12(GS(i)*128)); p[1]=V(3.75f)+e[i]+MU(W(.3f,i*297),V(.7f))+(S12(shake*40)); p[2]=V(2.2f)+(i&1)*V(1.6f); int loose=now-72*i-60; if (loose>0) { s32 d=quo(loose*V(.12f),60); p[1]+=d; p[2]-=d; } }
static void player(int i,s32 x,s32 z,int yaw) { static const Thing* const BO[4]={&band0,&band1,&band2,&band3}; static const Thing* const HE[4]={&bandhead0,&bandhead1,&bandhead2,&bandhead3}; int b=W(2,i*102); b=b>0?S12(b*b):0; M p,h; pose(&p,x,-(S12(shake*8)),z,yaw,F(1.15f)); child(&h,&p,0,V(2.45f),-MU(b,V(.1f)),-(S12(b*133)),0,S12(GS(i+12)*30)); eye(); dark_disc(x,0,z+V(.2f),V(.9f)); thing(BO[i],&p,4710); thing(HE[i],&h,4710); }
static void battle(void) { sun(BATTLE_L); focal(208); s32 sw=W(.08f,0); look(MU(sw,V(4)),-V(5.2f)-MU(W(.11f,0),V(.9f)),-V(12.5f)+(S12(shake*19)),-(S12(sw*28)),-3,0); stage(); T(1)
	for (int i=0;i<4;i++) screen(i*V(4.7f)-V(7.05f),-V(8.2f)-MU(W(.3f,i*256),V(.15f)),V(16),V(4.5f)/2,0,0);
	M m,q; pose(&m,0,V(4.1f),V(11),0,F(2.35f)); m.m[1]=573; m.m[3]=-573; thing(&bigguitar,&m,9625); T(2)
	static const Thing* const KI[7]={&kitten0,&kitten1,&kitten2,&kitten3,&kitten4,&kitten5,&kitten6}; for (int i=0;i<7;i++) { s32 k[3]; kitten(i,k); int s=i-3; s32 t=MU(W(5,i*205),V(.12f)); u32 c=i==0?0x2890C0:0x908C90; s32 a[3]={s*V(.13f),-V(3.2f)-i*V(.12f),V(10.4f)},b[3]={s*V(2.2f)+t,-k[1]-V(4.2f)-t,V(6.4f)},e[3]={k[0],-k[1]-V(1.4f),k[2]}; curve(a,b,e,c);
		pose(&m,k[0],k[1],k[2],(i-3)*14+(S12(GS(i+7)*51)),F(.55f)); child(&q,&m,0,V(1),0,S12(W(.7f,i*307)*51),0,S12(GS(i)*92)); child(&q,&q,0,-V(1),0,0,0,0); eye(); thing(KI[i],&q,2253); child(&m,&q,0,V(1.9f),0,0,0,0); whiskers(&m,U,0,0); }
	T(3) M l; pose(&m,0,0,V(5.4f),0,4096); child(&l,&m,0,V(1)+(S12(shake*48)),V(.8f),174+(S12(shake*20)),0,0); eye(); dark_disc(0,0,V(5.4f),V(2.9f)); thing(&coffin,&m,4096); thing(&coffinlid,&l,4096);
	player(0,-V(7.4f),V(7.6f),41); player(1,-V(4.4f),V(5.4f),20); player(2,V(4.4f),V(5.4f),-20); player(3,V(7.4f),V(7.6f),-41); T(4) candles(); pit(); T(5)
	static const s16 fx[4]={-V(9.6f),-V(3.4f),V(3.4f),V(9.6f)}; for (int i=0;i<4;i++) for (int k=0;k<FLAMES;k++) flame(fx[i]+S8((dice6(i,k)-128)*V(1.6f)),V(13.4f)-k*V(.2f),V(2.3f)+k*V(.2f),V(5.2f)+(S12(shake*V(1.5f)))-k*V(1.2f),(now>>2)+i+k,0x384060);
	static const u32 BC[6]={0x5030FF,0x48D0C8,0xFF5090,0x5030FF,0xFFA040,0x60C0FF}; for (int i=0;i<LIGHTS;i++) { s32 x=i*V(2.6f)-V(14.3f),s=isin((now*(743+i*57)>>8)+i*307); u32 c=BC[i%6]; ray((s32[3]){x,-V(13.4f),V(7)},(s32[3]){-quo(x*4,10)+MU(s,V(8)),V(1),V(6)-(i&1)*V(7)},V(.18f),V(1.25f),(c>>2&0x3F3F3F)+(c>>4&0x0F0F0F),c>>4&0x0F0F0F); sprite(x,-V(13.4f),V(6.8f),V(.55f),7,0xA0A0A0,1); }
	sprite(0,-V(5),V(10.8f),V(6),7,0x301450,1); for (int k=0;k<SMOKE;k++) cloud(k*V(6)-V(15)+MU(W(.07f,k*200),V(2)),-V(.7f)-MU(W(.19f,k*170),V(.2f)),V(3.4f)+(k&1)*V(4),V(4.5f),V(.8f),0x302438);
	sparks_at(0,V(.22f),1,0x3080E0); hud(); }

/* ---- the numbers, seen from inside the mouth ---- */
static void mouth(void) { sun(INSIDE_L); focal(208); look(0,-V(.6f),-V(8),0,10,0); int open=now<180?4096-now*4096/180:0; bowl_out(); M m; for (int k=0;k<2;k++) for (int i=0;i<14;i++) { int a=(2*i-13)*408/28; pose(&m,MU(isin(a),V(8.2f)),0,MU(icos(a),V(8))-V(.5f),a,4096); s32 h=V(2.35f)+MU(open,V(1.6f))+MU(icos(a*2),V(.22f)); m.t[1]=(k?-h:h)-V(.2f); if (!k) for (int e=0;e<9;e++) if (e%3<2) m.m[e]=-m.m[e]; thing(i&1?&wide1:&wide0,&m,4096); } }
