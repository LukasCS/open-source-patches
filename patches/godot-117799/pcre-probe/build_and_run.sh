#!/bin/bash
# Builds probe.c against the PCRE2 copy inside a Godot checkout, with the same defines Godot uses
# (core/string/SCsub), and prints what each lookbehind and lookahead pattern does.
# Usage: ./build_and_run.sh /path/to/godot
set -euo pipefail
GODOT=${1:?path to a Godot checkout}
SRC=$GODOT/thirdparty/pcre2/src
HERE=$(cd "$(dirname "$0")" && pwd)
OUT=$(mktemp -d)
FILES="auto_possess chartables chkdint compile compile_cgroup compile_class config context convert dfa_match error extuni
find_bracket maketables match match_data match_next newline ord2utf pattern_info script_run serialize string_utils study
substitute substring tables ucd valid_utf xclass"
for f in $FILES; do
  gcc -O1 -w -c -DPCRE2_STATIC -DHAVE_CONFIG_H -DSUPPORT_UNICODE -DPCRE2_CODE_UNIT_WIDTH=32 -I"$SRC" "$SRC/pcre2_$f.c" -o "$OUT/$f.o"
done
gcc -O1 -DPCRE2_STATIC -I"$SRC" "$HERE/probe.c" "$OUT"/*.o -o "$OUT/probe"
"$OUT/probe"
