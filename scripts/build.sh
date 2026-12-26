#!/usr/bin/env bash
# build.sh edge|lts configure|build|app|TARGET : build Blender for Android. `app` makes the APK and the Google Play bundle.
# WORK is the folder with edge/, lts/ and lib/ (default: work/). MEM and JOBS keep the computer usable. DEBUGGABLE=ON for a test build.
# Signing: TAB_KEYSTORE, TAB_KEY_ALIAS, TAB_KEYSTORE_PASSWORD. Needs git-lfs, cmake 3.28+, ninja, ccache, JDK 21, Android SDK with the NDK.
set -eu
v=$1; what=$2; here=$(cd "$(dirname "$0")/.." && pwd); . "$here/versions.env"
w=$(realpath "${WORK:-$here/work}"); src=$w/$v; b=$w/build-$v; mkdir -p "$b"
export ANDROID_HOME=${ANDROID_HOME:-~/Android/Sdk}; export ANDROID_NDK_ROOT=$ANDROID_HOME/ndk/$NDK BLENDER_TARGET_ANDROID=ON CCACHE_BASEDIR=$w CCACHE_NOHASHDIR=1
cap(){ systemd-run --user --scope -q -p MemoryMax="${MEM:-15G}" -p MemorySwapMax=2G nice -n 12 "$@"; }
# keep the names of this computer's folders out of the program
map="-ffile-prefix-map=$src=/blender -ffile-prefix-map=$b=/build -ffile-prefix-map=$w=/w -ffile-prefix-map=$ANDROID_NDK_ROOT=/ndk"
[ "$v" = lts ] && { name="Tab3D LTS"; icon=ic_launcher_lts; } || { name=Tab3D; icon=ic_launcher; }
case $what in
configure) cap cmake -G Ninja -S "$src" -B "$b" -C "$src/build_files/cmake/config/blender_release.cmake" \
  -DCMAKE_TOOLCHAIN_FILE="$src/build_files/cmake/platform/platform_android_toolchain.cmake" -DANDROID_ABI=arm64-v8a -DANDROID_NDK_ROOT="$ANDROID_NDK_ROOT" \
  -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_FLAGS="$map" -DCMAKE_CXX_FLAGS="$map" -DWITH_COMPILER_CCACHE=ON \
  -DCMAKE_INSTALL_PREFIX="$b/bin" -DTAB_APP_ID=io.github.theonlyrealagentp.tab3d."$v" -DTAB_APP_NAME="$name" -DTAB_ICON=$icon \
  -DTAB_BUILD="$TAB_BUILD" -DTAB_DEBUGGABLE="${DEBUGGABLE:-OFF}" -DHOST_C_COMPILER=/usr/bin/gcc -DHOST_CXX_COMPILER=/usr/bin/g++ ;;
build) cap ninja -C "$b" -j"${JOBS:-10}" -k "${KEEP:-1}" blender ;;
app) cap ninja -C "$b" -j"${JOBS:-6}" gradle_assemble ;;
*) cap ninja -C "$b" -j"${JOBS:-10}" -k "${KEEP:-1}" "$what" ;;
esac
