#!/bin/bash
# build.sh OUT.jar : needs a JDK 8 (its folder in JDK8), ProGuard 5 or later for the phones' check marks (StackMap), and python3.
# stubs/ holds empty stand-ins for the phone's classes, only to compile against; none of them goes into the file.
set -e; cd "$(dirname "$0")"; OUT=$(realpath -m "$1"); J=${JDK8:-/usr/lib/jvm/java-8-openjdk-amd64}; B=$(mktemp -d); mkdir $B/s $B/c
$J/bin/javac -nowarn -g:none -source 1.3 -target 1.3 -d $B/s $(find stubs -name '*.java' | LC_ALL=C sort) 2>/dev/null; $J/bin/javac -nowarn -g:none -source 1.3 -target 1.3 -cp $B/s -d $B/c src/*.java
${PROGUARD:-proguard} -injars $B/c -outjars $B/p.jar -libraryjars $B/s -libraryjars $(ls $J/jre/lib/rt.jar $J/lib/openjdk/jre/lib/rt.jar 2>/dev/null | head -1) -microedition -dontoptimize -dontobfuscate -dontnote -dontwarn -keep 'public class Benchmark' > $B/log || { cat $B/log; exit 1; }
python3 pack.py $B/p.jar "$OUT"; rm -r $B
