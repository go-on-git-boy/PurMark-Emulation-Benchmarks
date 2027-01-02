/* Shared start for diagnostic-only GameCube DOLs.
   These programs are not part of the PurMark score and do not use the PurMark scenes. */
#ifndef DIAG_COMMON_H
#define DIAG_COMMON_H
#include <gccore.h>
#include <malloc.h>
#include <string.h>
#include <stdio.h>

#define DIAG_LABEL "DIAGNOSTIC ONLY - not part of the PurMark score"

static volatile unsigned diag_ticks;
static void diag_vb(unsigned n) { (void)n; diag_ticks++; }
static GXRModeObj *diag_rm;
static void *diag_xfb[2];
static int diag_cur;

static unsigned diag_mix(unsigned h, const void *p, unsigned n)
{
	const unsigned char *b = p;
	for (unsigned i = 0; i < n; i++)
		h = (h ^ b[i]) * 16777619u;
	return h;
}

static void diag_start(void)
{
	VIDEO_Init();
	diag_rm = VIDEO_GetPreferredMode(NULL);
	for (int i = 0; i < 2; i++) {
		diag_xfb[i] = MEM_K0_TO_K1(SYS_AllocateFramebuffer(diag_rm));
		VIDEO_ClearFrameBuffer(diag_rm, diag_xfb[i], COLOR_BLACK);
	}
	VIDEO_Configure(diag_rm);
	VIDEO_SetNextFramebuffer(diag_xfb[0]);
	VIDEO_SetBlack(FALSE);
	VIDEO_SetPreRetraceCallback(diag_vb);
	VIDEO_Flush();
	VIDEO_WaitVSync();
	void *fifo = memalign(32, 256 * 1024);
	memset(fifo, 0, 256 * 1024);
	GX_Init(fifo, 256 * 1024);
	GX_SetViewport(0, 0, diag_rm->fbWidth, diag_rm->efbHeight, 0, 1);
	GX_SetDispCopySrc(0, 0, diag_rm->fbWidth, diag_rm->efbHeight);
	GX_SetDispCopyDst(diag_rm->fbWidth, diag_rm->xfbHeight);
	GX_SetCopyClear((GXColor){0, 0, 0, 255}, GX_MAX_Z24);
}

static void diag_present(void)
{
	diag_cur ^= 1;
	GX_DrawDone();
	GX_CopyDisp(diag_xfb[diag_cur], GX_TRUE);
	VIDEO_SetNextFramebuffer(diag_xfb[diag_cur]);
	VIDEO_Flush();
	VIDEO_WaitVSync();
}

/* Result lives in memory so a host can read it: "DIAG", checksum, frames. */
static volatile unsigned diag_mark[4];
static void diag_finish(unsigned check, unsigned frames)
{
	diag_mark[0] = 0x44494147u; /* DIAG */
	diag_mark[1] = check;
	diag_mark[2] = frames;
	diag_mark[3] = diag_ticks;
	DCFlushRange((void *)diag_mark, sizeof diag_mark);
	for (;;)
		VIDEO_WaitVSync();
}
#endif
