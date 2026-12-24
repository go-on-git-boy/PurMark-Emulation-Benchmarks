/* bands.h : computers with three planes: the picture is in one, the other two choose one of four pairs of colours for each part of the way down */
enum { K0,BL,RE,MA,GR,CY,YE,WH };
static const u8 BANDS[5][16]={ /* lines and pair, 0 at the end */ {52,2, 20,1, 44,0, 44,3, 12,0, 0}, {40,2, 24,1, 40,0, 56,3, 12,0, 0}, {70,2, 26,1, 14,1, 30,0, 20,3, 12,0, 0}, {30,2, 40,1, 34,0, 56,3, 12,0, 0}, {12,0, 160,1, 0} };
static const u8 PAPER[5][4]={ {K0,BL,BL,K0}, {K0,CY,CY,K0}, {K0,GR,CY,K0}, {K0,K0,K0,K0}, {BL,BL,BL,BL} };
static const u8 INK[5][4]={ {YE,CY,WH,GR}, {YE,MA,BL,GR}, {WH,K0,RE,YE}, {WH,CY,BL,YE}, {YE,WH,WH,WH} };
