// Vircon32 Benchmark, version 1. Four scenes of 630 steps, then a result page. PolyForm Noncommercial 1.0.0
#include "video.h"
#include "audio.h"
#include "time.h"
#include "math.h"
#include "tables.h"
#define STEPS 630
#define EXPECT 0x90306D4E
#define N 420
int step, scene, seed, check, song;
int[4] fps, low, cpu, gpu;
int[N] X; int[N] Y; int[N] Z; int[N] A; int[N] B; int[N] C; int[N] K; int[N] order; int count;

int rnd( int n ) { seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF; return (seed >> 12) % n; }
int si( int a ) { return SIN[ a & 255 ]; }
void mix( int v ) { check = check * 16777619 ^ v; }

// ---- drawing: one command block each, they are called up to 1,000 times a picture
void put( int x, int y, float sx, float sy, int col )
{
    asm {
        "mov R0, {x}"  "out GPU_DrawingPointX, R0"
        "mov R0, {y}"  "out GPU_DrawingPointY, R0"
        "mov R0, {sx}" "out GPU_DrawingScaleX, R0"
        "mov R0, {sy}" "out GPU_DrawingScaleY, R0"
        "mov R0, {col}" "out GPU_MultiplyColor, R0"
        "out GPU_Command, GPUCommand_DrawRegionZoomed" }
}
void spin( int x, int y, float s, float a, int col )
{
    asm {
        "mov R0, {x}"  "out GPU_DrawingPointX, R0"
        "mov R0, {y}"  "out GPU_DrawingPointY, R0"
        "mov R0, {s}"  "out GPU_DrawingScaleX, R0"  "out GPU_DrawingScaleY, R0"
        "mov R0, {a}"  "out GPU_DrawingAngle, R0"
        "mov R0, {col}" "out GPU_MultiplyColor, R0"
        "out GPU_Command, GPUCommand_DrawRegionRotozoomed" }
}
// region 4000 of the chosen picture is made anew for every row and column: points x0 to x1 by y0 to y1, held at the top left
void cut( int x0, int y0, int x1, int y1 )
{
    asm {
        "mov R0, {x0}" "out GPU_RegionMinX, R0" "out GPU_RegionHotSpotX, R0"
        "mov R0, {y0}" "out GPU_RegionMinY, R0" "out GPU_RegionHotSpotY, R0"
        "mov R0, {x1}" "out GPU_RegionMaxX, R0"
        "mov R0, {y1}" "out GPU_RegionMaxY, R0" }
}
int remaining() { asm { "in R0, GPU_RemainingPixels" } }
int fog( int c ) { return make_color_rgb( c, c, c ); }
void text( int x, int y, int* s, int col )
{
    select_texture( 0 );
    set_multiply_color( col );
    while( *s ) { if( *s != 32 ) { select_region( *s - 32 ); draw_region_at( x, y ); } x += 14; ++s; }
}
void number( int x, int y, int v, int col )    // the last digit ends at x
{
    int[2] d; d[ 1 ] = 0;
    do { d[ 0 ] = 48 + v % 10; x -= 14; text( x, y, d, col ); v /= 10; } while( v );
}
void hex( int x, int y, int v, int col )
{
    int[2] d; d[ 1 ] = 0;
    for( int i = 28; i >= 0; i -= 4 ) { int q = (v >> i) & 15; if( q > 9 ) q += 7; d[ 0 ] = 48 + q; text( x, y, d, col ); x += 14; }
}
void sky( int off, int top, int rows, int col )
{
    off &= 1023; select_texture( 1 ); select_region( 4000 );
    int w = 1024 - off; if( w > 640 ) w = 640;
    cut( off, top, off + w - 1, top + rows - 1 ); put( 0, 0, 1.0, 1.0, col );
    if( w < 640 ) { cut( 0, top, 639 - w, top + rows - 1 ); put( w, 0, 1.0, 1.0, col ); }
}
// a floor seen in perspective, one row of the picture after the other
void floor_rows( int tex, int hor, int camx, int camz, int high )
{
    select_texture( tex ); select_region( 4000 );
    for( int y = hor + 1; y < 360; ++y )
    {
        int z = high * 256 / (y - hor); int w = z * 5 / 4; if( w > 511 ) w = 511;
        int x0 = (camx - w / 2) & 511; int v = (camz + z) & 1023; int c = 255 - z / 8; if( c < 90 ) c = 90;
        if( tex == 3 ) v &= 511;
        cut( x0, v, x0 + w, v ); put( 0, y, 640.0 / (w + 1), 1.0, make_color_rgb( c, c, 128 + c / 2 ) );
    }
}
void sort()    // far things first; the order hardly changes from picture to picture
{
    for( int i = 1; i < count; ++i )
    {
        int t = order[ i ]; int z = Z[ t ]; int j = i - 1;
        while( j >= 0 && Z[ order[ j ] ] < z ) { order[ j + 1 ] = order[ j ]; --j; }
        order[ j + 1 ] = t;
    }
}
void bar()
{
    select_texture( 0 ); select_region( 66 ); put( 470, 336, 150.0 / 64, 0.2, 0xA0000000 ); put( 472, 338, 146.0 / 64 * step / STEPS, 0.14, 0xFF40C0FF );
    if( scene == 0 ) text( 20, 328, "FLIGHT", color_white );
    if( scene == 1 ) text( 20, 328, "RACE", color_white );
    if( scene == 2 ) text( 20, 328, "CROWD", color_white );
    if( scene == 3 ) text( 20, 328, "BATTLE", color_white );
}

