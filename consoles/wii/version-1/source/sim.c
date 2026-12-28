/* sim.c : all moves of the four scenes in whole numbers. The same on every console with the same D */
#include "bench.h"
#define MAXT 900
Thing things[MAXT]; int nthings,nmechs; Part shots[NSHOT],parts[NPART]; int32_t cam_t; uint32_t check=0x811c9dc5u; int hit_now;
static uint32_t rs; static uint32_t rnd(void) { rs=rs*1664525u+1013904223u; return rs>>9; }
static int32_t rr(int32_t a,int32_t b) { return a+(int32_t)(rnd()%(uint32_t)(b-a)); }
int32_t isin(int32_t a) { a&=4095; int32_t neg=a>=2048; a&=2047; int32_t p=a*(2048-a); int32_t v=(int32_t)(((int64_t)65536*p)/(20971520-4*(int64_t)p)); return neg?-v:v; }
uint32_t ihash(int32_t x,int32_t y) { uint32_t h=(uint32_t)x*374761393u+(uint32_t)y*668265263u; h=(h^(h>>13))*1274126177u; return h^(h>>16); }
static int32_t noise(int32_t x,int32_t y) { /* 1/256 in, 0..4095 out */
	int32_t i=x>>8,j=y>>8,a=x&255,b=y&255; a=a*a*(768-2*a)>>16; b=b*b*(768-2*b)>>16;
	int32_t p=ihash(i,j)&4095,q=ihash(i+1,j)&4095,r=ihash(i,j+1)&4095,s=ihash(i+1,j+1)&4095;
	p+=(q-p)*a>>8; r+=(s-r)*a>>8; return p+((r-p)*b>>8); }
int32_t land(int32_t x,int32_t z) { /* an island chain: hills with ridges, falls under the sea at the rims */
	int32_t n=noise(x/72,z/72)*5+noise(x/30+900,z/30)*2+noise(x/12,z/12+700)*3/4+noise(x/5+300,z/5)/5; /* up to 32600 */
	int32_t rg=noise(x/44+5000,z/44+90)-2048; if (rg<0) rg=-rg; rg=2048-rg; rg=rg*rg/2048*rg/2048;
	int32_t h=n-15500+rg*5; if (h>0) h=h/6+(int32_t)((int64_t)h*h/60000); else h=h/4; return h*3/4; }
int32_t canyon(int32_t x,int32_t z) { int32_t mid=isin(z/40)*7; int32_t d=x-mid; if (d<0) d=-d; int32_t h=noise(x/14+77,z/14)/14+noise(x/40,z/40)/6;
	int32_t e=d-52*256; if (e>0) { int32_t w=e*2; int32_t top=(30+((noise(x/50+40,z/50)*22)>>12))*256; int32_t s=w>top?top:w; s=s-(s%(7*256))*2/3; h+=s+(noise(x/9,z/9+50)/4); } return h; }
void road(int32_t a,int32_t* x,int32_t* z,int32_t* yaw) { int32_t t=a>>4; for (int k=0;k<2;k++) { int32_t t1=t+(k?6:0); int32_t r=(170*4096+34*isin(t1*3+300)+20*isin(t1*5))>>4; int32_t X=(int32_t)((int64_t)r*icos(t1)>>12),Z=(int32_t)((int64_t)r*isin(t1)>>12); if (!k) { *x=X; *z=Z; } else if (yaw) { int32_t dx=X-*x,dz=Z-*z;
		/* direction as a turn: search, 12 halvings */ int32_t best=0; int64_t bd=-((int64_t)1<<62); for (int q=0;q<4096;q+=256) { int64_t d=(int64_t)dx*isin(q)+(int64_t)dz*icos(q); if (d>bd) { bd=d; best=q; } } for (int s=128;s;s>>=1) for (int o=-1;o<2;o+=2) { int q=best+o*s; int64_t d=(int64_t)dx*isin(q)+(int64_t)dz*icos(q); if (d>bd) { bd=d; best=q; } } *yaw=best&4095; } } }
