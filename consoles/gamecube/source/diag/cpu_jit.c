/* DIAGNOSTIC ONLY - not part of the PurMark score.
   CPU/JIT integer workload: tight arithmetic, no GX drawing beyond present. */
#include "diag_common.h"

int main(void)
{
	diag_start();
	unsigned h = 2166136261u;
	unsigned acc = 1;
	for (unsigned frame = 0; frame < 600; frame++) {
		for (unsigned i = 0; i < 20000; i++) {
			acc = acc * 1664525u + 1013904223u;
			acc ^= acc >> 13;
			h = diag_mix(h, &acc, 4);
		}
		diag_present();
	}
	diag_finish(h, 600);
	return 0;
}
