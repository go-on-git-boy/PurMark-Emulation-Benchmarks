target triple="amdgcn--"
declare <4 x float> @llvm.amdgcn.image.sample.2d.v4f32.f32(i32,float,float,<8 x i32>,<4 x i32>,i1,i32,i32)
declare <4 x float> @llvm.amdgcn.image.sample.l.2d.v4f32.f32(i32,float,float,float,<8 x i32>,<4 x i32>,i1,i32,i32)
declare float @llvm.amdgcn.image.sample.c.lz.2d.f32.f32(i32,float,float,float,<8 x i32>,<4 x i32>,i1,i32,i32)
declare <4 x float> @llvm.amdgcn.image.load.2d.v4f32.i32(i32,i32,i32,<8 x i32>,i32,i32)
declare void @llvm.amdgcn.image.store.2d.v4f32.i32(<4 x float>,i32,i32,i32,<8 x i32>,i32,i32)
declare <4 x i32> @llvm.amdgcn.struct.buffer.load.v4i32(<4 x i32>,i32,i32,i32,i32)
declare <4 x float> @llvm.amdgcn.s.buffer.load.v4f32(<4 x i32>,i32,i32)
declare void @llvm.amdgcn.exp.f32(i32,i32,float,float,float,float,i1,i1)
declare void @llvm.amdgcn.exp.compr.v2f16(i32,i32,<2 x half>,<2 x half>,i1,i1)
declare <2 x half> @llvm.amdgcn.cvt.pkrtz(float,float)
declare void @llvm.amdgcn.kill(i1)
declare float @llvm.sqrt.f32(float)
declare float @llvm.exp2.f32(float)
declare float @llvm.log2.f32(float)
declare float @llvm.floor.f32(float)
declare float @llvm.amdgcn.fract.f32(float)
declare float @llvm.minnum.f32(float,float)
declare float @llvm.maxnum.f32(float,float)
declare float @llvm.amdgcn.sin.f32(float)
declare float @llvm.fabs.f32(float)
declare float @llvm.amdgcn.rsq.f32(float)
define <4 x float> @g_sample(<8 x i32> %t,<4 x i32> %s,float %u,float %v) alwaysinline { %r=call <4 x float> @llvm.amdgcn.image.sample.2d.v4f32.f32(i32 15,float %u,float %v,<8 x i32> %t,<4 x i32> %s,i1 0,i32 0,i32 0) ret <4 x float> %r }
define <4 x float> @g_samplel(<8 x i32> %t,<4 x i32> %s,float %u,float %v,float %l) alwaysinline { %r=call <4 x float> @llvm.amdgcn.image.sample.l.2d.v4f32.f32(i32 15,float %u,float %v,float %l,<8 x i32> %t,<4 x i32> %s,i1 0,i32 0,i32 0) ret <4 x float> %r }
define float @g_shade(<8 x i32> %t,<4 x i32> %s,float %z,float %u,float %v) alwaysinline { %r=call float @llvm.amdgcn.image.sample.c.lz.2d.f32.f32(i32 1,float %z,float %u,float %v,<8 x i32> %t,<4 x i32> %s,i1 0,i32 0,i32 0) ret float %r }
define <4 x float> @g_load(<8 x i32> %t,i32 %x,i32 %y) alwaysinline { %r=call <4 x float> @llvm.amdgcn.image.load.2d.v4f32.i32(i32 15,i32 %x,i32 %y,<8 x i32> %t,i32 0,i32 0) ret <4 x float> %r }
define void @g_store(<8 x i32> %t,i32 %x,i32 %y,<4 x float> %c) alwaysinline { call void @llvm.amdgcn.image.store.2d.v4f32.i32(<4 x float> %c,i32 15,i32 %x,i32 %y,<8 x i32> %t,i32 0,i32 0) ret void }
define <4 x i32> @g_vertex(<4 x i32> %b,i32 %i) alwaysinline { %r=call <4 x i32> @llvm.amdgcn.struct.buffer.load.v4i32(<4 x i32> %b,i32 %i,i32 0,i32 0,i32 0) ret <4 x i32> %r }
define <4 x float> @g_const(<4 x i32> %b,i32 %a) alwaysinline { %r=call <4 x float> @llvm.amdgcn.s.buffer.load.v4f32(<4 x i32> %b,i32 %a,i32 0) ret <4 x float> %r }
define void @g_exp(i32 %to,<4 x float> %v,i32 %d) alwaysinline { %x=extractelement <4 x float> %v,i32 0
 %y=extractelement <4 x float> %v,i32 1
 %z=extractelement <4 x float> %v,i32 2
 %w=extractelement <4 x float> %v,i32 3
 switch i32 %to,label %no [ i32 12,label %p i32 32,label %a i32 33,label %b i32 34,label %c i32 35,label %e ]
p: call void @llvm.amdgcn.exp.f32(i32 12,i32 15,float %x,float %y,float %z,float %w,i1 1,i1 0) ret void
a: call void @llvm.amdgcn.exp.f32(i32 32,i32 15,float %x,float %y,float %z,float %w,i1 0,i1 0) ret void
b: call void @llvm.amdgcn.exp.f32(i32 33,i32 15,float %x,float %y,float %z,float %w,i1 0,i1 0) ret void
c: call void @llvm.amdgcn.exp.f32(i32 34,i32 15,float %x,float %y,float %z,float %w,i1 0,i1 0) ret void
e: call void @llvm.amdgcn.exp.f32(i32 35,i32 15,float %x,float %y,float %z,float %w,i1 0,i1 0) ret void
no: ret void }
define void @g_out(<4 x float> %v) alwaysinline { %x=extractelement <4 x float> %v,i32 0
 %y=extractelement <4 x float> %v,i32 1
 %z=extractelement <4 x float> %v,i32 2
 %w=extractelement <4 x float> %v,i32 3
 %a=call <2 x half> @llvm.amdgcn.cvt.pkrtz(float %x,float %y)
 %b=call <2 x half> @llvm.amdgcn.cvt.pkrtz(float %z,float %w)
 call void @llvm.amdgcn.exp.compr.v2f16(i32 0,i32 15,<2 x half> %a,<2 x half> %b,i1 1,i1 1) ret void }
define void @g_kill(i1 zeroext %k) alwaysinline { call void @llvm.amdgcn.kill(i1 %k) ret void }
define float @g_sqrt(float %x) alwaysinline { %r=call fast float @llvm.sqrt.f32(float %x) ret float %r }
define float @g_exp2(float %x) alwaysinline { %r=call fast float @llvm.exp2.f32(float %x) ret float %r }
define float @g_log2(float %x) alwaysinline { %r=call fast float @llvm.log2.f32(float %x) ret float %r }
define float @g_floor(float %x) alwaysinline { %r=call float @llvm.floor.f32(float %x) ret float %r }
define float @g_fract(float %x) alwaysinline { %r=call float @llvm.amdgcn.fract.f32(float %x) ret float %r }
define float @g_min(float %x,float %y) alwaysinline { %r=call nnan float @llvm.minnum.f32(float %x,float %y) ret float %r }
define float @g_max(float %x,float %y) alwaysinline { %r=call nnan float @llvm.maxnum.f32(float %x,float %y) ret float %r }
define float @g_sin(float %x) alwaysinline { %r=call float @llvm.amdgcn.sin.f32(float %x) ret float %r }
define float @g_abs(float %x) alwaysinline { %r=call float @llvm.fabs.f32(float %x) ret float %r }
define float @g_rsq(float %x) alwaysinline { %r=call float @llvm.amdgcn.rsq.f32(float %x) ret float %r }