// ---- FLIGHT: things 0 to 69 fly, 70 to 169 are shots
void flight_start()
{
    count = 70;
    for( int i = 0; i < count; ++i ) { X[ i ] = rnd( 1600 ) - 800; Y[ i ] = rnd( 420 ) - 260; Z[ i ] = 100 + rnd( 900 ); A[ i ] = rnd( 256 ); B[ i ] = rnd( 256 ); K[ i ] = i % 3; C[ i ] = 3 + rnd( 6 ); }
    for( int i = 70; i < 170; ++i ) { X[ i ] = rnd( 800 ) - 400; Y[ i ] = rnd( 300 ) - 200; Z[ i ] = rnd( 1000 ) + 40; }
}
void flight_step()
{
    for( int i = 0; i < count; ++i )
    {
        A[ i ] = (A[ i ] + 2) & 255; Z[ i ] -= C[ i ]; X[ i ] += si( A[ i ] + B[ i ] ) / 700; Y[ i ] += si( A[ i ] * 2 ) / 1500;
        if( Z[ i ] < 60 ) { Z[ i ] += 900; X[ i ] = rnd( 1600 ) - 800; Y[ i ] = rnd( 420 ) - 260; B[ i ] = 0; }
        if( B[ i ] < 200 ) ++B[ i ];
        mix( X[ i ] + Y[ i ] * 4096 );
    }
    for( int i = 70; i < 170; ++i ) { Z[ i ] += 16; if( Z[ i ] > 1040 ) { Z[ i ] -= 1000; X[ i ] = rnd( 800 ) - 400; Y[ i ] = rnd( 300 ) - 200; } mix( Z[ i ] ); }
}
void flight_draw()
{
    int hor = 176 + si( step ) / 400; int pan = si( step / 2 ) / 8;
    sky( pan + 512, 220 - hor, hor + 2, color_white );
    floor_rows( 2, hor, pan + 512, step * 5, 60 );
    sort();
    for( int j = 0; j < count; ++j )
    {
        int i = order[ j ]; float s = 220.0 / Z[ i ]; int x = 320 + X[ i ] * s; int y = hor + Y[ i ] * s; float size = s * 1.0;
        if( x < -150 || x > 790 ) continue;
        int col = 255; if( Z[ i ] > 800 ) col = (1000 - Z[ i ]) * 255 / 200;
        select_texture( 0 ); select_region( 65 ); int g = hor + 230 * s; if( g < 380 ) put( x, g, size * 1.4, size * 0.35, col << 24 );
        select_texture( 7 );
        if( K[ i ] == 2 ) select_region( 8 + (step / 4 + i) % 4 );
        else { int q = 0; if( si( A[ i ] + B[ i ] ) > 0 ) q = 2; select_region( K[ i ] * 4 + q + (step / 3 + i) % 2 ); }
        spin( x, y, size, si( A[ i ] + B[ i ] ) / 8000.0, make_color_rgba( 255, 255, 255, col ) );
    }
    set_blending_mode( blending_add ); select_texture( 0 ); select_region( 64 );
    for( int i = 70; i < 170; ++i ) { float s = 220.0 / Z[ i ]; put( 320 + X[ i ] * s, hor + Y[ i ] * s, s * 0.5, s * 0.5, 0xFF60C0FF ); }
    set_blending_mode( blending_alpha );
}

