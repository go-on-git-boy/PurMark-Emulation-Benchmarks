/* DIAGNOSTIC ONLY - not part of the PurMark score.
   Floating-point workload: single and double arithmetic, converts. */
#include "diag_common.h"

int main(void)
{
	diag_start();
	unsigned h = 2166136261u;
	float a = 1.25f, b = 0.75f;
	double d = 1.0001;
	for (unsigned frame = 0; frame < 600; frame++) {
		for (unsigned i = 0; i < 8000; i++) {
			a = a * 1.0001f + b * 0.999f;
			b = b * 0.9997f + 0.0003f;
			d = d * 1.00001 + (double)a;
			int ia = (int)a;
			float back = (float)ia;
			h = diag_mix(h, &a, 4);
			h = diag_mix(h, &back, 4);
			h = diag_mix(h, &d, 8);
		}
		diag_present();
	}
	diag_finish(h, 600);
	return 0;
}
