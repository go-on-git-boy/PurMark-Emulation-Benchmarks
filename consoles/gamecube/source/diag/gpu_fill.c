/* DIAGNOSTIC ONLY - not part of the PurMark score.
   GPU fill workload: large quads covering the EFB. */
#include "diag_common.h"

int main(void)
{
	diag_start();
	GX_ClearVtxDesc();
	GX_SetVtxDesc(GX_VA_POS, GX_DIRECT);
	GX_SetVtxAttrFmt(GX_VTXFMT0, GX_VA_POS, GX_POS_XYZ, GX_F32, 0);
	unsigned h = 2166136261u;
	for (unsigned frame = 0; frame < 600; frame++) {
		for (unsigned i = 0; i < 24; i++) {
			float z = -1.0f - (float)i * 0.01f;
			GX_Begin(GX_QUADS, GX_VTXFMT0, 4);
			GX_Position3f32(-1.0f, -1.0f, z);
			GX_Position3f32(1.0f, -1.0f, z);
			GX_Position3f32(1.0f, 1.0f, z);
			GX_Position3f32(-1.0f, 1.0f, z);
			GX_End();
		}
		h = diag_mix(h, &frame, 4);
		diag_present();
	}
	diag_finish(h, 600);
	return 0;
}