// ---- RACE
#define SEG 90
int pos; float[SEG] rx; float[SEG] ry; float[SEG] rs; int[SEG] clip;
int curve( int k ) { return si( k * 2 ) / 40 + si( k * 5 + 64 ) / 90; }
int hill( int k ) { return si( k * 3 ) / 14 + si( k * 7 ) / 40; }
void race_start()
{
    pos = 0; count = 24;
    for( int i = 0; i < count; ++i ) { Z[ i ] = 300 + i * 380; X[ i ] = (rnd( 3 ) - 1) * 155; B[ i ] = rnd( 4 ); C[ i ] = 16 + rnd( 20 ); }
}
void race_step()
{
    pos += 44; X[ 399 ] = si( step * 2 ) / 26;
    for( int i = 0; i < count; ++i ) { Z[ i ] += C[ i ]; if( Z[ i ] < pos - 100 ) { Z[ i ] += 8800; X[ i ] = (rnd( 3 ) - 1) * 155; } mix( Z[ i ] - pos + X[ i ] ); }
}
void thing( int k, float x, int tex, int reg, float big, int foot )    // something that stands in road piece k
{
    float s = rs[ k ]; int sx = rx[ k ] + x * s; int sy = ry[ k ]; float z = s * big; int cy = clip[ k ];
    int w = 128 * z; int top = sy - foot * z; if( sx < -w || sx > 640 + w || top >= cy ) return;
    int rows = 128; if( top + w > cy ) rows = (cy - top) / z; if( rows < 1 ) return;
    int u = (reg % 8) * 128; int v = (reg / 8) * 128; select_texture( tex ); select_region( 4001 ); cut( u, v, u + 127, v + rows - 1 );
    int c = 255 - k; put( sx - w / 2, top, z, z, fog( c ) );
}
void race_draw()
{
    int base = pos / 100; int part = pos % 100; float dx = 0; float x = 0; int maxy = 360; int cam = hill( base ) * (100 - part) + hill( base + 1 ) * part;
    float eye = cam / 100.0 + 160; float me = X[ 399 ]; float bend = curve( base ) * part * 0.0006;
    sky( pos / 90 + 300, 20, 230, 0xFFD0E0FF );
    float ps = 0; float pxx = 0; float py = 0;
    for( int k = 0; k < SEG; ++k )
    {
        float z = k * 100 - part + 130; float s = 300.0 / z;
        rx[ k ] = 320 + (x - me) * s; ry[ k ] = 150 + (eye - hill( base + k )) * s; rs[ k ] = s; clip[ k ] = maxy;
        dx += curve( base + k ) * 0.06; x += dx - bend;
        int sy = ry[ k ];
        if( k > 0 && sy < maxy )
        {
            float inv = 1.0 / (py - ry[ k ]); int c = 255 - k; if( c < 120 ) c = 120; c = fog( c ); select_texture( 4 ); select_region( 4000 ); if( sy < 0 ) sy = 0;
            for( int y = maxy - 1; y >= sy; --y )
            {
                float t = (py - y) * inv; if( t < 0 ) t = 0; if( t > 1 ) t = 1;
                float q = ps + (s - ps) * t; float mid = pxx + (rx[ k ] - pxx) * t; int v = pos + 300.0 / q; v = v / 2 & 511; float half = q * 512;
                if( half < 330 + abs( mid - 320 ) ) { cut( 0, v, 200, v ); put( 0, y, 3.2, 1.0, c ); }
                cut( 0, v, 1023, v ); put( mid - half, y, q, 1.0, c );
            }
            maxy = sy;
        }
        ps = s; pxx = rx[ k ]; py = ry[ k ];
    }
    for( int k = SEG - 1; k > 0; --k )
    {
        int b = base + k;
        if( b % 3 == 0 ) { thing( k, 420 + b % 5 * 60, 7, 32 + b / 3 % 2, 3.2, 122 ); thing( k, -420 - b % 7 * 50, 7, 32 + b / 6 % 2, 3.2, 122 ); }
        if( b % 6 == 1 ) { thing( k, 300, 7, 36, 3.0, 122 ); thing( k, -300, 7, 36, 3.0, 122 ); }
        if( b % 9 == 3 ) thing( k, 340, 6, 32 + step / 5 % 8, 1.3, 122 );
        if( b % 9 == 7 ) thing( k, -340, 6, step / 5 % 8, 1.3, 122 );
        for( int i = 0; i < count; ++i ) if( Z[ i ] / 100 == b ) thing( k, X[ i ], 7, 17 + B[ i ] * 4, 1.5, 116 );
    }
    int turn = si( step * 2 + 64 ); int f = 1; if( turn > 2200 ) f = 0; if( turn < -2200 ) f = 2;
    select_texture( 0 ); select_region( 65 ); put( 320, 345, 3.0, 0.7, color_white ); select_texture( 7 ); select_region( 16 + f ); put( 320, 290 + step / 2 % 2, 1.5, 1.5, color_white );
}