static void mix(int32_t v) { check=(check^(uint32_t)v)*16777619u; check^=check>>15; }
static int partn; static void spark(int32_t x,int32_t y,int32_t z,int n,int32_t speed,int kind) { while (n--) { Part* p=&parts[partn]; partn=(partn+1)%NPART; int32_t a=rr(0,4096),b=rr(-1024,1024),s=rr(speed/4,speed),c=icos(b)*s>>12; p->x=x; p->y=y; p->z=z; p->vx=isin(a)*c>>12; p->vz=icos(a)*c>>12; p->vy=(isin(b)*s>>12)+speed/3; p->age=0; p->life=rr(24,70); p->kind=kind; } }
static int shotn; static void fire(const Thing* t,int32_t tx,int32_t ty,int32_t tz,int32_t up,int kind) { Part* p=&shots[shotn]; if (p->life) return; shotn=(shotn+1)%NSHOT; int32_t dx=tx-t->x,dy=ty-(t->y+up),dz=tz-t->z; int32_t m=dx<0?-dx:dx,q=dz<0?-dz:dz; m=m>q?m+q/2:q+m/2; m+=(dy<0?-dy:dy)/2; int32_t f=m/(3*256+80)+1; p->x=t->x; p->y=t->y+up; p->z=t->z; p->vx=dx/f; p->vy=dy/f; p->vz=dz/f; p->age=0; p->life=f+6; p->kind=kind; }

void sim_start(int s) { rs=1234567u+s*7919u; cam_t=0; partn=shotn=0; hit_now=0; for (int i=0;i<NPART;i++) parts[i].life=0; for (int i=0;i<NSHOT;i++) shots[i].life=0; for (int i=0;i<MAXT;i++) { static const Thing none; things[i]=none; }
	nmechs=0;
	if (s==0) { nthings=NPLANE; for (int i=0;i<NPLANE;i++) { Thing* t=&things[i]; int row=i/7; t->x=((i%7)-3)*9*256+rr(-700,700); t->z=-row*11*256+rr(-600,600); t->y=(62+row*4)*256+rr(-900,900); t->vz=230; t->kind=i%3; t->phase=rr(0,4096); } }
	if (s==1) { nthings=NCAR; for (int i=0;i<NCAR;i++) { Thing* t=&things[i]; t->aim=(NCAR-i)*420+1500; t->vx=38+rr(0,6); t->vy=(i%4)*2-3; t->vy*=480; t->kind=i%4; int32_t x,z; road(t->aim,&x,&z,&t->yaw); } }
	if (s==2) { nthings=NMAN; for (int i=0;i<NMAN;i++) { Thing* t=&things[i]; int32_t a=rr(0,4096),r=rr(8*256,(D>2?62:34)*256); t->x=isin(a)*r>>12; t->z=icos(a)*r>>12; t->yaw=rr(0,4096); t->phase=rr(0,4096); t->kind=i%8; t->aim=rr(20,200); t->hp=(i%5)<3; } }
	if (s==3) { nmechs=NMECH; nthings=NMECH+NDRONE; for (int i=0;i<nthings;i++) { Thing* t=&things[i]; int side=i&1; t->hp=6; if (i<NMECH) { t->x=rr(-34*256,34*256); t->z=side?rr(20*256,(D>2?130:80)*256):-rr(10*256,(D>2?110:60)*256); t->yaw=side?2048:0; } else { t->x=rr(-50*256,50*256); t->z=rr(-110*256,110*256); t->y=rr(18*256,46*256); } t->kind=side; t->phase=rr(0,4096); t->aim=rr(0,60); } } }

static int32_t turn(int32_t from,int32_t to,int32_t by) { int32_t d=(to-from)&4095; if (d>2047) d-=4096; return (from+(d>by?by:d<-by?-by:d))&4095; }
static int32_t dir(int32_t dx,int32_t dz) { int32_t best=0; int64_t bd=-((int64_t)1<<62); for (int q=0;q<4096;q+=256) { int64_t d=(int64_t)dx*isin(q)+(int64_t)dz*icos(q); if (d>bd) { bd=d; best=q; } } return best; }

