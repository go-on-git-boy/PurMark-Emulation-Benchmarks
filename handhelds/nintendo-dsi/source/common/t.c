#include <stdio.h>
#define N_SHIP 30
#define N_CAR 20
#define N_MAN 24
#define N_BALL 40
#define N_SPARK 160
#include "sim.h"
int main(){sines();world();int lo=1<<30,hi=-lo,w=0;for(int j=0;j<64;j++)for(int i=0;i<64;i++){int h=hmap[j][i];lo=h<lo?h:lo;hi=h>hi?h:hi;w+=h<WATER;}printf("h %d %d water %d sin %d %d\n",lo,hi,w,sint[128],sint[256]);for(int j=0;j<64;j+=2){for(int i=0;i<64;i++)putchar(" .:-=+*#%@"[(hmap[j][i]-lo)*9/(hi-lo)]);puts("");}
for(int s=0;s<4;s++){begin(s);for(int i=0;i<600;i++){tick();if(i%120==0){if(s==0)printf("%.1f %.1f %.1f ship %.1f %.1f %.1f\n",cam.x/4096.,cam.y/4096.,cam.z/4096.,wrap(ship[3].x-cam.x)/4096.,ship[3].y/4096.,wrap(ship[3].z-cam.z)/4096.);if(s==1)printf("car %.1f %.1f v%d yaw %d a%d\n",car[0].x/4096.,car[0].z/4096.,car[0].v,cam.yaw,car[0].a);if(s==2)printf("man %.1f %.1f / %.1f %.1f\n",man[0].x/4096.,man[0].z/4096.,man[1].x/4096.,man[1].z/4096.);if(s==3)printf("ball %.1f %.1f %.1f spark %.1f %.1f\n",ball[0].x/4096.,ball[0].y/4096.,ball[0].z/4096.,spark[0].x/4096.,spark[0].y/4096.);}}printf("%08X\n",check);}}