// ---- CROWD: people and beasts on a square, from near to far
void crowd_start()
{
    count = 200;
    for( int i = 0; i < count; ++i ) { X[ i ] = rnd( 1400 ) - 700; Z[ i ] = 150 + rnd( 620 ); K[ i ] = rnd( 4 ); if( K[ i ] == 3 ) K[ i ] = 4; A[ i ] = rnd( 256 ); C[ i ] = 1 + rnd( 3 ); B[ i ] = 0; if( rnd( 2 ) ) C[ i ] = -C[ i ]; }
}
void crowd_step()
{
    for( int i = 0; i < count; ++i )
    {
        X[ i ] += C[ i ]; if( X[ i ] > 700 ) X[ i ] -= 1400; if( X[ i ] < -700 ) X[ i ] += 1400;
        int j = i + 1; if( j == count ) j = 0;
        if( abs( X[ i ] - X[ j ] ) < 40 && abs( Z[ i ] - Z[ j ] ) < 30 && ! B[ i ] ) { B[ i ] = 32; C[ i ] = -C[ i ]; }
        if( B[ i ] ) --B[ i ];
        else if( rnd( 90 ) == 0 ) B[ i ] = 32;
        Z[ i ] += si( A[ i ] + step ) / 2800; mix( X[ i ] * 1024 + Z[ i ] + B[ i ] );
    }
}
void crowd_draw()
{
    int pan = si( step ) / 40;
    sky( pan + 200, 60, 112, 0xFFC0D8FF ); floor_rows( 3, 100, pan / 2 + 300, step / 2, 80 ); sort();
    select_texture( 0 ); select_region( 65 );
    for( int j = 0; j < count; ++j ) { int i = order[ j ]; float s = 180.0 / Z[ i ]; int x = 320 + (X[ i ] - pan) * s; if( x > -60 && x < 700 ) put( x, 100 + 170 * s, s * 1.3, s * 0.4, 0xD0FFFFFF ); }
    select_texture( 6 );
    for( int j = 0; j < count; ++j )
    {
        int i = order[ j ]; float s = 180.0 / Z[ i ]; int x = 320 + (X[ i ] - pan) * s; if( x < -90 || x > 730 ) continue;
        int h = 0; if( B[ i ] ) h = si( B[ i ] * 4 ) / 60; float f = s; if( C[ i ] < 0 ) f = -s;
        select_region( K[ i ] * 8 + (step * abs( C[ i ] ) / 6 + i) % 8 ); int c = 280 - Z[ i ] / 6; if( c > 255 ) c = 255;
        put( x, 100 + (112 - h) * s, f, s, fog( c ) );
    }
    set_blending_mode( blending_add ); select_texture( 0 ); select_region( 64 );
    for( int k = 0; k < 6; ++k ) put( 320 + si( step * 2 + k * 43 ) / 14, 200 + si( step * 3 + k * 70 ) / 40, 4.0, 4.0, 0xFF000000 | (0x302010 << (k % 3 * 2)) );
    set_blending_mode( blending_alpha );
}

