#!/bin/bash
# Builds Godot's test binary twice, at the base commit and with the #117799 patch, and runs the unit tests both times.
# Usage: ./build_and_test.sh /path/to/godot-checkout [path/to/scons]
# Needs SCons and the Python zstandard module (for example: pip install scons zstandard).
# The build leaves out the display, audio and most modules (only regex is on), so it fits a machine with no screen;
# some GUI, 3D physics and network tests fail in such a build, with or without the patch. The script prints both lists.
set -uo pipefail
GODOT=$(cd "${1:?path to a Godot checkout}" && pwd)
SCONS=${2:-scons}
HERE=$(cd "$(dirname "$0")" && pwd)
PATCH=$(ls "$HERE"/../0001-*.patch)
BASE=4e91a806c8bd3b28659ab27f64f79a7e8697b58c
FLAGS="platform=linuxbsd target=template_debug tests=yes modules_enabled_by_default=no module_regex_enabled=yes
x11=no wayland=no vulkan=no opengl3=no alsa=no pulseaudio=no dbus=no speechd=no fontconfig=no udev=no"
BIN=bin/godot.linuxbsd.template_debug.x86_64
OUT=$(mktemp -d)
cd "$GODOT"
echo "SCons $($SCONS --version | sed -n 's/.*SCons: v\([0-9][0-9.]*[0-9]\).*/\1/p' | head -1), $(gcc --version | head -1)"
echo "build flags: $(echo $FLAGS)"
for side in base patched; do
  git checkout -q --force --detach "$BASE"
  [ "$side" = patched ] && git apply "$PATCH"
  echo
  echo "== $side ($( [ "$side" = base ] && echo "commit ${BASE:0:7}" || echo "commit ${BASE:0:7} + $(basename "$PATCH")"))"
  $SCONS $FLAGS -j"$(nproc)" > "$OUT/build-$side.log" 2>&1
  echo "build exit $?"
  echo "\$ $BIN --test --test-case=\"*RegEx*\""
  "$BIN" --test --test-case="*RegEx*" 2>/dev/null | grep -E "^\[doctest\] (test cases|assertions|Status)"
  echo "\$ $BIN --test --test-case=\"[RegEx] Lookbehind length limit\""
  "$BIN" --test --test-case="[RegEx] Lookbehind length limit" 2>/dev/null | grep -E "^\[doctest\] (test cases|assertions|Status)"
  echo "\$ $BIN --test   (all unit tests)"
  "$BIN" --test > "$OUT/all-$side.log" 2>/dev/null
  grep -E "^\[doctest\] (test cases|assertions|Status)" "$OUT/all-$side.log"
  grep -E "^TEST CASE:" "$OUT/all-$side.log" | sed 's/^TEST CASE: */  failed: /' | sort -u > "$OUT/failed-$side.txt"
  echo "failing test cases ($(wc -l < "$OUT/failed-$side.txt")):"
  cat "$OUT/failed-$side.txt"
done
git checkout -q --force --detach "$BASE"
echo
if diff -q "$OUT/failed-base.txt" "$OUT/failed-patched.txt" > /dev/null; then
  echo "same failing test cases with and without the patch: yes"
else
  echo "same failing test cases with and without the patch: no"
  diff "$OUT/failed-base.txt" "$OUT/failed-patched.txt"
fi
rm -rf "$OUT"
