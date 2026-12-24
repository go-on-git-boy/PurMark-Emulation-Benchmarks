/* loader.c : our own small start program of the disc. The console (or the emulator) calls start(), init(), then step() until it gives 0, and last(). */
typedef struct { unsigned to,len,from; } Seg; extern const Seg segs[32]; extern const unsigned entry[1];
static void init(void* report) { (void)report; }
static int step(void** to,unsigned* len,unsigned* from) { static int n; const Seg* s=&segs[n]; if (!s->len) return 0; *to=(void*)s->to; *len=s->len; *from=s->from; n++; return 1; }
static void* last(void) { return (void*)entry[0]; }
void __attribute__((section(".text.start"))) start(void (**i)(void*),int (**m)(void**,unsigned*,unsigned*),void* (**f)(void)) { *i=init; *m=step; *f=last; }
