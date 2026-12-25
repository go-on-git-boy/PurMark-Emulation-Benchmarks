#!/bin/bash
# build.sh OUT.apk [-DPART=n, -DTIME] : needs on Ubuntu 24.04 clang, lld, a JDK 8 (JDK8=its folder), libandroid-23-java, dalvik-exchange, aapt, apksigner, zipalign
set -e; D=$(cd "$(dirname "$0")"; pwd); OUT=$(realpath -m "$1"); shift; B=$(mktemp -d); A=${ANDROID_JAR:-/usr/lib/android-sdk/platforms/android-23/android.jar}; J=${JDK8:-/usr/lib/jvm/java-8-openjdk-amd64}; X=; [ -f "$D/expect.h" ] && X="-include $D/expect.h"
echo > $B/n.c; for a in armeabi-v7a:armv7a-linux-androideabi:"-mfloat-abi=softfp -mfpu=vfpv3-d16" arm64-v8a:aarch64-linux-android: x86:i686-linux-android:"-msse2 -mfpmath=sse" x86_64:x86_64-linux-android:; do IFS=: read n t f <<< "$a"; L=$B/apk/lib/$n; mkdir -p $L $B/$n
  F="-target ${t}21 $f -O2 -fPIC -fvisibility=hidden -ffreestanding -fno-stack-protector -ffast-math -fno-math-errno -Wno-everything -DHOT= -isystem $D/jni/inc"
  clang $F $X "$@" -c "$D/jni/main.c" -o $B/$n/main.o; clang $F -c "$D/jni/divide.c" -o $B/$n/divide.o; grep -o "gl[A-Z][A-Za-z0-9]*(" "$D/../common/gl2.h" | tr -d "(" | sort -u | sed 's/.*/__attribute__((visibility("default"))) void &(void) {}/' > $B/$n/gl.c
  clang $F -c $B/$n/gl.c -o $B/$n/gl.o; ld.lld-18 -shared -soname libGLESv2.so -o $B/$n/libGLESv2.so $B/$n/gl.o
  ld.lld-18 -shared -s -soname libbench.so --no-undefined --hash-style=both --build-id=none -z max-page-size=16384 -z noexecstack -Bsymbolic -o $L/libbench.so $B/$n/main.o $B/$n/divide.o $B/$n/libGLESv2.so; done
mkdir -p $B/cls; "$J/bin/javac" -nowarn -source 1.7 -target 1.7 -bootclasspath "$A" -d $B/cls "$D"/src/org/emulatorbenchmark/android/*.java 2>&1 | grep -v "^Note\|warning" || true
dalvik-exchange --dex --output=$B/apk/classes.dex $B/cls; aapt package -f -S "$D/res" -M "$D/AndroidManifest.xml" -I "$A" -F $B/res.apk; (cd $B/apk && unzip -qo ../res.apk)
python3 "$D/pack.py" $B/apk $B/plain.apk; zipalign -f 4 $B/plain.apk $B/flat.apk # signed with a key made just now, as every test build is; so only the signature differs from build to build
"$J/bin/keytool" -genkeypair -keystore $B/k.jks -storepass benchmark -keypass benchmark -alias b -keyalg RSA -keysize 2048 -validity 20000 -dname "CN=Emulator Benchmark" 2>/dev/null; apksigner sign --ks $B/k.jks --ks-pass pass:benchmark --min-sdk-version 8 --out "$OUT" $B/flat.apk; rm -f "$OUT.idsig"
