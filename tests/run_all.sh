#!/bin/bash
# Full suite in parallel (3 Dec): every test file runs at the same time in groups of N (default 6), so the suite takes as long as its slowest file, not the sum.
cd "$(dirname "$0")/.."; N=${N:-6}; OUT=${OUT:-/tmp/suite}; mkdir -p $OUT; rm -f $OUT/*.txt; T0=$(date +%s)
ls tests/*.py | grep -v sitecustomize | xargs -P $N -I{} bash -c 'n=$(basename {} .py); t=$(date +%s); [ "$n" = profiles ] && export FF_NO_PROFILE=1; PYTHONPATH=tests timeout 900 python3 {} > '$OUT'/$n.txt 2>&1; rc=$?; echo "$n rc=$rc $(( $(date +%s)-t ))s pass=$(grep -c "^PASS" '$OUT'/$n.txt) fail=$(grep -c "^FAIL" '$OUT'/$n.txt) retired=$(grep -c "^RETIRED" '$OUT'/$n.txt)"' | sort > $OUT/summary.log
# unit tests (Node, no browser)
t=$(date +%s); node --test tests/unit/*.test.js > $OUT/unit.tap 2>&1; UR=$?; U=$(grep -c "^ok " $OUT/unit.tap); UF=$(grep -c "^not ok " $OUT/unit.tap); echo "unit rc=$UR $(( $(date +%s)-t ))s pass=$U fail=$UF" >> $OUT/summary.log
for f in tests/unit/*_test.py; do python3 "$f" >> $OUT/unit.tap 2>&1; done; U=$(grep -c "^ok " $OUT/unit.tap); UF=$(grep -c "^not ok " $OUT/unit.tap) # 5 Dec: Python unit checks too (build)
for x in $(seq 1 $U); do echo "PASS unit"; done > $OUT/unit.txt; for x in $(seq 1 $UF); do echo "FAIL unit"; done >> $OUT/unit.txt
cat $OUT/summary.log; P=$(cat $OUT/*.txt | grep -c "^PASS"); F=$(cat $OUT/*.txt | grep -c "^FAIL"); C=$(grep -c "rc=[^0]" $OUT/summary.log)
LAY(){ c=0; for f in $(grep -l "^# layer: $1" tests/*.py 2>/dev/null); do n=$(basename $f .py); c=$((c+$(grep -c "^PASS" $OUT/$n.txt 2>/dev/null))); done; echo $c; }
echo "PYRAMID unit $U · integration $(LAY integration) · end-to-end $(LAY e2e)"
echo "TOTAL $P pass, $F fail, $C files stopped early, $(( $(date +%s)-T0 )) s"
