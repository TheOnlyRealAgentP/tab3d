#!/usr/bin/env bash
# fetch.sh edge|lts : download Blender at the pinned commit and put the Android changes on it. About 6 GB, mostly libraries.
set -eu
v=$1; cd "$(dirname "$0")/.."; . ./versions.env; mkdir -p work/lib; w=$PWD/work
base=$([ "$v" = lts ] && echo "$LTS_BASE" || echo "$EDGE_BASE")
[ -d "$w/blender" ] || GIT_LFS_SKIP_SMUDGE=1 git clone --filter=blob:none --no-checkout "$BLENDER_REPO" "$w/blender"
get_lib(){ [ -d "$w/lib/$1" ] || git clone --filter=blob:none --no-checkout "${BLENDER_REPO%/*}/lib-$1.git" "$w/lib/$1"; git -C "$w/lib/$1" checkout -q "$2"; }
get_lib android_arm64 "$LIB_ANDROID"; get_lib linux_x64 "$LIB_LINUX"
[ -d "$w/$v" ] && { echo "$w/$v exists already; remove it to start again"; exit 0; }
git -C "$w/blender" worktree add --detach "$w/$v" "$base"
for p in patches/"$v"/*.patch; do echo "$p"; git -C "$w/$v" apply --index --binary --whitespace=nowarn "$PWD/$p"; done
for l in android_arm64 linux_x64; do rmdir "$w/$v/lib/$l" 2>/dev/null || true; ln -sfn "../../lib/$l" "$w/$v/lib/$l"; done
echo "ready: $w/$v"