// ---- BATTLE: a maze, one ray for every 2 columns of the picture
float px, py; int face; float[320] depth;
void battle_start()
{
    px = 1.5; py = 6.5; face = 0; count = 80;
    for( int i = 0; i < 80; ++i ) { int a, b; do { a = 1 + rnd( 14 ); b = 1 + rnd( 14 ); } while( MAP[ b * 16 + a ] ); X[ i ] = a * 256 + 128; Y[ i ] = b * 256 + 128; A[ i ] = rnd( 4 ); B[ i ] = 0; }
}
int wall( int x, int y ) { return MAP[ (y >> 8) * 16 + (x >> 8) ]; }
int bx, by, bd;
void battle_step()
{
    // the way through the maze: straight on, and at the middle of a field a turn if a wall comes
    if( step == 0 ) { bx = 384; by = 6 * 256 + 128; bd = 0; face = 0; }
    int dx = 0; int dy = 0;
    if( bd == 0 ) dx = 8; if( bd == 1 ) dy = 8; if( bd == 2 ) dx = -8; if( bd == 3 ) dy = -8;
    if( face == bd * 64 )
    {
        bx += dx; by += dy;
        if( (bx & 255) == 128 && (by & 255) == 128 )
        {
            int r = (bd + 1) & 3; int ex = 0; int ey = 0; if( r == 0 ) ex = 256; if( r == 1 ) ey = 256; if( r == 2 ) ex = -256; if( r == 3 ) ey = -256;
            if( wall( bx + dx * 32, by + dy * 32 ) ) { if( wall( bx + ex, by + ey ) ) bd = (bd + 3) & 3; else bd = r; }
            else if( ! wall( bx + ex, by + ey ) && rnd( 3 ) == 0 ) bd = r;
        }
    }
    else { int d = (bd * 64 - face) & 255; if( d < 128 ) face = (face + 4) & 255; else face = (face - 4) & 255; }
    for( int i = 0; i < 80; ++i )
    {
        int vx = 0; int vy = 0; if( A[ i ] == 0 ) vx = 3; if( A[ i ] == 1 ) vy = 3; if( A[ i ] == 2 ) vx = -3; if( A[ i ] == 3 ) vy = -3;
        if( wall( X[ i ] + vx * 26, Y[ i ] + vy * 26 ) ) A[ i ] = rnd( 4 );
        else { X[ i ] += vx; Y[ i ] += vy; }
        if( B[ i ] ) { --B[ i ]; if( ! B[ i ] ) { int a, b; do { a = 1 + rnd( 14 ); b = 1 + rnd( 14 ); } while( MAP[ b * 16 + a ] ); X[ i ] = a * 256 + 128; Y[ i ] = b * 256 + 128; } }
        mix( X[ i ] + Y[ i ] * 4096 );
    }
    if( step % 24 == 12 )    // the nearest robot in front of the player blows up
    {
        int best = 9999999; int who = -1; int c = si( face + 64 ); int s = si( face );
        for( int i = 0; i < 80; ++i ) if( ! B[ i ] ) { int ex = X[ i ] - bx; int ey = Y[ i ] - by; int d = ex * c + ey * s; if( d > 400000 && abs( ex * s - ey * c ) < d / 3 && d < best ) { best = d; who = i; } }
        if( who >= 0 ) B[ who ] = 24;
    }
    mix( bx + by * 4096 + face ); px = bx / 256.0; py = by / 256.0;
}
void battle_draw()
{
    float a = face * pi / 128; float c = cos( a ); float s = sin( a );
    select_texture( 0 ); select_region( 66 );
    for( int y = 0; y < 180; y += 4 ) { int k = 180 - y; put( 0, y, 10.0, 0.0625, make_color_rgb( k / 3, k / 3, k / 2 ) ); put( 0, 356 - y, 10.0, 0.0625, make_color_rgb( k * 2 / 3, k / 2, k / 3 ) ); }
    select_texture( 5 ); select_region( 4000 );
    for( int i = 0; i < 320; ++i )
    {
        float cam = (i - 160) / 230.0; float dx = c - s * cam; float dy = s + c * cam; if( dx == 0 ) dx = 0.0001; if( dy == 0 ) dy = 0.0001;
        int mx = px; int my = py; float ax = fabs( 1 / dx ); float ay = fabs( 1 / dy ); int ix = 1; int iy = 16; float tx, ty; int cell = my * 16 + mx;
        if( dx < 0 ) { ix = -1; tx = (px - mx) * ax; } else tx = (mx + 1 - px) * ax;
        if( dy < 0 ) { iy = -16; ty = (py - my) * ay; } else ty = (my + 1 - py) * ay;
        int side = 0; int w = 0; float d;
        while( ! w ) { if( tx < ty ) { d = tx; tx += ax; cell += ix; side = 0; } else { d = ty; ty += ay; cell += iy; side = 1; } w = MAP[ cell ]; }
        depth[ i ] = d; float u; if( side ) u = px + d * dx; else u = py + d * dy;
        u -= floor( u ); int t = u * 255; w -= 1; if( w == 7 ) w = 7; int cx = w % 4 * 256 + t; int cy = w / 4 * 256; float h = 330.0 / d; int col = 255 - d * 20; if( side ) col -= 40; if( col < 30 ) col = 30;
        int y0 = 0; int y1 = 255; int top = 180 - h / 2; if( h > 400 ) { int off = (h - 360) / 2 / h * 256; y0 = off; y1 = 255 - off; top = 180 - (y1 - y0 + 1) * h / 512; }
        cut( cx, cy + y0, cx, cy + y1 ); put( i * 2, top, 2.0, h / 256, fog( col ) );
    }
    for( int i = 0; i < 80; ++i ) { float ex = X[ i ] / 256.0 - px; float ey = Y[ i ] / 256.0 - py; Z[ i ] = (ex * c + ey * s) * 256; C[ i ] = (ey * c - ex * s) * 256; }
    count = 80; sort();
    for( int j = 0; j < 80; ++j )
    {
        int i = order[ j ]; if( Z[ i ] < 80 ) continue;
        float z = Z[ i ] / 256.0; float k = 330.0 / z; int x = 320 + C[ i ] / 256.0 / z * 460; float q = k * 0.8 / 128; int half = 45 * q; if( x + half < 0 || x - half > 639 ) continue;
        int m = x / 2; int vis = 0; for( int e = m - half / 3; e <= m + half / 3; e += 1 + half / 6 ) if( e >= 0 && e < 320 ) if( depth[ e ] > z ) ++vis;
        if( ! vis ) continue;
        int col = 255 - z * 16; if( col < 40 ) col = 40; int l = x - half; int r = x + half;    // cut away what a wall hides
        while( l < r && (l < 0 || depth[ l / 2 ] < z) ) l += 2; while( r > l && (r > 639 || depth[ r / 2 ] < z) ) r -= 2;
        int u = (step / 4 + i) % 8 * 128 + 64; select_texture( 6 ); select_region( 4001 ); cut( u + (l - x) / q, 384, u + (r - x) / q, 511 ); put( l, 180 + k / 2 - k * 0.8, q, q, fog( col ) );
        if( B[ i ] ) { select_texture( 0 ); select_region( 72 + (23 - B[ i ]) / 3 ); set_blending_mode( blending_add ); put( x, 180 + k * 0.1, q, q, color_white ); set_blending_mode( blending_alpha ); }
    }
    set_blending_mode( blending_add ); select_texture( 0 ); select_region( 64 );
    int f = step % 12; if( f < 8 ) { put( 400 - f * 9, 330 - f * 18, 1.2 - f * 0.13, 1.2 - f * 0.13, 0xFF40FFA0 ); put( 240 + f * 9, 330 - f * 18, 1.2 - f * 0.13, 1.2 - f * 0.13, 0xFF40FFA0 ); }
    set_blending_mode( blending_alpha );
}

