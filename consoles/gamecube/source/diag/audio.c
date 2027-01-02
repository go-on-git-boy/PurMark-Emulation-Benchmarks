/* DIAGNOSTIC ONLY - not part of the PurMark score.
   Audio workload: DSP DMA callback filling a stereo ring. */
#include "diag_common.h"

static short ring[2][1024 * 2] __attribute__((aligned(32)));
static int side;
static volatile unsigned cb_count;

static void fill(short *out)
{
	for (int i = 0; i < 1024; i++) {
		short s = (short)((i * 32) & 0x7fff);
		out[i * 2] = s;
		out[i * 2 + 1] = (short)-s;
	}
}

static void next(void)
{
	AUDIO_InitDMA((unsigned)ring[side], sizeof ring[0]);
	side ^= 1;
	fill(ring[side]);
	DCFlushRange(ring[side], sizeof ring[0]);
	cb_count++;
}

int main(void)
{
	diag_start();
	AUDIO_Init(NULL);
	AUDIO_SetDSPSampleRate(AI_SAMPLERATE_32KHZ);
	AUDIO_RegisterDMACallback(next);
	fill(ring[0]);
	DCFlushRange(ring[0], sizeof ring[0]);
	AUDIO_InitDMA((unsigned)ring[0], sizeof ring[0]);
	AUDIO_StartDMA();
	unsigned h = 2166136261u;
	for (unsigned frame = 0; frame < 600; frame++) {
		h = diag_mix(h, (void *)&cb_count, 4);
		diag_present();
	}
	AUDIO_StopDMA();
	diag_finish(h, 600);
	return 0;
}
