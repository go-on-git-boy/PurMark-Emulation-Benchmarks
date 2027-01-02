/* DIAGNOSTIC ONLY - not part of the PurMark score.
   Texture decode and memory-copy workload. */
#include "diag_common.h"

static unsigned char tex[64 * 64 * 2] __attribute__((aligned(32)));
static unsigned char copybuf[64 * 64 * 2] __attribute__((aligned(32)));

int main(void)
{
	diag_start();
	unsigned h = 2166136261u;
	for (unsigned i = 0; i < sizeof tex; i++)
		tex[i] = (unsigned char)(i * 13u);
	DCFlushRange(tex, sizeof tex);
	GXTexObj obj;
	GX_InitTexObj(&obj, tex, 64, 64, GX_TF_RGB565, GX_CLAMP, GX_CLAMP, GX_FALSE);
	for (unsigned frame = 0; frame < 600; frame++) {
		GX_LoadTexObj(&obj, GX_TEXMAP0);
		memcpy(copybuf, tex, sizeof tex);
		for (unsigned i = 0; i < sizeof copybuf; i += 64)
			copybuf[i] ^= (unsigned char)frame;
		DCFlushRange(copybuf, sizeof copybuf);
		h = diag_mix(h, copybuf, 256);
		diag_present();
	}
	diag_finish(h, 600);
	return 0;
}
