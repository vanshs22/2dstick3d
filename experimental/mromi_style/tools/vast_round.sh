#!/bin/bash
# One GPU round on Vast.ai, run from a machine that has VAST_API_KEY (HTTPS to console.vast.ai only, no SSH).
#   rent the cheapest good single GPU -> it runs tools/vast_box.sh from BRANCH -> poll its log -> decode the result files -> DESTROY the instance
#   -> commit the results to experimental/mromi_style/rounds/<ROUND>/ on BRANCH and push.
# The instance is destroyed on every exit path: normal end, error, INT/TERM/HUP (handled at once, within ~30 s), and a separate
# watchdog process destroys it at the hard stop even if this script is killed outright. The run ends by itself within MAX_MIN minutes.
# Prints one status line a minute from the first minute. The account's instance list is printed at the end.
# usage: VAST_API_KEY=... bash experimental/mromi_style/tools/vast_round.sh <branch> <round-name> "<video> <video> ..." [MODE=all|voice|stills|render|demo]
# env: GL=<flag set> to skip the GL probe (an earlier round's working set), IMAGE (default nvidia/cuda:12.4.1-base-ubuntu22.04: small, quick to pull)
#      BUDGET (default 0.10 USD: GPU + storage + network; the instance is destroyed before it is reached), DISK (GB, default 30)
#      MAX_PRICE ($/h, default 0.10), MAX_MIN (default 95: the run never goes past this, so it ends before a 2-hour background limit), PULL_MIN (default 4: destroy if the instance is not running by then, i.e. a slow image pull), NOLOG_MIN (default 6: destroy if the box has printed nothing that long after it started running), GPUS (default "RTX 3060,RTX 3070,RTX 3080,RTX 4060,RTX 4060 Ti,RTX 3060 Ti")
set -u
BRANCH=$1; ROUND=$2; VIDEOS=$3; MODE=${4:-all}
: "${VAST_API_KEY:?set VAST_API_KEY}"
START=$(date +%s); MAX_MIN=${MAX_MIN:-95}; NOLOG_MIN=${NOLOG_MIN:-6}; BUDGET=${BUDGET:-0.10}; DISK=${DISK:-30}
TOKEN=$(head -c 12 /dev/urandom | od -An -tx1 | tr -d ' \n'); IMAGE=${IMAGE:-nvidia/cuda:12.4.1-base-ubuntu22.04}; PULL_MIN=${PULL_MIN:-4}; MAX_PRICE=${MAX_PRICE:-0.10}; GPUS=${GPUS:-"RTX 3060,RTX 3070,RTX 3080,RTX 4060,RTX 4060 Ti,RTX 3060 Ti,RTX 2060,RTX 2070,RTX 2080,RTX 3050,GTX 1080 Ti"}
MARGIN=${MARGIN:-0.01}; BWGB=${BWGB:-3.5}; MIN_CAP=${MIN_CAP:-25}   # small budgets: MARGIN=0.004 BWGB=1.5 MIN_CAP=15
API=${VAST_API:-https://console.vast.ai/api/v0}; H="Authorization: Bearer $VAST_API_KEY"
ROOT=$(git rev-parse --show-toplevel); OUT=$ROOT/experimental/mromi_style/rounds/$ROUND; mkdir -p $OUT; LOG=$OUT/instance.log
ID=""
destroy() {
  [ -n "$ID" ] || return 0
  for i in 1 2 3 4 5; do
    curl -s -m 30 -X DELETE -H "$H" $API/instances/$ID/ >/dev/null
    sleep 3; curl -s -m 20 -H "$H" "$API/instances/" | python3 -c "import sys,json;ids=[str(x['id']) for x in json.load(sys.stdin).get('instances',[])];sys.exit(1 if '$ID' in ids else 0)" && { echo "destroyed instance $ID"; ID=""; return 0; }
  done; echo "!!! instance $ID may still be running: destroy it in the Vast console NOW"
}
trap 'destroy; echo "instances on the account now:"; curl -s -m 30 -H "$H" "$API/instances/" | python3 -c "import sys,json;print([ (x[\"id\"],x.get(\"actual_status\")) for x in json.load(sys.stdin).get(\"instances\",[])])"' EXIT
# A signal must destroy the instance at once. Bash runs a trap only after the foreground command ends, so every wait in this
# script is a background sleep + wait (wait returns as soon as a signal comes), and curl calls are kept short.
nap() { sleep "$1" & wait $!; }
stop_watchdog() { [ -f "/tmp/vast_wd_$ROUND.pid" ] || return 0; W=$(cat /tmp/vast_wd_$ROUND.pid); pkill -P "$W" 2>/dev/null; kill "$W" 2>/dev/null; : > /tmp/vast_wd_$ROUND.pid; }
on_sig() { trap '' INT TERM HUP; echo "signal: destroying instance ${ID:-none} now"; kill $(jobs -p) 2>/dev/null; destroy; [ -z "$ID" ] && stop_watchdog; exit 143; }
trap on_sig INT TERM HUP
# 1. cheapest verified offer
Q=$(python3 - "$GPUS" "$MAX_PRICE" <<'E'
import json, sys, os
g=[x.strip() for x in sys.argv[1].split(',')]
print(json.dumps({"verified":{"eq":True},"rentable":{"eq":True},"rented":{"eq":False},"num_gpus":{"eq":1},"gpu_name":{"in":g},
 "reliability2":{"gte":float(os.environ.get('MIN_REL','0.99'))},"inet_down":{"gte":float(os.environ.get('MIN_DOWN','800'))},"inet_up":{"gte":float(os.environ.get('MIN_UP','200'))},"disk_space":{"gte":30},"inet_down_cost":{"lte":0.005},"inet_up_cost":{"lte":0.01},"cpu_cores_effective":{"gte":8},"cpu_ram":{"gte":16000},"direct_port_count":{"gte":1},
 "dph_total":{"lte":float(sys.argv[2])},"type":"on-demand","order":[["dph_total","asc"]],"limit":64}))
E
)
# hosts: skip countries in AVOID_GEO and machines in tools/vast_bad_hosts.txt (hosts whose image pull failed before);
# among the rest take the cheapest in PREFER_GEO if any, else the cheapest overall
BAD=$(dirname "$0")/vast_bad_hosts.txt; AVOID_GEO=${AVOID_GEO:-"Poland, PL"}; PREFER_GEO=${PREFER_GEO:-"US,CA"}
OFFER=$(curl -s -m 60 -G -H "$H" --data-urlencode "q=$Q" $API/bundles/ | AVOID_GEO="$AVOID_GEO" PREFER_GEO="$PREFER_GEO" BAD="$BAD" python3 -c "
import sys,json,os; o=json.load(sys.stdin).get('offers',[])
bad=set(l.split()[0] for l in open(os.environ['BAD']) if l.strip() and not l.startswith('#')) if os.path.exists(os.environ['BAD']) else set()
geo=lambda x: (x.get('geolocation') or '')
cc=lambda x: geo(x).split(',')[-1].strip()
av=[a.strip() for a in os.environ['AVOID_GEO'].split(';') if a.strip()] + [a.strip() for a in os.environ['AVOID_GEO'].split(',') if len(a.strip())==2]
ok=[x for x in o if str(x.get('machine_id')) not in bad and str(x.get('host_id')) not in bad and not any(a and (a==geo(x) or a==cc(x) or a in geo(x)) for a in av)]
print(f'{len(o)} offers, {len(o)-len(ok)} skipped (avoided country or bad host)', file=sys.stderr)
if not ok: sys.exit('no offer under the price cap outside the avoided hosts')
pref=[x for x in ok if cc(x) in [p.strip() for p in os.environ['PREFER_GEO'].split(',')]]
x=(pref or ok)[0]; print(x['id'], x['dph_total'], x.get('storage_cost') or 0, x.get('inet_down_cost') or 0, x.get('inet_up_cost') or 0, x['gpu_name'].replace(' ','_'), x.get('cpu_cores_effective'), (x.get('geolocation') or '').replace(' ','_'), x.get('machine_id'), x.get('host_id'))") || { echo "offer search failed"; exit 1; }
echo "offer: $OFFER"; read OID DPH STO IDN IUP GNAME _ OGEO MID HID <<<"$OFFER"
# spend cap: price per hour = GPU price + storage for DISK GB (counted on top even if dph_total already has it), plus downloads
# (image ~1 GB, source 0.4 GB, npm/models/textures ~1.5 GB: 3.5 GB counted) and uploads (0.1 GB). The run stops at BUDGET - $0.01.
read RATE BW CAP_MIN WORST <<<"$(python3 -c "
r=$DPH+$STO*$DISK/730; bw=$BWGB*$IDN+0.1*$IUP; cap=min(int(($BUDGET-$MARGIN-bw)/r*60), $MAX_MIN); print(round(r,4), round(bw,4), cap, round(r*cap/60+bw,3))")"
echo "price $RATE USD/h + about $BW USD network: hard stop after $CAP_MIN min, worst case $WORST USD (budget $BUDGET)"
[ "$CAP_MIN" -ge "$MIN_CAP" ] || { echo "no offer cheap enough for a useful run inside $BUDGET USD: nothing rented"; exit 1; }
PRE=$(date +%s); BOX_END_EPOCH=$(( PRE + (CAP_MIN - 6) * 60 ))
# 2. create (the container's command is the box script, so its output is the instance log)
BOX="(command -v curl >/dev/null || (apt-get update -qq && apt-get install -y -qq curl ca-certificates)) >/dev/null 2>&1; curl -fsSL https://raw.githubusercontent.com/vanshs22/2dstick3d/$BRANCH/experimental/mromi_style/tools/${BOX_SCRIPT:-vast_box.sh} -o /root/box.sh && bash /root/box.sh"
BODY=$(python3 -c "
import json,sys
env={'BRANCH':sys.argv[2],'VIDEOS':sys.argv[3],'MODE':sys.argv[4],'NVIDIA_DRIVER_CAPABILITIES':'all','TOKEN':sys.argv[7],'BOX_END_EPOCH':sys.argv[8],'-p 8000:8000':'1'}
if sys.argv[6]: env['GL']=sys.argv[6]
import os as _o, json as _j
if _o.environ.get('EXTRA_ENV'): env.update(_j.loads(_o.environ['EXTRA_ENV']))   # EXTRA_ENV='{"PART":"1-180"}': more env for a custom BOX_SCRIPT
import os
if os.environ.get('P'): env['P']=os.environ['P']
if os.environ.get('FRAMES'): env['FRAMES']=os.environ['FRAMES']   # FRAMES=<n>: a demo renders n frames (default 150); a full 30 s story is 910+
print(json.dumps({'client_id':'me','image':sys.argv[5],'disk':int(sys.argv[9]),'runtype':'args','args':['bash','-c',sys.argv[1]],'env':env}))" "$BOX" "$BRANCH" "$VIDEOS" "$MODE" "$IMAGE" "${GL:-}" "$TOKEN" "$BOX_END_EPOCH" "$DISK")
R=$(curl -s -m 60 -X PUT -H "$H" -H "Content-Type: application/json" -d "$BODY" $API/asks/$OID/); echo "create: $R"
ID=$(echo "$R" | python3 -c "import sys,json;print(json.load(sys.stdin).get('new_contract') or '')"); [ -n "$ID" ] || { echo "create failed"; exit 1; }
RENT=$PRE; END=$(( RENT + (CAP_MIN - 3) * 60 )); HARD=$(( RENT + CAP_MIN * 60 - 40 ))
echo "instance $ID rented at $(date -u +%T); polling stops at $(date -u -d @$END +%T), destroyed by $(date -u -d @$HARD +%T) at the latest"
( setsid bash -c "sleep $(( HARD - $(date +%s) + 60 )); curl -s -m 20 -X DELETE -H '$H' $API/instances/$ID/ >/dev/null; echo watchdog destroyed $ID" </dev/null >>/tmp/vast_wd_$ROUND.log 2>&1 & echo $! > /tmp/vast_wd_$ROUND.pid )
echo "watchdog: instance $ID is destroyed at $(date -u -d @$(( HARD + 60 )) +%T) even if this script is killed"
spent() { python3 -c "print(round($RATE*($(date +%s)-$RENT)/3600+$BW,3))"; }
# 3. poll every 60 s: one status line per poll (instance state + last box ==LOG== line); small log tail for progress
inst() { curl -s -m 30 -H "$H" $API/instances/$ID/ | python3 -c "
import sys,json
try: d=json.load(sys.stdin).get('instances') or {}
except Exception: d={}
if isinstance(d,list): d=d[0] if d else {}
p=((d.get('ports') or {}).get('8000/tcp') or [{}])[0].get('HostPort','')
print(d.get('actual_status') or '?', d.get('public_ipaddr') or '-', p or '-', (d.get('status_msg') or '').replace(' ','_')[:80] or '-')" 2>/dev/null || echo "? - - api_error"; }
getlog() { # $1 = tail lines; writes $LOG; never hangs (every curl has a time limit)
  local R U; R=$(curl -s -m 30 -X PUT -H "$H" -H "Content-Type: application/json" -d "{\"tail\":\"$1\"}" $API/instances/request_logs/$ID/)
  U=$(echo "$R" | python3 -c "import sys,json;print(json.load(sys.stdin).get('result_url',''))" 2>/dev/null)
  [ -n "$U" ] || { echo "  (log request: $(echo "$R" | head -c 200))"; return 1; }
  for i in $(seq 1 15); do nap 4; curl -sf -m 30 "$U" -o $LOG.tmp && [ -s $LOG.tmp ] && { mv $LOG.tmp $LOG; return 0; }; done
  echo "  (log not ready at result_url after 60 s)"; return 1; }
SEEN=0; DONE=0; RUNAT=0
while [ $(date +%s) -lt $END ]; do
  nap ${POLL:-60}; read ST IP PORT MSG <<<"$(inst)"
  getlog 300 && L=$(grep -o '==LOG==.*' $LOG | tail -1) || L=""
  [ -n "$L" ] && SEEN=1
  echo "[$(( ($(date +%s) - RENT) / 60 ))m spent~$(spent) USD] instance=$ST $MSG | ${L:-no box log yet}"
  [ -f $LOG ] && grep -q '==DONE==' $LOG && { DONE=1; break; }
  [ $RUNAT = 0 ] && [ "$ST" = running ] && { RUNAT=$(date +%s); echo "box running after $(( (RUNAT - RENT) / 60 )) min (image pulled)"; }
  if [ $RUNAT = 0 ] && [ $(date +%s) -gt $(( RENT + PULL_MIN * 60 )) ]; then echo "FAIL FAST: instance not running after $PULL_MIN min (image pull too slow: $ST $MSG)"; echo "$MID host=$HID $OGEO pull failed $(date -u +%F) round=$ROUND" >> "$BAD"; break; fi
  if [ $RUNAT != 0 ] && [ $SEEN = 0 ] && [ $(date +%s) -gt $(( RUNAT + NOLOG_MIN * 60 )) ]; then echo "FAIL FAST: no box log $NOLOG_MIN min after it started running ($ST $MSG)"; break; fi
  case $ST in exited|offline|stopped) echo "instance $ST: stopping"; break;; esac
done
[ $DONE = 1 ] || echo "no ==DONE== (time limit, fail fast or instance stopped): collecting what exists, then destroying"
# 4. collect: HTTP first (files the box listed with ==OUT==), log dump as the fallback (only after ==DONE==)
read ST IP PORT MSG <<<"$(inst)"; getlog 5000 >/dev/null || true
MISS=0
for f in $( [ -f $LOG ] && grep -o '==OUT== [^ ]*' $LOG | awk '{print $2}' | sort -u ); do
  [ $(date +%s) -lt $HARD ] || { echo "spend cap reached: skipping $f"; MISS=1; continue; }
  if [ "$IP" != - ] && [ "$PORT" != - ] && curl -sf -m 60 -o $OUT/$f "http://$IP:$PORT/$TOKEN/$f"; then echo "got $f ($(stat -c %s $OUT/$f) bytes)"; else echo "http failed: $f"; rm -f $OUT/$f; MISS=1; fi
done
if [ $MISS = 1 ] && [ $DONE = 1 ] && [ $(( HARD - $(date +%s) )) -gt 100 ]; then
  echo "fetching the base64 dump from the log"; for i in 1 2; do getlog 20000 && grep -q '==DUMPED==' $LOG && break; nap 30; done
  python3 - $LOG $OUT <<'E'
import sys, base64, os, re
L=open(sys.argv[1], errors='replace').read().splitlines(); out=sys.argv[2]; cur=None; buf=[]
for l in L:
    m=re.search(r'==FILE (.+?)==$', l)
    if m: cur=m.group(1); buf=[]; continue
    if l.endswith('==END==') and cur:
        if not os.path.exists(os.path.join(out, cur)): open(os.path.join(out, cur), 'wb').write(base64.b64decode(''.join(buf))); print('file', cur)
        cur=None; continue
    if cur: buf.append(l.strip().split(' ')[-1])
E
fi
destroy; echo "estimated spend: $(spent) USD (budget $BUDGET)"; [ -z "$ID" ] && stop_watchdog
# keep the readable part of the log
[ -f $LOG ] && python3 - $LOG $OUT <<'E'
import sys, os
L=open(sys.argv[1], errors='replace').read().split('==DONE==')[0].splitlines()
open(os.path.join(sys.argv[2], 'box.log'), 'w').write('\n'.join(L)[-200000:])
E
rm -f $LOG
cd $ROOT && git add experimental/mromi_style/rounds/$ROUND experimental/mromi_style/tools/vast_bad_hosts.txt 2>/dev/null; git add experimental/mromi_style/rounds/$ROUND && git commit -qm "GPU round $ROUND results ($VIDEOS)" && git pull -q --rebase origin $BRANCH && git push -q origin HEAD:$BRANCH && echo "pushed results to $BRANCH"
