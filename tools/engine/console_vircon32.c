// console_vircon32.c : PurMark Emulation Benchmarks for Vircon32. The four scenes of the Dreamcast version, its own figures, backdrops and grounds (make_vircon32.py).
// For each of the 600 steps of a scene the cartridge holds what is drawn where; the console's picture chip draws it, 60 new pictures a second.
// The processor runs the game's rules (those of logic.h, written in Vircon32 C below), the check number comes from them. PolyForm Noncommercial 1.0.0
#include "video.h"
#include "audio.h"
#include "time.h"
#include "data.h"
#define SLOT 630
#define SETUP 12
#define TITLE_FRAMES 240
#define SCRATCH 4095
#define WHITE 4064

// ---- the game's rules: sparks that push each other away, 24 springs, the shaking of the beat. Whole numbers only; 16 bit numbers are kept in whole words
#define NB 10
int rs, step, ck, ch, part, fall, bounce, shake, cnt, turn, beat;
int[NB] X; int[NB] Y; int[NB] VX; int[NB] VY; int[NB] life; int[24] sp; int[24] sv;
int s16of( int v ) { v &= 0xFFFF; if( v >= 0x8000 ) v -= 0x10000; return v; }
int sar( int v, int n ) { if( v >= 0 ) return v >> n; return ~((~v) >> n); }
int rnd() { rs ^= (rs << 7) & 0xFFFF; rs ^= rs >> 9; rs ^= (rs << 8) & 0xFFFF; return rs & 255; }
void logic_start( int k )
{
    part = k; step = 0;
    if( k == 0 ) rs = 0x1D35; if( k == 1 ) rs = 0x7A4B; if( k == 2 ) rs = 0xC0D7; if( k == 3 ) rs = 0x5E19;
    shake = 0;
    for( int i = 0; i < NB; ++i ) { life[ i ] = 0; X[ i ] = 0; Y[ i ] = 0; VX[ i ] = 0; VY[ i ] = 0; }
    for( int i = 0; i < 24; ++i ) { sp[ i ] = (i - 12) * 200; sv[ i ] = 0; }
}
void born( int i )
{
    int a = rnd(); int b = rnd(); int xh, yh, vy;
    if( part == 3 ) life[ i ] = 70; else life[ i ] = 120;
    VX[ i ] = (((b & 63) - 32) * 4) & 0xFFFF;
    if( part == 0 ) { if( a < 160 ) xh = a; else xh = a - 128; yh = 20 + (b >> 1); vy = -20; }
    else if( part == 1 ) { if( a & 1 ) xh = 40 + (b & 31); else xh = 100 + (b & 31); yh = 120 + (a >> 2); vy = -200 - a; }
    else if( part == 2 ) { xh = 30 + (a >> 1); yh = 50 + (b >> 1); vy = 0; }
    else { xh = 24 + (a & 3) * 36 + (b & 7); yh = 176; vy = -500 - (b << 1); }
    X[ i ] = (xh & 255) << 8; Y[ i ] = (yh & 255) << 8; VY[ i ] = vy & 0xFFFF;
}
void sparks_move()
{
    for( int i = NB - 1; i >= 0; --i )
    {
        if( !life[ i ] ) continue;
        --life[ i ];
        X[ i ] = (X[ i ] + VX[ i ]) & 0xFFFF; Y[ i ] = (Y[ i ] + VY[ i ]) & 0xFFFF;
        int a = (VY[ i ] + fall) & 0xFFFF;
        if( (Y[ i ] >> 8) >= 215 ) { if( bounce && !(a & 0x8000) ) a = (-(a >> 1)) & 0xFFFF; else life[ i ] = 0; }
        VY[ i ] = a;
        if( (X[ i ] >> 8) >= 159 ) life[ i ] = 0;
    }
}
void logic()
{
    int every = 10; if( part == 1 ) every = 6; if( part == 3 ) every = 9;
    cnt = (cnt + 1) & 255;
    if( cnt >= every || step == 0 ) { cnt = 0; for( int i = 0; i < NB; ++i ) if( !life[ i ] ) { born( i ); break; } }
    fall = -1; if( part == 1 ) fall = 9; if( part == 2 ) fall = 0; if( part == 3 ) fall = 14;
    bounce = part & 1; sparks_move();
    if( step == 0 ) turn = 0; else { ++turn; if( turn >= NB ) turn = 0; }
    int i = turn;
    if( life[ i ] )
    {
        int x = X[ i ] >> 8; int y = Y[ i ] >> 8; int vx = 0; int vy = 0;
        for( int j = 0; j < NB; ++j )
        {
            if( j == i || !life[ j ] ) continue;
            int d = ((X[ j ] >> 8) - x) & 255; if( ((d + 20) & 255) > 40 ) continue; if( d > 127 ) d -= 256; vx = s16of( vx - d );
            d = ((Y[ j ] >> 8) - y) & 255; if( ((d + 40) & 255) > 80 ) continue; if( d > 127 ) d -= 256; vy = s16of( vy - d );
        }
        VX[ i ] = (VX[ i ] + vx) & 0xFFFF; VY[ i ] = (VY[ i ] + vy) & 0xFFFF;
    }
    int d = 40; if( part == 3 ) d = 15; if( part == 1 ) d = 20;
    if( step == 0 ) beat = 0;
    if( !beat ) { shake = 255; beat = d; }
    beat = (beat - 1) & 255;
    shake -= shake >> 3;
    int j = (step & 3) * 6;
    for( int n = 0; n < 6; ++n )
    {
        int e = sp[ j ]; int vx = sv[ j ]; int prev = j - 1; if( !j ) prev = 23;
        vx = s16of( vx - sar( vx, 4 ) ); vx = s16of( vx - sar( e, 6 ) ); e = s16of( e - sp[ prev ] );
        if( e < 128 && e > -128 ) { if( e < 0 ) vx = s16of( vx - 24 ); else vx = s16of( vx + 24 ); }
        vx = s16of( vx + (rnd() & 15) - 8 );
        sv[ j ] = vx; sp[ j ] = s16of( sp[ j ] + vx );
        ++j;
    }
    int r = (ck << 1) | (ck >> 15); ck = (r + X[ i ] + sp[ j - 1 ]) & 0xFFFF;
    r = (ch << 1) | (ch >> 15); ch = (r ^ Y[ i ] ^ sv[ j - 1 ] ^ shake) & 0xFFFF;
    ++step;
}

