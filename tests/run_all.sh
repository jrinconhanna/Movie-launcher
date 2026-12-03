#!/bin/bash
# Full suite in parallel (3 Dec): every test file runs at the same time in groups of N (default 6), so the suite takes as long as its slowest file, not the sum.
cd "$(dirname "$0")/.."; N=${N:-6}; OUT=${OUT:-/tmp/suite}; mkdir -p $OUT; rm -f $OUT/*.txt; T0=$(date +%s)
ls tests/*.py | xargs -P $N -I{} bash -c 'n=$(basename {} .py); t=$(date +%s); timeout 900 python3 {} > '$OUT'/$n.txt 2>&1; rc=$?; echo "$n rc=$rc $(( $(date +%s)-t ))s pass=$(grep -c "^PASS" '$OUT'/$n.txt) fail=$(grep -c "^FAIL" '$OUT'/$n.txt) retired=$(grep -c "^RETIRED" '$OUT'/$n.txt)"' | sort > $OUT/summary.log
cat $OUT/summary.log; P=$(cat $OUT/*.txt | grep -c "^PASS"); F=$(cat $OUT/*.txt | grep -c "^FAIL"); C=$(grep -c "rc=[^0]" $OUT/summary.log)
echo "TOTAL $P pass, $F fail, $C files stopped early, $(( $(date +%s)-T0 )) s"
