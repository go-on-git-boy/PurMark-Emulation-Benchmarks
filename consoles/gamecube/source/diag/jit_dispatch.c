/* DIAGNOSTIC ONLY - not part of the PurMark score.
   JIT transitions / dispatch: many short functions and indirect calls. */
#include "diag_common.h"

static unsigned f0(unsigned x) { return x + 1; }
static unsigned f1(unsigned x) { return x * 3u + 1; }
static unsigned f2(unsigned x) { return x ^ 0x9e3779b9u; }
static unsigned f3(unsigned x) { return (x << 5) | (x >> 27); }
static unsigned f4(unsigned x) { return x - 7u; }
static unsigned f5(unsigned x) { return x + (x >> 3); }
static unsigned f6(unsigned x) { return ~x; }
static unsigned f7(unsigned x) { return x * x + 1; }

int main(void)
{
	diag_start();
	unsigned (*tab[8])(unsigned) = {f0, f1, f2, f3, f4, f5, f6, f7};
	unsigned h = 2166136261u;
	unsigned x = 1;
	for (unsigned frame = 0; frame < 600; frame++) {
		for (unsigned i = 0; i < 30000; i++) {
			x = tab[x & 7](x);
			h = diag_mix(h, &x, 4);
		}
		diag_present();
	}
	diag_finish(h, 600);
	return 0;
}