// ---- drawing
void point( int x, int y )
{
    asm { "mov R0, {x}" "out GPU_DrawingPointX, R0" "mov R0, {y}" "out GPU_DrawingPointY, R0" "out GPU_Command, GPUCommand_DrawRegion" }
}
void rect( int x, int y, int w, int h, int color )    // a plain box, from the white block beside the letters
{
    select_texture( FONT_TEX ); select_region( WHITE ); set_multiply_color( color );
    set_drawing_scale( w, h ); draw_region_zoomed_at( x, y ); set_multiply_color( color_white );
}
void pieces( int at, int n, int dx, int dy )
{
    int tex = -1;
    int* p = &D[ at ];
    for( ; n > 0; --n )
    {
        int which = p[ 0 ]; int where = p[ 1 ]; p += 2;
        if( (which >> 16) != tex ) { tex = which >> 16; select_texture( tex ); }
        select_region( which & 0xFFFF );
        point( (where >> 16) - 4096 + dx, (where & 0xFFFF) - 4096 + dy );
    }
}
void bent( int at, int where, int off, int* bend )    // a whole picture, each line shifted by its own share of off
{
    int* p = &D[ at ]; int u = p[ 1 ]; int v = p[ 2 ]; int w = p[ 3 ]; int h = p[ 4 ];
    int x = (where >> 16) - 4096; int y = (where & 0xFFFF) - 4096 - 12 + p[ 5 ];    // the picture has 12 lines above the screen
    select_texture( p[ 0 ] ); select_region( SCRATCH );
    for( int r = 0; r < h; ++r )
    {
        int line = y + r; if( line < 0 || line >= 360 ) continue;
        define_region_topleft( u, v + r, u + w - 1, v + r );
        point( x + off * bend[ line ] / 256, line );
    }
}
void lines( int at, int n )    // the strings of BATTLE
{
    select_texture( FONT_TEX ); select_region( SCRATCH ); define_region_topleft( FONT_U + 3, FONT_V + 35, FONT_U + 3, FONT_V + 35 );
    int* p = &D[ at ];
    for( ; n > 0; --n )
    {
        set_multiply_color( p[ 4 ] );
        float len = p[ 1 ] / 16.0; float angle = p[ 2 ] / 10000.0; float wide = p[ 3 ] / 16.0;
        set_drawing_scale( len, wide ); set_drawing_angle( angle );
        draw_region_rotozoomed_at( ((p[ 0 ] >> 16) - 4096) / 16, ((p[ 0 ] & 0xFFFF) - 4096) / 16 );
        p += 5;
    }
    set_multiply_color( color_white );
}
void picture( int frames, int* bend, int k )
{
    int at = D[ frames + 2 * k ]; int n = D[ frames + 2 * k + 1 ];
    clear_screen( color_black );
    int* c = &D[ at ];
    for( ; n > 0; --n )
    {
        if( c[ 0 ] == 0 ) pieces( c[ 1 ], c[ 2 ], (c[ 3 ] >> 16) - 4096, (c[ 3 ] & 0xFFFF) - 4096 );
        else if( c[ 0 ] == 1 ) bent( c[ 1 ], c[ 2 ], c[ 3 ], bend );
        else if( c[ 0 ] == 2 ) lines( c[ 1 ], c[ 2 ] );
        else if( c[ 1 ] ) set_blending_mode( blending_add );
        else set_blending_mode( blending_alpha );
        c += 4;
    }
    set_blending_mode( blending_alpha );
    rect( 0, 0, 80, 360, color_black ); rect( 560, 0, 80, 360, color_black );    // the picture is 4:3, as the Dreamcast's
    rect( 455, 21, 84, 8, 0xFF08040C ); rect( 457, 23, 81 * (k + 1) / 600, 5, WORD1 );    // how far the scene is
}