// ---- sound: a tune of 32 bars from the frame counter, and effects
void note( int ch, int sound, float speed, float vol )
{
    select_channel( ch ); stop_channel( ch ); assign_channel_sound( ch, sound ); set_channel_speed( speed ); set_channel_volume( vol ); play_channel( ch );
}
void music()
{
    if( song % 7 == 0 )
    {
        int t = song / 7; int bar = t / 16 % 4; int root = 0; if( bar == 1 ) root = 8; if( bar == 2 ) root = 3; if( bar == 3 ) root = 10; int q = t % 16;
        if( q % 4 == 0 ) note( 0, 0, 1.0, 0.7 );
        if( q % 8 == 4 ) note( 1, 1, 1.0, 0.45 );
        if( q % 2 == 0 || scene == 3 ) note( 2, 2, 1.0, 0.3 );
        if( q % 4 != 1 ) note( 3, 3, NOTE[ root ], 0.4 );
        int[8] tune; tune[ 0 ] = 12; tune[ 1 ] = 7; tune[ 2 ] = 15; tune[ 3 ] = 12; tune[ 4 ] = 10; tune[ 5 ] = 7; tune[ 6 ] = 3; tune[ 7 ] = 5;
        if( q % 3 != 2 ) note( 4 + t % 2, 4, NOTE[ tune[ (t * 3 + scene + bar) % 8 ] ], 0.3 );
        if( song == 0 ) { select_sound( 5 ); set_sound_loop( 1 ); select_sound( 6 ); set_sound_loop( 1 ); note( 6, 5, 1.0, 0.14 ); set_channel_loop( 1 ); }
        select_channel( 6 ); set_channel_speed( NOTE[ root ] * 2 );
        if( scene == 0 && t % 5 == 0 ) note( 8 + t % 4, 7, 0.8 + t % 3 * 0.2, 0.2 );
        if( scene == 2 && t % 6 == 0 ) note( 8 + t % 4, 7, 0.5, 0.2 );
        if( scene == 3 && t % 7 == 0 ) note( 8 + t % 4, 8, 0.9, 0.5 );
    }
    if( scene == 1 ) { if( step == 0 ) { note( 7, 6, 1.0, 0.2 ); set_channel_loop( 1 ); } select_channel( 7 ); set_channel_speed( 1.2 + si( step * 3 ) / 14000.0 ); }
    if( scene == 2 && step == 0 ) stop_channel( 7 );
    ++song;
}

