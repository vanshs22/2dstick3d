#!/bin/bash
# usage: tools/qcrun.sh scene total step name  -> out/<name>.qcx (one JSON per frame, measured state) + prints tools/qcreport.mjs verdict
cd "$(dirname "$0")/.."; S=$1; N=$2; ST=${3:-3}; D=$4; rm -f out/$D.part*; a=$((N/3)); b=$((2*N/3)); i=0
for r in 0-$((a-1)):$ST $a-$((b-1)):$ST $b-$N:$ST; do i=$((i+1)); QCX=1 FAST=1 node render.mjs $S $r out/_q > out/$D.part$i 2>&1 & done; wait
cat out/$D.part1 out/$D.part2 out/$D.part3 | grep '^QCX ' | sed 's/^QCX //' | sort -t: -k2 -n > out/$D.qcx 2>/dev/null; grep -h "pageerror" out/$D.part* | head -3
node tools/qcreport.mjs out/$D.qcx