// ---- words: 40 columns and 30 rows of 12 points over the picture
void text( int col, int row, int* s, int color )
{
    select_texture( FONT_TEX ); set_drawing_scale( 1.5, 1.5 );
    int x = 80 + col * 12;
    for( ; *s; ++s )
    {
        if( *s != 32 )
        {
            select_region( 4000 + *s - 32 );
            set_multiply_color( 0xFF08040C ); draw_region_zoomed_at( x + 2, row * 12 + 2 );
            set_multiply_color( color ); draw_region_zoomed_at( x, row * 12 );
        }
        x += 12;
    }
    set_multiply_color( color_white );
}
void middle( int row, int* s, int color ) { int n = 0; while( s[ n ] ) ++n; text( (40 - n) / 2, row, s, color ); }
void number( int right, int row, int v, int dot, int color )
{
    int[12] b; int i = 11; int n = 0; b[ 11 ] = 0;
    do { b[ --i ] = 48 + v % 10; v /= 10; ++n; if( n == dot ) b[ --i ] = 46; } while( v || n <= dot );
    text( right + i - 11, row, &b[ i ], color );
}
void hex( int col, int row, int v, int color )
{
    int[5] b; b[ 4 ] = 0;
    for( int i = 3; i >= 0; --i ) { int q = v & 15; if( q < 10 ) b[ i ] = 48 + q; else b[ i ] = 55 + q; v >>= 4; }
    text( col, row, b, color );
}

// ---- the run
int[6] report;    // what check.py reads: PMRK, 1, where the game is, check number, pictures a second x 10, lowest
int[4] fps10; int[4] low;
void put_report( int state )
{
    report[ 0 ] = 0x4B524D50;
    report[ 1 ] = 1 | (state << 8) | ((ch >> 8) << 16) | ((ch & 255) << 24);
    report[ 2 ] = (ck >> 8) | ((ck & 255) << 8) | ((fps10[ 0 ] >> 8) << 16) | ((fps10[ 0 ] & 255) << 24);
    report[ 3 ] = (fps10[ 1 ] >> 8) | ((fps10[ 1 ] & 255) << 8) | ((fps10[ 2 ] >> 8) << 16) | ((fps10[ 2 ] & 255) << 24);
    report[ 4 ] = (fps10[ 3 ] >> 8) | ((fps10[ 3 ] & 255) << 8) | (low[ 0 ] << 16) | (low[ 1 ] << 24);
    report[ 5 ] = low[ 2 ] | (low[ 3 ] << 8);
}
void until( int frame ) { while( get_frame_counter() < frame ) end_frame(); }
void scene( int p )
{
    int frames = FRAMES0; int bend = BEND0;
    if( p == 1 ) { frames = FRAMES1; bend = BEND1; } if( p == 2 ) { frames = FRAMES2; bend = BEND2; } if( p == 3 ) { frames = FRAMES3; bend = BEND3; }
    int t0 = get_frame_counter(); put_report( p + 1 );
    logic_start( p ); until( t0 + 2 ); play_sound_in_channel( p + 1, 0 );
    picture( frames, &D[ bend ], 0 ); until( t0 + SETUP );
    int from = get_frame_counter(); int last = from; int pictures = 0; int drawn = 0; int worst = 600;
    while( step < 600 )
    {
        int now = get_frame_counter();
        while( step < 600 && step <= now - from ) logic();    // a late picture has to make up for the steps it missed
        picture( frames, &D[ bend ], step - 1 ); end_frame(); ++pictures;
        now = get_frame_counter();
        if( now - last >= 60 ) { int f = pictures * 600 / (now - last); if( f < worst ) worst = f; last = now; pictures = 0; }
        ++drawn;
    }
    // every step shows one picture: the pictures a second are what was drawn over the time it took
    int took = get_frame_counter() - from; if( took < 600 ) took = 600;
    fps10[ p ] = drawn * 600 / took; low[ p ] = worst / 10;
    until( t0 + SLOT );
}

