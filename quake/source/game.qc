/* game.qc: the four scenes. Everything moves by the rules in this file, in steps of 1/60 second, so each run is the same */
entity head,cam; .entity nx; .float kind,a1,a2,a3,a4,wait,hot; .vector vel; float step,t0,seed,ha,hb,scene,cy,cp,ry,rp,started; string names[6]={"title","flight","race","crowd","battle","result"};
#define STEPS 630
float(float a,float m) mod={ return a-m*floor(a/m); };
float() rnd={ seed=mod(seed*137+4591,16381); return seed/16381; };
/* sine in degrees, made of plain sums so that every computer gets the same */
float(float a) sn={ local float p; a=mod(a+180,360)/180-1; p=4*a*(1-fabs(a)); return .225*(p*fabs(p)-p)+p; };
float(float a) cs={ return sn(a+90); };
void(vector p) mark={ ha=mod(ha*37+floor(p_x+8192),65521); hb=mod(hb*41+floor(p_y*2+p_z+16384),65519); };
entity(string m,vector o) thing={ local entity e; e=spawn(); setmodel(e,m); setsize(e,'0 0 0','0 0 0'); setorigin(e,o); e.nx=head; head=e; return e; };
void(vector o,float k) blast={ WriteByte(0,23); WriteByte(0,k); WriteCoord(0,o_x); WriteCoord(0,o_y); WriteCoord(0,o_z); };
float(float a,float b) turnto={ return mod(b-a+180,360)-180; };

/* ---- paths that gen.py writes: height of the land, the road, the way through the maze */
#include "paths.qc"
float(float x,float y) ground={ local float i,j,u,v,k,a,b,c,d; x=(x-LX)/LS; y=(y-LY)/LS; i=floor(x); j=floor(y); if (i<0) i=0; if (j<0) j=0; if (i>LW-2) i=LW-2; if (j>LH-2) j=LH-2; u=x-i; v=y-j; k=j*LW+i; a=land[k]; b=land[k+1]; c=land[k+LW]; d=land[k+LW+1]; if (u>v) return a+(b-a)*u+(d-b)*v; return a+(d-c)*u+(c-a)*v; };
vector(float s) roadat={ local float i,f; local vector a,b; s=mod(s,RN-1.01); i=floor(s); f=s-i; a=road[i]; b=road[i+1]; return a+(b-a)*f; };
vector(float s) wayat={ local float i,f; local vector a,b,c; if (s>WN-2.01) s=WN-2.01; i=floor(s); f=s-i; a=way[i]; b=way[i+1]; return a+(b-a)*f; };
float(vector d) yawof={ local float x,y,a; x=fabs(d_x); y=fabs(d_y); if (x+y<.001) return 0; if (x>y) { a=y/x; a=a*(45+15.66*(1-a)); } else { a=x/y; a=90-a*(45+15.66*(1-a)); } if (d_x<0) a=180-a; if (d_y<0) a=360-a; return a; };
void(vector o,float y,float p) look={ local float d; setorigin(cam,o); if (step<2) { cam.angles_x=p; cam.angles_y=y; cam.angles_z=0; cam.fixangle=1; ry=y; rp=p; cy=y; cp=p; return; } d=turnto(ry,y); ry=mod(ry+floor(d*600+.5)/600,360); cy=floor(d*600+.5)/10; d=p-rp; rp=rp+floor(d*600+.5)/600; cp=floor(d*600+.5)/10; };

