# stubs.py OUTDIR CLANG LD FILE.o : for every library of the system an empty one with the names that the game asks for, only for the linker
import sys,subprocess,os
out,clang,ld,nm=sys.argv[1:5]; objs=sys.argv[5:]
names=set(l.split()[-1] for o in objs for l in subprocess.run([nm,"-u",o],capture_output=True,text=True).stdout.splitlines() if l.strip())
have=set(l.split()[-1] for o in objs for l in subprocess.run([nm,"-gU",o],capture_output=True,text=True).stdout.splitlines() if l.strip()); names-=have
CL={"UIKit":["UIScreen","UIApplication","UIView","UIWindow"],"QuartzCore":["CAEAGLLayer"],"OpenGLES":["EAGLContext"],"Foundation":["NSObject","NSAutoreleasePool","NSString"]}
lib={}
for n in sorted(names):
    if n.startswith(("_OBJC_CLASS_$_","_OBJC_METACLASS_$_",".objc_class_name_")): c=n.split("_")[-1]; l=next(k for k,v in CL.items() if c in v)
    elif n.startswith("_gl"): l="OpenGLES"
    elif n.startswith("_al"): l="OpenAL"
    elif n.startswith(("_CF","_kCF")): l="CoreFoundation"
    elif n.startswith("_UI"): l="UIKit"
    elif n.startswith(("_objc","__objc")): l="objc"
    else: l="System"
    lib.setdefault(l,[]).append(n)
print({k:len(v) for k,v in lib.items()},file=sys.stderr); print(lib["System"],lib.get("objc"),file=sys.stderr)
for l,n in sorted(lib.items(),key=lambda t:t[0]!="System"):
    p=f"/System/Library/Frameworks/{l}.framework/{l}" if l not in("System","objc") else {"System":"/usr/lib/libSystem.B.dylib","objc":"/usr/lib/libobjc.A.dylib"}[l]
    s=f"{out}/{l}-exit-asm.s"; open(s,"w").write(".text\n.p2align 2\n"+"".join(f'.globl "{x}"\n"{x}":\n' for x in n)+" bx lr\n")
    subprocess.check_call([clang,"-target","armv6-apple-ios2.0","-c",s,"-o",s[:-2]+".o"]); subprocess.check_call([ld,"-dylib","-arch","armv6","-ios_version_min","2.0","-install_name",p,"-compatibility_version","1","-current_version","1","-o",f"{out}/lib{l}.dylib",s[:-2]+".o"]+([f"{out}/libSystem.dylib"] if l!="System" else []))
    print(f"{out}/lib{l}.dylib")
