#!/usr/bin/env bash
# weekly.sh - runs five days of the Digital Games Distribution System by running
# daily.sh once per day (CSCI 3060U Phase 6, Group 15).
#
# Usage (from any folder; Git Bash on Windows):
#   bash phase6/scripts/weekly.sh <week_dir> <start_dir>
#
#   week_dir   holds day1/sessions ... day5/sessions (one Front End session per .txt file)
#   start_dir  the master files for day 1: accounts.txt, games.txt, collection.txt
#
# Day N runs daily.sh on week_dir/dayN/sessions. It reads the previous day's master files
# (start_dir for day 1, week_dir/day(N-1)/output after that) and writes week_dir/dayN/output.
# The script stops at the first day that fails, so no later day runs on bad files.
# Exit status: 0 all five days ran; 1 a day failed or the arguments are wrong.

set -u

die() {
    echo "weekly.sh: $*" >&2
    exit 1
}

[ $# -eq 2 ] || die "usage: bash weekly.sh <week_dir> <start_dir>"
WEEK_DIR=$1
IN_DIR=$2
DAILY="$(cd "$(dirname "$0")" && pwd)/daily.sh"
[ -f "$DAILY" ] || die "daily.sh not found next to weekly.sh"

for day in 1 2 3 4 5; do
    sessions="$WEEK_DIR/day$day/sessions"
    out="$WEEK_DIR/day$day/output"
    [ -d "$sessions" ] || die "missing $sessions"
    echo "===== Day $day ====="
    bash "$DAILY" "$sessions" "$IN_DIR" "$out" || die "day $day failed, so the days after it were not run"
    IN_DIR=$out    # tomorrow starts from today's new master files
done

echo "Done: the master files after each day are in $WEEK_DIR/day1/output ... $WEEK_DIR/day5/output"