# Build

`JDK8=FOLDER bash source/android/build.sh android-benchmark.apk` on Ubuntu 24.04 with clang, lld, a JDK 8, python3 and the packages libandroid-23-java, dalvik-exchange, aapt, apksigner and zipalign. Two builds on the computer where it was made had the same contents. Only the signature differs, because every build makes a new key. We haven't built it on a second one.
