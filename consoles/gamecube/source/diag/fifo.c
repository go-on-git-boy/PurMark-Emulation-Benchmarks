/* DIAGNOSTIC ONLY - not part of the PurMark score.
   FIFO workload: many small GX command batches. */
#include "diag_common.h"

int main(void)
{
	diag_start();
	GX_ClearVtxDesc();
	GX_SetVtxDesc(GX_VA_POS, GX_DIRECT);
	GX_SetVtxAttrFmt(GX_VTXFMT0, GX_VA_POS, GX_POS_XYZ, GX_F32, 0);
	unsigned h = 2166136261u;
	for (unsigned frame = 0; frame < 600; frame++) {
		for (unsigned i = 0; i < 400; i++) {
			float x = (float)(i & 31) * 8.0f;
			GX_Begin(GX_TRIANGLES, GX_VTXFMT0, 3);
			GX_Position3f32(x, 10.0f, -1.0f);
			GX_Position3f32(x + 6.0f, 10.0f, -1.0f);
			GX_Position3f32(x, 16.0f, -1.0f);
			GX_End();
			h = diag_mix(h, &i, 4);
		}
		diag_present();
	}
	diag_finish(h, 600);
	return 0;
}
