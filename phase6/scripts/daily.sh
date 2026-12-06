#!/usr/bin/env bash
# daily.sh - runs one day of the Digital Games Distribution System
# (CSCI 3060U Phase 6, Group 15).
#
# Usage (from any folder; Git Bash on Windows):
#   bash phase6/scripts/daily.sh <sessions_dir> <in_dir> <out_dir>
#
#   sessions_dir  one text file per Front End session (*.txt), run in name order.
#                 Each file holds exactly what one user types: login ... logout.
#   in_dir        today's master files: accounts.txt, games.txt, collection.txt
#   out_dir       created if missing (must differ from in_dir); receives
#                   dtf/<session>.txt           the daily transaction file of each session
#                   frontend_log/<session>.txt  what the Front End printed in that session
#                   merged_dtf.txt              every session's DTF, then an empty one (one 00 record)
#                   accounts.txt, games.txt, collection.txt   tomorrow's master files
#                   backend_log.txt             what the Back End printed (its ERROR lines)
#
# Steps, as the Phase 6 handout lists them:
#   1. run Front End B once per session, saving each DTF in a separate file;
#   2. concatenate the DTFs into the merged daily transaction file;
#   3. run the Back End with the merged daily transaction file as input.
# Front End B is compiled first when its program is missing or older than its source.
# The Front End and the Back End stay separate programs that share only text files.
#
# Optional settings: CXX (C++ compiler; default g++, then clang++),
#                    PYTHON (Python 3; default python3, then python).
# Exit status: 0  the day ran (failed constraints are skipped and listed in backend_log.txt)
#              1  a setup, Front End or Back End problem stopped the day

set -u

die() {
    echo "daily.sh: $*" >&2
    exit 1
}

[ $# -eq 3 ] || die "usage: bash daily.sh <sessions_dir> <in_dir> <out_dir>"
SESSIONS_DIR=$1
IN_DIR=$2
OUT_DIR=$3

SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)
REPO_ROOT=$(cd "$SCRIPT_DIR/../.." && pwd)
FE_DIR="$REPO_ROOT/phase6/frontend_b/app"
FE_PROGRAM="$FE_DIR/distribution-system"
BACKEND="$REPO_ROOT/phase4/src/backend.py"

# ---- Check the inputs ----------------------------------------------------------
[ -d "$SESSIONS_DIR" ] || die "sessions folder not found: $SESSIONS_DIR"
for master in accounts.txt games.txt collection.txt; do
    [ -f "$IN_DIR/$master" ] || die "missing master file: $IN_DIR/$master"
done
mkdir -p "$OUT_DIR" || die "cannot create $OUT_DIR"
[ "$(cd "$IN_DIR" && pwd)" != "$(cd "$OUT_DIR" && pwd)" ] ||
    die "in_dir and out_dir must be different folders (out_dir is overwritten)"

sessions=()
for session in "$SESSIONS_DIR"/*.txt; do
    [ -f "$session" ] && sessions+=("$session")
done
[ ${#sessions[@]} -gt 0 ] || die "no session files (*.txt) in $SESSIONS_DIR"

# ---- Find the tools ------------------------------------------------------------
if [ -z "${CXX:-}" ]; then
    if command -v g++ >/dev/null 2>&1; then CXX=g++
    elif command -v clang++ >/dev/null 2>&1; then CXX=clang++
    else die "no C++ compiler found (install g++, or set CXX)"
    fi
fi

PY=${PYTHON:-}
if [ -z "$PY" ]; then
    for candidate in python3 python; do
        # Run it, not just look it up: Windows has a python3 stub that only opens the Store.
        if "$candidate" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' >/dev/null 2>&1; then
            PY=$candidate
            break
        fi
    done
    [ -n "$PY" ] || die "Python 3 not found (install it, or set PYTHON)"
fi

# ---- Compile Front End B if needed ----------------------------------------------
program=$FE_PROGRAM
[ -f "$FE_PROGRAM.exe" ] && program="$FE_PROGRAM.exe"   # g++ on Windows adds .exe
if [ ! -f "$program" ] ||
   [ -n "$(find "$FE_DIR" -maxdepth 1 \( -name '*.cpp' -o -name '*.h' \) -newer "$program" -print)" ]; then
    echo "Compiling Front End B with $CXX ..."
    "$CXX" -o "$FE_PROGRAM" "$FE_DIR"/*.cpp || die "Front End B did not compile"
    program=$FE_PROGRAM
    [ -f "$FE_PROGRAM.exe" ] && program="$FE_PROGRAM.exe"
fi

# ---- Step 1: one Front End run per session, one DTF per session -------------------
rm -rf "$OUT_DIR/dtf" "$OUT_DIR/frontend_log"
mkdir -p "$OUT_DIR/dtf" "$OUT_DIR/frontend_log"

echo "Step 1: running ${#sessions[@]} Front End session(s)"
for session in "${sessions[@]}"; do
    name=$(basename "$session" .txt)
    dtf="$OUT_DIR/dtf/$name.txt"
    : > "$dtf"
    # Front End B empties its transaction file at every login, so one file = one session.
    if [ "$(tr -d '\r' < "$session" | grep -cx 'login')" -gt 1 ]; then
        echo "  warning: $name logs in more than once; only its last session would be kept" >&2
    fi
    "$program" "$IN_DIR/accounts.txt" "$IN_DIR/games.txt" "$IN_DIR/collection.txt" "$dtf" \
        < "$session" > "$OUT_DIR/frontend_log/$name.txt" 2>&1 ||
        die "Front End B failed on session $name"
    if [ -s "$dtf" ]; then
        echo "  $name -> dtf/$name.txt"
    else
        echo "  warning: $name wrote no transactions (did it log in?)" >&2
    fi
done

# ---- Step 2: merge the DTFs ------------------------------------------------------
echo "Step 2: merging the daily transaction files into merged_dtf.txt"
merged="$OUT_DIR/merged_dtf.txt"
: > "$merged"
for session in "${sessions[@]}"; do
    dtf="$OUT_DIR/dtf/$(basename "$session" .txt).txt"
    [ -s "$dtf" ] || continue
    cat "$dtf" >> "$merged"
    # A file without a final newline would glue its last record to the next file's first.
    [ -z "$(tail -c 1 "$dtf")" ] || echo >> "$merged"
done
# The specification ends the merged file with an empty daily transaction file: one 00 record.
printf '00 %-15s %-2s %s\n' "" "" "000000.00" >> "$merged"

# ---- Step 3: run the Back End on the merged file ------------------------------------
echo "Step 3: running the Back End"
"$PY" "$BACKEND" "$IN_DIR/accounts.txt" "$IN_DIR/games.txt" "$IN_DIR/collection.txt" "$merged" \
    "$OUT_DIR/accounts.txt" "$OUT_DIR/games.txt" "$OUT_DIR/collection.txt" 2>&1 |
    tee "$OUT_DIR/backend_log.txt"
status=${PIPESTATUS[0]}
[ "$status" -eq 0 ] || die "the Back End stopped with exit status $status (see $OUT_DIR/backend_log.txt)"

echo "Done: tomorrow's master files are in $OUT_DIR"
