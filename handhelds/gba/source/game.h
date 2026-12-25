typedef unsigned char u8; typedef unsigned short u16; typedef unsigned u32; typedef signed char s8; typedef short s16; typedef int s32;
#define R16(a) (*(volatile u16*)(0x04000000+(a)))
#define R32(a) (*(volatile u32*)(0x04000000+(a)))
#define VRAM 0x06000000
#define NI __attribute__((noinline))
#define IW __attribute__((section(".iwram"),noinline))
/* the fast memory is small: each scene brings its own program and data to the same place */
#define OV0 __attribute__((section(".ov0.text"),noinline))
#define OV1 __attribute__((section(".ov1.text"),noinline))
#define OV2 __attribute__((section(".ov2.text"),noinline))
#define OV3 __attribute__((section(".ov3.text"),noinline))
#define OVB0 __attribute__((section(".ovb0"),aligned(4)))
#define OVB1 __attribute__((section(".ovb1"),aligned(4)))
#define OVB2 __attribute__((section(".ovb2"),aligned(4)))
#define OVB3 __attribute__((section(".ovb3"),aligned(4)))
#define EW __attribute__((section(".ewram"),aligned(4)))