/* ---- FLIGHT: over the land, ships and saucers that shoot */
void(entity s,vector d,float k) shoot={ local entity e; e=thing(k?"progs/orb.mdl":"progs/rocket.mdl",s.origin); e.kind=20+k; e.vel=d; e.a1=100; e.effects=8; e.enemy=s; if (k) e.effects=4; e.angles_y=yawof(d); if (k<1) sound(s,1,"shot.wav",.7,1); };
void() flight_start={ local float i; local entity e; i=0; while (i<38) { e=thing(mod(i,3)<1?"progs/saucer.mdl":"progs/ship.mdl",'0 0 0'); e.kind=mod(i,3)<1?2:1; e.a1=700+i*95; e.a2=rnd()*360; e.a3=130+rnd()*620; e.a4=.5+rnd(); e.wait=60+rnd()*160; e.skin=mod(i,2); i=i+1; } };
void(entity e) flier={ local vector o; local float x; 
	x=e.a1+step*(e.kind<2?3.4+e.a4:2.6); o_x=LX+250+mod(x,LS*(LW-1)-500); o_y=LY+LS*(LH-1)/2+sn(step*.5*e.a4+e.a2)*e.a3; o_z=ground(o_x,o_y)+150+70*sn(step*1.3+e.a2);
	e.angles_y=mod(cs(step*.5*e.a4+e.a2)*28*(e.kind<2),360); e.angles_z=cs(step*.5*e.a4+e.a2)*-40; if (e.kind>1) e.angles_y=mod(step*4,360); setorigin(e,o); e.wait=e.wait-1; if (e.wait<0) { e.wait=70+rnd()*120; if (e.kind<2) shoot(e,'13 0 -2.2'+'0 1 0'*(rnd()*4-2),0); else shoot(e,'-7 0 -1'+'0 1 0'*(rnd()*6-3),1); } if (e.hot>0) { e.hot=e.hot-1; e.effects=8; if (mod(step,3)<1) particle(o,'0 0 30',235,14); } else e.effects=0; mark(o); };
void() flight_cam={ local vector o; local float y; o_x=LX+300+step*6.1; o_y=LY+LS*(LH-1)/2+sn(step*.55)*330; o_z=ground(o_x+120,o_y)+190+60*sn(step*.9); if (o_z<ground(o_x,o_y)+90) o_z=ground(o_x,o_y)+90; y=cs(step*.55)*28; look(o,y,14+5*sn(step*.8)); };

/* ---- RACE: cars on the road, one of them carries the picture */
void() race_start={ local float i; local entity e; i=0; while (i<26) { e=thing("progs/car.mdl",'0 0 0'); e.kind=3; e.a1=3+i*1.5; e.a2=mod(i,3)*88-88; e.a4=.066+rnd()*.022; e.skin=mod(i,4); i=i+1; } };
void(entity e) racer={ local entity f; local vector o,d; local float x,y; f=head; while (f) { if (f.kind==3) if (f!=e) { x=f.a1-e.a1; if (x>0) if (x<1.1) if (fabs(f.a2-e.a2)<62) { e.a1=e.a1-.05; if (f.a2>e.a2) e.a2=e.a2-3; else e.a2=e.a2+3; if (e.hot<1) { e.hot=30; sound(e,1,"hit.wav",.8,1); } } } f=f.nx; }
	e.a1=e.a1+e.a4; if (e.a1>RN-3) e.a1=e.a1-RN+5; if (e.a2>150) e.a2=150; if (e.a2<-150) e.a2=-150; e.a2=e.a2+sn(step*1.7+e.a4*9000)*.8; if (e.hot>0) e.hot=e.hot-1;
	o=roadat(e.a1); d=roadat(e.a1+.5)-o; y=yawof(d); x=floor(e.a1); o_x=o_x-sn(y)*e.a2; o_y=o_y+cs(y)*e.a2; e.angles_y=y+(e.hot>0)*sn(e.hot*24)*9; e.angles_x=d_z/vlen(d)*57; setorigin(e,o+'0 0 2'); e.frame=mod(floor(step/2),4); if (mod(step+floor(e.a2+200),6)<1) particle(o-normalize(d)*36+'0 0 4','0 0 10',8,6); mark(o); };