void title()
{
    sky( 100, 0, 360, 0xFF806050 ); int o = 0xFF40D0FF; int w = color_white;
    text( 200, 60, "VIRCON32 BENCHMARK", o );
    text( 90, 120, "FOUR SCENES OF 10 SECONDS.", w ); text( 90, 148, "IT PLAYS BY ITSELF, NOTHING TO PRESS.", w );
    text( 90, 196, "TAKE THE TIME WITH A WATCH", 0xFFFFC080 ); text( 90, 224, "FROM THE FIRST SCENE TO THE RESULTS.", 0xFFFFC080 );
    text( 90, 290, "VERSION 1", 0xFF90E0A0 );
}
void result()
{
    select_texture( 0 ); select_region( 66 ); put( 0, 0, 10.0, 6.0, 0xFF302010 );
    int o = 0xFF40D0FF; int g = 0xFF90E0A0; int w = color_white;
    text( 60, 14, "VIRCON32 BENCHMARK  VERSION 1", o );
    text( 60, 50, "SCENE", g ); text( 214, 50, "FPS", g ); text( 284, 50, "LOWEST", g ); text( 396, 50, "CPU", g ); text( 480, 50, "GPU", g );
    text( 60, 76, "FLIGHT", w ); text( 60, 102, "RACE", w ); text( 60, 128, "CROWD", w ); text( 60, 154, "BATTLE", w );
    for( int i = 0; i < 4; ++i )
    {
        int y = 76 + i * 26; number( 228, y, fps[ i ] / 10, w ); text( 228, y, ".", w ); number( 256, y, fps[ i ] % 10, w );
        number( 368, y, low[ i ], w ); number( 438, y, cpu[ i ], w ); text( 438, y, "%", w ); number( 522, y, gpu[ i ], w ); text( 522, y, "%", w );
    }
    text( 60, 188, "AT FULL SPEED: 42.0 SECONDS BY WATCH.", w ); text( 60, 214, "SPEED IN PER CENT = 4200 / SECONDS", o );
    text( 60, 246, "CPU AND GPU: THE CONSOLE'S OWN LOAD,", w ); text( 60, 272, "NOT THE LOAD OF THE EMULATOR.", w );
    text( 60, 304, "SAME RUN CHECK", g ); hex( 270, 304, check, w );
    if( check == EXPECT ) text( 60, 330, "AS IT SHOULD BE", g ); else text( 60, 330, "NOT AS IT SHOULD BE", 0xFF6060FF );
}

