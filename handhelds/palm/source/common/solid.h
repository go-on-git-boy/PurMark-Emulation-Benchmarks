/* solid.h : colours for computers with 16 or more of them. A colour is two of the sixteen, a*16+b, shown side by side or mixed */
enum { K_,W_,R_,Y_,B_,O_,g_,G_,a_,l_,n_,s_,m_,d_,p_,c_ };
#define Q(a,b) ((a)*16+(b))
enum { C_BLACK=0,C_GRID=Q(W_,W_),C_SHIP=0,C_RIDGE=Q(g_,g_),C_BAR=Q(Y_,Y_),C_HILL=Q(g_,G_),C_HILL2=Q(g_,d_),C_GRASS1=Q(g_,G_),C_GRASS2=Q(G_,G_),C_EDGE1=Q(R_,R_),C_EDGE2=Q(W_,W_),C_ROAD=Q(a_,a_),C_MARK=Q(W_,W_),C_AIR=Q(s_,s_),C_TOP=Q(G_,G_),C_BLOCK=Q(n_,n_),C_CEIL=Q(K_,d_),C_FLOOR=Q(K_,a_),C_WALL1=Q(R_,R_),C_WALL2=Q(B_,B_),C_WALL3=Q(g_,g_),C_WALL4=Q(R_,K_),C_WALL5=Q(B_,K_),C_WALL6=Q(g_,K_),C_T0=Q(W_,W_),C_T1=Q(Y_,Y_),C_T2=Q(s_,s_),C_T3=Q(G_,G_),C_T4=Q(R_,R_) };
#ifdef GAME
#ifndef FILL_
#define FILL_(a,b,c) { s16 q=a; gc=c; for (;q<=(b);++q) { gy=q; row(); } }
#endif
static const u8 LANDC[8]={Q(K_,g_),Q(g_,g_),Q(g_,a_),Q(g_,G_),Q(n_,G_),Q(G_,G_),Q(G_,l_),Q(G_,Y_)};
static const u8 SHIPC[3][2]={{Q(R_,R_),Q(R_,O_)},{Q(B_,B_),Q(B_,s_)},{Q(Y_,Y_),Q(Y_,O_)}};
static void sky(u8 k) { static const u8 S[8]={Q(d_,d_),Q(d_,m_),Q(m_,m_),Q(m_,m_),Q(m_,s_),Q(s_,s_),Q(s_,s_),Q(s_,W_)}; s16 h=k==1?PH-RL:k==2?Y(97):k==3?0:Y(95),y; for (y=0;y<h;) { s16 a=y; u8 i=y*12/PH,c=S[i>7?7:i]; while (++y<h&&S[y*12/PH>7?7:y*12/PH]==c); FILL_(a,y-1,c); } }
static void page(void) { for (gy=0;gy<PH+HUDH;++gy) { gc=gy<PH/8?Q(d_,d_):0; row(); } }
#endif
#define SKY(k) sky(k)
#define PAGE() page()
