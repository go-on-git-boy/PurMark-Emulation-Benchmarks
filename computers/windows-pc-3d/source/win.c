/* the stage in Windows 95 and later: a window with OpenGL 1.1, sound by waveOut, the clock */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <mmsystem.h>
#include "g.h"
#include "gl.c"
static HWND win; static HDC dc; static double per_us; static volatile LONG playing=1; static char name[40];
u32 stage_time(void) { LARGE_INTEGER t; QueryPerformanceCounter(&t); { double x=(double)t.QuadPart*per_us; static double first; if (first==0) first=x-1; x-=first; while (x>=4294967296.0) { first+=4294967296.0; x-=4294967296.0; } return (u32)x; } }
static void messages(void) { MSG m; while (PeekMessageA(&m,0,0,0,PM_REMOVE)) { if (m.message==WM_QUIT) { playing=0; Sleep(50); ExitProcess(0); } TranslateMessage(&m); DispatchMessageA(&m); } }
void stage_idle(void) { messages(); Sleep(1); }
const char* stage_name(void) { return name; }
void stage_show(void) { SwapBuffers(dc); glFinish(); messages(); }
static LRESULT CALLBACK proc(HWND w,UINT m,WPARAM a,LPARAM b) { if (m==WM_DESTROY||(m==WM_KEYDOWN&&a==VK_ESCAPE)) { PostQuitMessage(0); return 0; } if (m==WM_SETCURSOR&&LOWORD(b)==HTCLIENT) { SetCursor(0); return 1; } if (m==WM_ERASEBKGND) return 1; return DefWindowProcA(w,m,a,b); }
/* 8 pieces of 23 ms, each filled again as soon as it has been heard */
static DWORD WINAPI sound(LPVOID x) { static s16 data[8][1024]; static WAVEHDR h[8]; WAVEFORMATEX f={WAVE_FORMAT_PCM,2,22050,88200,4,16,0}; HWAVEOUT o; int i; (void)x; if (waveOutOpen(&o,WAVE_MAPPER,&f,0,0,CALLBACK_NULL)) return 0; for (i=0;i<8;++i) { h[i].lpData=(LPSTR)data[i]; h[i].dwBufferLength=2048; waveOutPrepareHeader(o,&h[i],sizeof h[i]); h[i].dwFlags|=WHDR_DONE; } for (i=0;playing;) { if (h[i].dwFlags&WHDR_DONE) { game_sound(data[i],512); h[i].dwFlags&=~WHDR_DONE; waveOutWrite(o,&h[i],sizeof h[i]); i=(i+1)&7; } else Sleep(4); } waveOutReset(o); return 0; }
static void sorry(const char* t) { MessageBoxA(0,t,"PC 3D Benchmark",MB_OK|MB_ICONSTOP); ExitProcess(1); }
void start(void) { static WNDCLASSA c; static PIXELFORMATDESCRIPTOR p; RECT r={0,0,640,480}; DWORD id; int n; LARGE_INTEGER q; const char* s; HINSTANCE me=GetModuleHandleA(0); DWORD style=WS_CAPTION|WS_SYSMENU|WS_MINIMIZEBOX|WS_CLIPCHILDREN|WS_CLIPSIBLINGS;
	QueryPerformanceFrequency(&q); per_us=1000000.0/(double)q.QuadPart; timeBeginPeriod(1); c.style=CS_OWNDC; c.lpfnWndProc=proc; c.hInstance=me; c.lpszClassName="PC3D"; RegisterClassA(&c); AdjustWindowRect(&r,style,0); n=GetSystemMetrics(SM_CXSCREEN)-(r.right-r.left); id=GetSystemMetrics(SM_CYSCREEN)-(r.bottom-r.top); win=CreateWindowA("PC3D","PC 3D Benchmark",style,n>0?n/2:0,(int)id>0?(int)id/2:0,r.right-r.left,r.bottom-r.top,0,0,me,0); if (!win) sorry("The window could not be opened."); dc=GetDC(win);
	p.nSize=sizeof p; p.nVersion=1; p.dwFlags=PFD_DRAW_TO_WINDOW|PFD_SUPPORT_OPENGL|PFD_DOUBLEBUFFER; p.iPixelType=PFD_TYPE_RGBA; p.cColorBits=24; p.cDepthBits=24; n=ChoosePixelFormat(dc,&p); if (!n||!SetPixelFormat(dc,n,&p)) sorry("No picture format for OpenGL was found."); { HGLRC g=wglCreateContext(dc); if (!g||!wglMakeCurrent(dc,g)) sorry("OpenGL could not be started."); }
	ShowWindow(win,SW_SHOW); s=glGetString(0x1F01); for (n=0;n<36&&s&&s[n];++n) name[n]=s[n]>='a'&&s[n]<='z'?s[n]-32:s[n]; messages(); gl_open(); CreateThread(0,0,sound,0,0,&id); game(); for (;;) stage_idle(); }