void sim_step(int s) { hit_now=0; cam_t++; int32_t T=cam_t;
	if (s==0) for (int i=0;i<nthings;i++) { Thing* t=&things[i]; int32_t w=isin(T*9+t->phase),q=isin(T*5+t->phase*3);
		int32_t want=w*210>>12; t->vx+=(want-t->vx)/16; t->x+=t->vx/2; t->z+=t->vz+(q>>9); int32_t g=land(t->x,t->z+16*256); if (g<0) g=0; int32_t high=g+(20*256)+(q>>1)+(i/7)*700; t->vy+=(high-t->y)/64-t->vy/6; if (t->vy>300) t->vy=300; if (t->vy<-260) t->vy=-260; t->y+=t->vy/2;
		for (int k=0;k<nthings;k++) if (k!=i) { Thing* o=&things[k]; int32_t dx=t->x-o->x,dy=t->y-o->y,dz=t->z-o->z; int32_t d=(dx<0?-dx:dx)+(dy<0?-dy:dy)+(dz<0?-dz:dz); if (d<7*256) { t->x+=dx>0?24:-24; t->y+=dy>0?20:-10; } }
		t->roll=turn(t->roll,(-t->vx*3)&4095,16); t->yaw=(t->vx*4/3)&4095;
		if (T%4==i%4) { Part* p=&parts[partn]; partn=(partn+1)%NPART; p->x=t->x; p->y=t->y; p->z=t->z-700; p->vx=p->vz=0; p->vy=6; p->age=0; p->life=50; p->kind=0; } }
	if (s==1) for (int i=0;i<nthings;i++) { Thing* t=&things[i]; int32_t want=44+(isin(T*4+i*700)*9>>12)+(i%3); int32_t lane=(((i+T/150)%4)*2-3)*480;
		for (int k=0;k<nthings;k++) if (k!=i) { Thing* o=&things[k]; int32_t da=(o->aim-t->aim)&65535,dl=o->vy-t->vy; if (dl<0) dl=-dl; if (da>0&&da<560&&dl<700) { want=o->vx-2; lane=o->vy>0?-1440:1440; } }
		t->vx+=want>t->vx?1:want<t->vx?-1:0; t->aim=(t->aim+t->vx)&65535; t->vy+=(lane-t->vy)/24; int32_t x,z,y; road(t->aim,&x,&z,&y); t->x=x+(int32_t)((int64_t)t->vy*icos(y)>>12); t->z=z-(int32_t)((int64_t)t->vy*isin(y)>>12); int32_t d=(y-t->yaw)&4095; if (d>2047) d-=4096; t->roll=t->roll+(d*10-t->roll)/8; t->yaw=y; t->phase+=t->vx*12;
		if (T%3==i%3) { Part* p=&parts[partn]; partn=(partn+1)%NPART; p->x=t->x+rr(-120,120); p->y=60; p->z=t->z+rr(-120,120); p->vx=rr(-12,12); p->vz=rr(-12,12); p->vy=rr(4,20); p->age=0; p->life=30; p->kind=(d>9||d<-9)?1:0; } }
	if (s==2) { static int16_t head[64*64],next[MAXT]; for (int i=0;i<64*64;i++) head[i]=-1; for (int i=0;i<nthings;i++) { int c=((things[i].z>>9)+32&63)*64+((things[i].x>>9)+32&63); next[i]=head[c]; head[c]=i; }
		for (int i=0;i<nthings;i++) { Thing* t=&things[i]; int32_t px=0,pz=0; int cx=(t->x>>9)+32,cz=(t->z>>9)+32; for (int b=-1;b<2;b++) for (int a=-1;a<2;a++) for (int k=head[(cz+b&63)*64+(cx+a&63)];k>=0;k=next[k]) if (k!=i) { int32_t dx=t->x-things[k].x,dz=t->z-things[k].z; int32_t d=(dx<0?-dx:dx)+(dz<0?-dz:dz); if (d<330) { px+=dx>0?330-d:d-330; pz+=dz>0?330-d:d-330; } }
			t->x+=px/16; t->z+=pz/16; int32_t r2=(t->x>>8)*(t->x>>8)+(t->z>>8)*(t->z>>8),lim=D>2?64:36; if (t->hp) { /* walks */ if (--t->aim<0) { t->aim=rr(60,240); t->vx=rr(0,4096); } int32_t want=t->vx; if (r2>lim*lim||r2<49) want=dir(r2<49?t->x:-t->x,r2<49?t->z:-t->z); t->yaw=turn(t->yaw,want,40); t->x+=isin(t->yaw)*14>>12; t->z+=icos(t->yaw)*14>>12; t->phase+=110; }
			else { /* dances, looks at the stage */ t->yaw=turn(t->yaw,dir(-t->x,-t->z),40); t->phase+=68; } }
		for (int k=0;k<(D>2?16:3);k++) { Part* p=&parts[partn]; partn=(partn+1)%NPART; p->x=rr(-30*256,30*256); p->z=rr(-30*256,30*256); p->y=20*256; p->vx=rr(-14,14); p->vz=rr(-14,14); p->vy=0; p->age=0; p->life=D>2?190:150; p->kind=4+rnd()%4; }
		if (T%70==0) { int32_t x=rr(-26*256,26*256),y=rr(24,34)*256,z=rr(-40*256,0); spark(x,y,z,NPART/8,150,T/70%3); hit_now=1; } }
	if (s==3) { for (int i=0;i<nthings;i++) { Thing* t=&things[i]; int foe=-1; int32_t bd=1<<30; for (int k=0;k<nthings;k++) if (things[k].kind!=t->kind&&things[k].hp>0) { int32_t dx=things[k].x-t->x,dz=things[k].z-t->z; int32_t d=(dx<0?-dx:dx)+(dz<0?-dz:dz)+((k*37+i*11)&15)*700; if (d<bd) { bd=d; foe=k; } } if (foe<0) continue; Thing* f=&things[foe];
			if (t->hp<=0) { if (++t->hp==0) { t->hp=6; t->z+=t->kind?20*256:-20*256; } continue; }
			t->yaw=turn(t->yaw,dir(f->x-t->x,f->z-t->z),i<nmechs?18:50);
			if (i<nmechs) { if (bd>24*256) { t->x+=isin(t->yaw)*20>>12; t->z+=icos(t->yaw)*20>>12; t->phase+=70; } else { t->x+=isin(t->yaw+1024+(t->kind?2048:0))*16>>12; t->z+=icos(t->yaw+1024+(t->kind?2048:0))*16>>12; t->phase+=56; } for (int k=0;k<nmechs;k++) if (k!=i) { int32_t dx=t->x-things[k].x,dz=t->z-things[k].z; if ((dx<0?-dx:dx)+(dz<0?-dz:dz)<8*256) { t->x+=dx>0?20:-20; t->z+=dz>0?20:-20; } } int32_t m=isin(t->z/40)*7; if (t->x>m+46*256) t->x=m+46*256; if (t->x<m-46*256) t->x=m-46*256; t->y=canyon(t->x,t->z); }
			else { t->phase+=30; t->x+=isin(t->yaw+900)*46>>12; t->z+=icos(t->yaw+900)*46>>12; t->y=(22+(i%6)*4)*256+(isin(t->phase)*5>>4); t->roll=isin(t->phase*2)/20; }
			if (--t->aim<0) { t->aim=i<nmechs?rr(16,34):rr(26,60); int up=i<nmechs?6*256:0; int32_t x=f->x+rr(-500,500),y=f->y+(foe<nmechs?rr(700,1900):rr(-300,300)),z=f->z+rr(-500,500); fire(t,x,y,z,up,t->kind); } }
		for (int i=0;i<NSHOT;i++) { Part* p=&shots[i]; if (!p->life) continue; p->x+=p->vx; p->y+=p->vy; p->z+=p->vz; int gone=0; if (++p->age>=p->life||p->y<canyon(p->x,p->z)) gone=1; else for (int k=0;k<nthings&&!gone;k++) if (things[k].kind!=p->kind&&things[k].hp>0) { int32_t dx=p->x-things[k].x,dy=p->y-things[k].y-(k<nmechs?1100:0),dz=p->z-things[k].z; int32_t r=k<nmechs?1300:600; if (dx<r&&dx>-r&&dy<r+300&&dy>-r&&dz<r&&dz>-r) { gone=2; if (--things[k].hp<=0) { things[k].hp=-60; spark(things[k].x,things[k].y+600,things[k].z,NPART/14,170,2); hit_now=2; } else if (!hit_now) hit_now=1; } }
			if (gone) { spark(p->x,p->y,p->z,gone>1?NPART/60:NPART/160,90,gone>1?1:0); p->life=0; } } }
	for (int i=0;i<NPART;i++) { Part* p=&parts[i]; if (!p->life) continue; if (++p->age>=p->life) { p->life=0; continue; } p->x+=p->vx; p->y+=p->vy; p->z+=p->vz; if (s==2&&p->kind>3) { p->vy=-26; p->x+=isin(p->age*60+i*97)>>8; } else if (s>1) p->vy-=3; }
	for (int i=0;i<nthings;i++) { mix(things[i].x); mix(things[i].y+(things[i].yaw<<16)); mix(things[i].z); } for (int i=0;i<NPART;i+=7) if (parts[i].life) mix(parts[i].x^parts[i].y<<8^parts[i].z<<16); }
