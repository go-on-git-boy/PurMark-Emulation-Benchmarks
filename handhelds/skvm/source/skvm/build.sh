#!/bin/bash
# build.sh OUT.jar [check number] [one scene] : needs a JDK 8 (its folder in JDK8), ProGuard 5 or later for the phones' check marks (StackMap), and python3.
# stubs/ holds empty stand-ins for the phone's classes, only to compile against; none of them goes into the file.
set -e; OUT=$(realpath -m "$1"); cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1; J=${JDK8:-/usr/lib/jvm/java-8-openjdk-amd64}; B=$(mktemp -d); mkdir $B/s $B/c $B/g
python3 ../jgen.py 120,152,62,2222,"KOREAN PHONE" $B/g ${2:-$(cat check)} $3; sed -i "s/static final int W=/static final int NSMALL=$(tail -1 $B/g/names),PICTURES=$(head -1 $B/g/names | wc -w),W=/" $B/g/Data.java
$J/bin/javac -nowarn -g:none -source 1.3 -target 1.3 -d $B/s $(find stubs -name '*.java' | LC_ALL=C sort) 2>/dev/null; $J/bin/javac -nowarn -g:none -source 1.3 -target 1.3 -cp $B/s -d $B/c src/*.java $B/g/*.java
proguard -injars $B/c -outjars $B/p.jar -libraryjars $B/s -libraryjars $J/jre/lib/rt.jar -microedition -dontoptimize -dontobfuscate -dontnote -dontwarn -keep 'public class Benchmark' > $B/log || { cat $B/log; exit 1; }
python3 pack.py $B/p.jar $B/g/names "$OUT"
