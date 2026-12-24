/* cd.h : the CD unit while the game plays: music from the disc, a film from the disc, a noise from its own sound chip */
static u8 od[10]; static u16 film_left; static u32 film_lba; u16 film_to; void film_sector(void);
static u8 fon,fhalf,fbuf,fpart,fin_; static u16 fdone,film_fps; static u8 fpal; /* the film: running, which half of a picture, which of the two places, pictures done */
#define PH (P8(0x1800)&0xF8)
static void cd_put(u8 v) { while (PH!=0xD0); P8(0x1801)=v; P8(0x1802)|=0x80; while (P8(0x1800)&0x40); P8(0x1802)&=0x7F; }
static u8 cd_ack(void) { u8 v=P8(0x1801); P8(0x1802)|=0x80; while (P8(0x1800)&0x40); P8(0x1802)&=0x7F; return v; }
static void cd_reset(void) { volatile u16 k; P8(0x1804)|=2; for (k=0;k<400;k++); P8(0x1804)&=0xFD; for (k=0;k<400;k++); P8(0x1802)=0; }
static void cd_order(u8 n) { u8 i; if (P8(0x1800)&0x80) cd_reset(); P8(0x1801)=0x81; P8(0x1800)=0x81; for (i=0;i<n;i++) cd_put(od[i]); }
static void cd_end(void) { while (PH!=0xD8); cd_ack(); while (PH!=0xF8); cd_ack(); while (P8(0x1800)&0x80); }
static void lba(u8 at,u32 v) { od[at]=(u8)(v>>16); od[at+1]=(u8)(v>>8); od[at+2]=(u8)v; }
static void none(u8 a,u8 b) { u8 i; for (i=0;i<10;i++) od[i]=0; od[0]=a; od[1]=b; }
/* music from one place on the disc to another, in 75ths of a second */
static void cd_play(u16 from,u16 to) { none(0xD8,0); lba(3,MUSIC+from); cd_order(10); cd_end(); none(0xD9,3); lba(3,MUSIC+to); cd_order(10); cd_end(); }
static void cd_quiet(void) { none(0xDA,0); cd_order(10); cd_end(); }
#define AT(tick) ((u16)((u32)(tick)*5/4))
static void disc_page(void) { if (!fin_) { fin_=1; if (PART<0) cd_play(0,AT(240+2*630)); } }
/* The sound chip has 64 KB of its own. In CROWD the drive fills one half with 16 sectors of the film by itself while the game shows the other half; else the noise lies there */
static void adp_at(u16 a) { P8(0x1808)=(u8)a; P8(0x1809)=a>>8; }
static void bang_in(u8 bank,u16 at,u16 n) { const u8* p=(const u8*)(0x4000+at); P8(0x180D)=0x80; P8(0x180D)=0; adp_at(0); P8(0x180D)=3; P8(0x180D)=0; window(bank+BASE+4); while (n--) { while (P8(0x180C)&4); P8(0x180A)=*p++; } while (P8(0x180C)&4); P8(0x180E)=14; P8(0x180F)=0; }
#define BANG_N_(a,b,c) c
#define BANG_N(...) BANG_N_(__VA_ARGS__)
static u8 fread_,fhalves,fsec; static u16 fhave;
static void film_more(void) { none(8,0); lba(1,film_lba); od[4]=16; cd_order(6); P8(0x180B)=2; fread_=1; film_lba+=16; film_left-=16; }
static void film_start(void) { film_lba=FILM; film_left=FILMS*2; fhalf=fbuf=fpart=fpal=fsec=fread_=fhalves=0; fhave=0; fdone=0; P8(0x180D)=0x80; P8(0x180D)=0; adp_at(0); P8(0x180D)=3; P8(0x180D)=0; adp_at(0); P8(0x180D)=0x0C; P8(0x180D)=0; fsec=P8(0x180A); fsec=0; fon=1; film_more(); }
static void film_stop(void) { if (fon) { P8(0x180B)=0; if (P8(0x1800)&0x80) cd_reset(); fon=0; } bang_in(BANG); }
static void disc_scene(u8 n) { u8 i; if (n<3) { DI; for (i=0;i<6;i++) { P8(0x800)=i; P8(0x804)=0x80; } EI; }
	if (n==2) { cd_quiet(); film_start(); }
	else if (n==3) { film_stop(); if (PART<0) cd_play(AT(240+3*630),AT(3360)); } else if (PART>=0) cd_play(AT(240+n*630),AT(240+n*630+630)); }
/* the squares of the screen the film is shown on: 16 by 8 in the middle, a dark frame */
#define FX 8
static u16 rowe_[16];
static void film_squares(u8 b) { u8 x,y; u16 e=(u16)(768+((u16)b<<7))|0x1000,a=FX; for (y=0;y<8;y++) { for (x=0;x<16;x++) rowe_[x]=e++; DI; VDC(0)=0; VDC(2)=(u8)a; VDC(3)=a>>8; VDC(0)=2; copy((const u8*)rowe_,32); EI; a+=32; } }
static void film_colours_(u8 bank,u16 at,u16 n,u8 k) { (void)n; pal_(bank,at+((u16)k<<5),32,16); }
#define film_colours(k) film_colours_x(FILMPAL,k)
#define film_colours_x(...) film_colours_(__VA_ARGS__)
static void film_in(void) { u8 i; static const u8 z[32]={0}; for (i=0;i<128;i++) { DI; VDC(0)=0; VDC(2)=(u8)(i<<4); VDC(3)=0x30+(i>>4); VDC(0)=2; copy(z,32); EI; } film_colours(0); film_squares(0); for (i=0;i<8;i++) { put_ent(FX-1,i,257); put_ent(FX+16,i,257); } for (i=FX-1;i<FX+17;i++) put_ent(i,8,257); fbuf=1; }
/* after every picture of the game: one sector, which is half a picture of the film */
static void film(void) { if (!fon) return;
	if (fread_&&PH==0xD8) { P8(0x180B)=0; cd_ack(); while (PH!=0xF8); cd_ack(); while (P8(0x1800)&0x80); fread_=0; fhalves++; fhave+=16; }
	if (!fread_&&fhalves<2&&film_left) film_more();
	if (!fhave) return; fhave--; film_to=0x3000+((u16)fbuf<<11)+(fhalf?0x400:0); film_sector(); if (++fsec==16) { fsec=0; fhalves--; }
	if (fhalf^=1) return; if (++fpart==41) { fpart=1; film_colours(++fpal); } film_squares(fbuf); fbuf^=1; fdone++; }
static void film_end(u16 ticks) { film_fps=(u16)((u32)fdone*600/(ticks+4)); }
static void noises(void) { static u8 rest; if (rest) rest--; if (bang) { if (!rest) { rest=14; P8(0x180D)=0x80; P8(0x180D)=0; adp_at(0); P8(0x180D)=0x0C; P8(0x180D)=0; adp_at(BANG_N(BANG)); P8(0x180D)=0x10; P8(0x180D)=0; P8(0x180D)=0x60; } bang=0; } }
/* what was loaded has to add up to nothing */
static u16 disc_sum; static void disc_in(void) { u8 b; P8(0x1802)=0; bang_in(BANG);
	for (b=0;b<BANKS;b++) { const u16* p=(const u16*)0x4000; u16 s=0; window(BASE+b); do s+=*p++; while (p!=(const u16*)0x6000); disc_sum+=s; } }