void main()
{
    select_texture( 0 );
    for( int i = 0; i < 64; ++i ) { select_region( i ); define_region_topleft( i * 16, 0, i * 16 + 15, 23 ); }
    select_region( 64 ); define_region_center( 0, 32, 63, 95 ); select_region( 65 ); define_region_center( 64, 32, 127, 95 ); select_region( 66 ); define_region_topleft( 128, 32, 191, 95 );
    define_region_matrix( 72, 0, 128, 127, 255, 64, 192, 8, 1, 0 );
    select_texture( 6 ); define_region_matrix( 0, 0, 0, 127, 127, 64, 64, 8, 8, 0 ); select_texture( 7 ); define_region_matrix( 0, 0, 0, 127, 127, 64, 64, 8, 8, 0 );
    set_global_volume( 0.5 ); for( int i = 0; i < 240; ++i ) { title(); end_frame(); }
    seed = 4321; check = 0x811C9DC5; song = 0;
    for( scene = 0; scene < 4; ++scene )
    {
        for( int i = 0; i < N; ++i ) order[ i ] = i;
        step = 0; int pictures = 0; int most = 0; int least = 60; int sec = 0; int insec = 0; int left = 9999999; cpu[ scene ] = 0;
        if( scene == 0 ) flight_start(); if( scene == 1 ) race_start(); if( scene == 2 ) crowd_start(); if( scene == 3 ) battle_start();
        if( scene == 0 || scene == 2 ) sort();
        int begin = get_frame_counter() + 1; end_frame();
        while( step < STEPS )
        {
            int f0 = get_frame_counter();
            while( step < STEPS && step <= f0 - begin )    // a late picture has to make up for the steps it missed
            {
                music();
                if( scene == 0 ) flight_step(); if( scene == 1 ) race_step(); if( scene == 2 ) crowd_step(); if( scene == 3 ) battle_step();
                ++step;
            }
            if( scene == 0 ) flight_draw(); if( scene == 1 ) race_draw(); if( scene == 2 ) crowd_draw(); if( scene == 3 ) battle_draw();
            bar(); ++pictures; ++insec;
            int used = get_cycle_counter() + (get_frame_counter() - f0) * 250000; if( used > most ) most = used; if( remaining() < left ) left = remaining();
            end_frame();
            if( step / 60 != sec ) { if( insec < least ) least = insec; insec = 0; sec = step / 60; }
        }
        fps[ scene ] = pictures * 600 / STEPS; low[ scene ] = least; cpu[ scene ] = most / 2500; gpu[ scene ] = 100 - left / 20736; if( left < 0 ) gpu[ scene ] = 101;
    }
    stop_all_channels();
    while( 1 ) { result(); end_frame(); }
}