void() race_cam={ local vector o,d,q; local float s,y; s=2+step*.079; o=roadat(s); q=roadat(s+2.6); d=q-o; y=yawof(d); o_x=o_x-sn(y)*60*sn(step*.7); o_y=o_y+cs(y)*60*sn(step*.7); look(o+'0 0 62',y+4*sn(step*1.1),8-d_z/vlen(d)*40); };

/* ---- CROWD: figures that look for a way, push each other and throw things */
void() crowd_start={ local float i,r,a; local entity e; i=0; while (i<130) { a=rnd()*360; r=300+rnd()*640; e=thing(mod(i,5)<1?"progs/beast.mdl":"progs/walker.mdl",'0 0 0'); e.kind=4; e.skin=mod(i,4); e.vel_x=cs(a)*r; e.vel_y=sn(a)*r; e.a1=rnd()*360; e.a2=1.3+rnd()*1.5; e.wait=rnd()*200; e.a3=rnd()*8; i=i+1; } };
void(entity e) walker={ local entity f; local float n,x,y,d; local vector o;
	if (e.hot>0) { e.hot=e.hot-1; if (e.hot>50) e.frame=11+floor((70-e.hot)/4); else e.frame=15; if (e.hot<1) { e.wait=60+rnd()*120; } } else {
	o=e.vel; o_x=o_x+cs(e.a1)*e.a2; o_y=o_y+sn(e.a1)*e.a2; d=o_x*o_x+o_y*o_y; if (d>1000000) e.a1=yawof('0 0 0'-o)+rnd()*60-30; if (d<44000) e.a1=yawof(o);
	f=e.enemy; n=0; while (n<12) { if (!f) f=head; if (f!=e) if (f.kind==4) { x=f.vel_x-o_x; y=f.vel_y-o_y; if (fabs(x)<30) if (fabs(y)<30) { o_x=o_x-(x>0?1.5:-1.5); o_y=o_y-(y>0?1.5:-1.5); f.vel_x=f.vel_x+(x>0?1:-1); f.vel_y=f.vel_y+(y>0?1:-1); e.a1=e.a1+17; } } f=f.nx; n=n+1; } e.enemy=f; e.vel=o;
	e.a3=mod(e.a3+e.a2*.13,8); e.frame=floor(e.a3); e.wait=e.wait-1; if (e.wait<12) e.frame=8+mod(floor(e.wait/4),3); if (e.wait<0) { e.wait=90+rnd()*220; o=e.origin+'0 0 40'; e.oldorigin=e.origin; setorigin(e,o); o_x=cs(e.a1)*9; o_y=sn(e.a1)*9; o_z=0; shoot(e,o,mod(floor(rnd()*9),2)); } }
	o=e.vel; d=vlen(o); o_z=d<384?floor((416-d)/32)*0:0; setorigin(e,o); e.angles_y=mod(e.a1,360); mark(o); };
void() crowd_cam={ local vector o; local float a; a=200+step*.42; o_x=cs(a)*(620-step*.35); o_y=sn(a)*(620-step*.35); o_z=70+130*(1-cs(step*.57))*.5; look(o,a+180+22*sn(step*.9),6+o_z*.09); };

/* ---- BATTLE: through a maze, robots at the corners */
void() battle_start={ local float i; local entity e; i=0; while (i<BN) { e=thing(mod(i,3)<2?"progs/robot.mdl":"progs/walker.mdl",bots[i]); e.kind=5; e.skin=mod(i,4); e.a1=mod(i*90,360); e.wait=20+rnd()*90; e.a3=rnd()*8; e.vel=bots[i]; e.a4=rnd()*360; i=i+1; } };
void(entity e) guard={ local vector o,d; local float x; if (e.hot>0) { e.hot=e.hot-1; e.frame=11+floor((90-e.hot)/5); if (e.frame>15) e.frame=15; if (e.hot<1) { blast(e.origin+'0 0 30',11); setorigin(e,e.vel); } mark(e.origin); return; }
	d=cam.origin-e.origin; d_z=0; x=vlen(d); o=e.vel; o_x=o_x+sn(step*1.1+e.a4)*34; o_y=o_y+cs(step*.9+e.a4)*34; setorigin(e,o); e.a3=mod(e.a3+.14,8); e.frame=floor(e.a3); mark(o);
	if (x<900) { e.angles_y=yawof(d); traceline(e.origin+'0 0 40',cam.origin,1,e); if (trace_fraction>=1) { e.wait=e.wait-1; if (e.wait<14) e.frame=8+mod(floor(e.wait/4),3); if (e.wait<0) { e.wait=36+rnd()*60; o=e.origin; setorigin(e,o+'0 0 42'); shoot(e,normalize(d+'0 0 -20')*9,1); setorigin(e,o); sound(e,1,"zap.wav",.8,1); } } } };
