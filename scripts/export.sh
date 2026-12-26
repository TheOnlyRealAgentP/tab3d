#!/usr/bin/env bash
# export.sh edge|lts SOURCE_TREE : write the changes of a work tree back into patches/, one file per commit after the port itself
set -eu
v=$1; src=$(realpath "$2"); cd "$(dirname "$0")/.."; . ./versions.env; out=patches/$v
base=$([ "$v" = lts ] && echo "$LTS_BASE" || echo "$EDGE_BASE")
[ -z "$(git -C "$src" status --porcelain)" ] || { echo "commit the changes in $src first"; exit 1; }
port=$(git -C "$src" log --first-parent --reverse --format=%h "$base..HEAD" | head -1)
rm -f "$out"/*.patch; g(){ git -C "$src" "$@"; }
{ echo "The Android port: Blender's android branch (Jonas Holzman and others), brainzman's android-demo, simfeo/blender."; echo; g diff --binary --full-index "$base" "$port"; } > "$out/0001-android-port.patch"
n=2; for c in $(g log --first-parent --reverse --format=%h "$port..HEAD"); do
  f=$(g log -1 --format=%f "$c" | cut -c1-60); { g log -1 --format=%B "$c" | grep -v '^Co-Authored-By' ; g diff --binary --full-index "$c^" "$c"; } > "$out/$(printf %04d $n)-$f.patch"; n=$((n+1)); done
# the patches must give exactly the same files
t=$(mktemp -d); trap 'rm -rf "$t"' EXIT; export GIT_INDEX_FILE=$t/index; g read-tree "$base"
for p in "$out"/*.patch; do g apply --cached --binary --whitespace=nowarn "$PWD/$p"; done
[ "$(g write-tree)" = "$(g rev-parse 'HEAD^{tree}')" ] && echo "$v: $((n-1)) patches, same as the source tree" || { echo "$v: the patches do not give the same files"; exit 1; }