void page( int at, int n ) { clear_screen( color_black ); pieces( D[ at ], n, 80, 0 ); }
int* name( int p ) { if( p == 0 ) return "FLIGHT"; if( p == 1 ) return "RACE"; if( p == 2 ) return "CROWD"; return "BATTLE"; }

void main()
{
    int* r = &D[ REG_AT ];
    for( int t = 0; t < NTEX; ++t )
    {
        select_texture( t ); int n = *r; ++r;
        for( int i = 0; i < n; ++i ) { select_region( i ); define_region( r[ 0 ], r[ 1 ], r[ 2 ], r[ 3 ], r[ 4 ], r[ 5 ] ); r += 6; }
    }
    select_texture( FONT_TEX );
    for( int i = 0; i < 64; ++i ) { select_region( 4000 + i ); define_region_topleft( FONT_U + i % 16 * 8, FONT_V + i / 16 * 8, FONT_U + i % 16 * 8 + 7, FONT_V + i / 16 * 8 + 7 ); }
    select_region( WHITE ); define_region_topleft( FONT_U + 3, FONT_V + 35, FONT_U + 3, FONT_V + 35 );
    set_multiply_color( color_white ); set_global_volume( 1.0 );
    ck = 0; ch = 0; put_report( 0 );
    int first = get_frame_counter();
    page( PAGE0, D[ PAGE0 + 1 ] );
    middle( 5, "EMULATION BENCHMARKS", WORD0 ); middle( 25, CONSOLE, WORD0 ); middle( 27, "YOU ARE BEING MEASURED", WORD2 ); text( 1, 28, "VERSION " VERSION, WORD3 );
    play_sound_in_channel( 0, 0 ); until( first + TITLE_FRAMES );
    int start = get_frame_counter();
    for( int p = 0; p < 4; ++p ) scene( p );
    int took = get_frame_counter() - start; put_report( 9 );
    page( PAGE1, D[ PAGE1 + 1 ] );
    middle( 5, "YOU HAVE BEEN MEASURED", WORD1 ); text( 9, 7, "SCENE", WORD3 ); text( 17, 7, "GAME FPS", WORD3 ); text( 27, 7, "LOWEST", WORD3 );
    for( int p = 0; p < 4; ++p ) { int y = 9 + 2 * p; text( 9, y, name( p ), WORD0 ); number( 25, y, fps10[ p ], 1, WORD1 ); number( 33, y, low[ p ], 0, WORD0 ); }
    middle( 17, "THAT IS ALL OF YOU.", WORD4 ); int s10 = took / 6; text( 6, 19, "FULL SPEED", WORD3 ); number( 24, 19, s10, 1, WORD0 ); text( 25, 19, "SECONDS", WORD3 );
    text( 6, 21, "YOUR SPEED", WORD3 ); number( 24, 21, s10 * 10, 0, WORD1 ); text( 25, 21, "/ SECONDS", WORD1 );
    text( 8, 23, "SAME RUN CHECK", WORD3 );
    int good = (((ch << 16) | ck) == EXPECT); int color = WORD0; if( !good ) color = WORD5;
    hex( 24, 23, ch, color ); hex( 28, 23, ck, color );
    if( good ) middle( 25, "AS IT SHOULD BE", WORD4 ); else middle( 25, "NOT AS IT SHOULD BE", WORD5 );
    middle( 27, CONSOLE ", VERSION " VERSION, WORD3 );
    end_frame(); play_sound_in_channel( 5, 0 );
    while( true ) sleep( 60 );
}