void() battle_cam={ local vector o,q,d; local float s; local entity e,b; s=step*WSPEED; o=wayat(s)+'0 0 52'; q=wayat(s+1.1)+'0 0 52'; d=q-o; cam.a1=cam.a1+turnto(cam.a1,yawof(d))*(step<2?1:.09); look(o+'0 0 1'*sn(step*9)*2,cam.a1,3*sn(step*2)); cam.weaponmodel="progs/gun.mdl"; cam.weaponframe=0; if (mod(step,14)<4) cam.weaponframe=1;
	if (mod(step,14)<1) { e=thing("progs/orb.mdl",o); e.kind=22; e.effects=4; e.a1=90; e.enemy=cam; q_x=cs(cam.a1)*19; q_y=sn(cam.a1)*19; q_z=0; e.vel=q; setorigin(e,o+q+'0 0 -8'); sound(cam,1,"zap.wav",.6,1); } };

/* ---- everything that flies until it hits something */
void(entity e) missile={ local vector o,n; local entity f; local float x,y; n=e.origin+e.vel; e.a1=e.a1-1; f=head; x=0; traceline(e.origin,n,1,e); if (trace_fraction<1) { x=1; n=trace_endpos; } 
	while (f) { if (f.kind<20) if (f!=e.enemy) if (f.hot<1) if (f.kind!=3) { o=f.origin-n; if (fabs(o_x)<26) if (fabs(o_y)<26) if (fabs(o_z+28)<40) { x=2; f.hot=f.kind==5?90:70; if (e.kind==20) f.hot=70; f=world; } } if (f) f=f.nx; }
	setorigin(e,n); if (e.kind<21) { if (mod(step,2)<1) particle(n,'0 0 6',12,5); } if (x>0||e.a1<0) { if (e.kind==20||x>1) { blast(n,3); sound(e,0,"boom.wav",.8,1); } else blast(n,0); e.kind=99; } };
void() sweep={ local entity e,p,q; p=world; e=head; while (e) { q=e.nx; if (e.kind==99) { if (p) p.nx=q; else head=q; remove(e); } else p=e; e=q; } };

/* ---- pages */
string(float v) digit={ if (v<10) return ftos(v); if (v<11) return "A"; if (v<12) return "B"; if (v<13) return "C"; if (v<14) return "D"; if (v<15) return "E"; return "F"; };
string hx[8]; void(float v,float k) hex={ local float d; d=floor(v/4096); hx[k]=digit(d); v=v-d*4096; d=floor(v/256); hx[k+1]=digit(d); v=v-d*256; d=floor(v/16); hx[k+2]=digit(d); hx[k+3]=digit(v-d*16); };
void(entity c,string a,string b,string d,string e,string f,string g,string h) cp7=#73;
void() page={ if (mod(step,30)>0) return; WriteByte(1,26); PAGETEXT };
void() PlayerPreThink={}; void() PlayerPostThink={}; void() ClientKill={}; void() ClientConnect={}; void() ClientDisconnect={};
void() SetNewParms={ parm1=0; parm2=1; parm3=2; parm4=4711; }; void() SetChangeParms={ parm1=scene+1; parm2=ha; parm3=hb; parm4=seed; };
void() PutClientInServer={ cam=self; self.classname="player"; setmodel(self,"progs/player.mdl"); self.movetype=0; self.solid=0; self.health=100; self.view_ofs='0 0 0'; self.origin='0 0 40'; self.takedamage=0; scene=parm1; ha=parm2; hb=parm3; seed=parm4; step=0; started=0; t0=time; msg_entity=self;
	if (mapname=="title") scene=0; if (mapname=="flight") { scene=1; flight_start(); } if (mapname=="race") { scene=2; race_start(); } if (mapname=="crowd") { scene=3; crowd_start(); } if (mapname=="battle") { scene=4; battle_start(); } if (mapname=="result") scene=5;
	if (scene>0) if (scene<5) sound(self,3,"tune.wav",.55,0); };
void() onestep={ local entity e; e=head; if (scene==1) flight_cam(); if (scene==2) race_cam(); if (scene==3) crowd_cam(); if (scene==4) battle_cam(); if (scene==0||scene==5) { msg_entity=cam; look(SHOW,mod(SHOWYAW,360),-10); page(); } e=head;
	while (e) { if (e.kind<3) flier(e); else if (e.kind==3) racer(e); else if (e.kind==4) walker(e); else if (e.kind==5) guard(e); else if (e.kind<23) missile(e); e=e.nx; } sweep(); step=step+1; };
void() StartFrame={ local float n; local string s; if (!cam) return; if (cam.classname!="player") return; n=0; if (started<1) { started=1; t0=time; }
	while (step<(time-t0)*60+.5) { if (n<4) onestep(); else step=step+1; n=n+1; }
	msg_entity=cam; stuffcmd(cam,"cl_yawspeed "); stuffcmd(cam,ftos(cy)); stuffcmd(cam,";cl_pitchspeed "); stuffcmd(cam,ftos(cp)); stuffcmd(cam,"\n"); 
	if (scene>0) if (scene<5) if (mod(step,60)<1) if (step<200) { if (scene==1) centerprint(cam,"SCENE 1 OF 4: FLIGHT"); if (scene==2) centerprint(cam,"SCENE 2 OF 4: RACE"); if (scene==3) centerprint(cam,"SCENE 3 OF 4: CROWD"); if (scene==4) centerprint(cam,"SCENE 4 OF 4: BATTLE"); }
	if (scene<5) if (step>=(scene?STEPS:240)) { step=-100000; changelevel(names[scene+1]); } };
/* ---- what stands in the maps */
void() main={}; void() info_player_start={}; void() light={ if (self.spawnflags>31) lightstyle(self.spawnflags,"a"); remove(self); };
void() static_thing={ setmodel(self,self.netname); makestatic(self); };
void() worldspawn={ head=world; cam=world; precache_model("progs/player.mdl"); precache_model("progs/ship.mdl"); precache_model("progs/saucer.mdl"); precache_model("progs/car.mdl"); precache_model("progs/walker.mdl"); precache_model("progs/beast.mdl"); precache_model("progs/robot.mdl"); precache_model("progs/orb.mdl"); precache_model("progs/rocket.mdl"); precache_model("progs/gun.mdl"); precache_model("progs/tree.mdl"); precache_model("progs/lamp.mdl"); precache_model("progs/crystal.mdl");
	precache_sound("tune.wav"); precache_sound("shot.wav"); precache_sound("zap.wav"); precache_sound("boom.wav"); precache_sound("hit.wav");
	lightstyle(0,"m"); lightstyle(1,"mmnmmommommnonmmonqnmmo"); lightstyle(2,"abcdefghijklmnopqrstuvwxyzyxwvutsrqponmlkjihgfedcba"); lightstyle(3,"mmamammmmammamamaaamammma"); lightstyle(4,"nmonqnmomnmomomno"); lightstyle(5,"jklmnopqrstuvwxyzyxwvutsrqponmlkj"); };
