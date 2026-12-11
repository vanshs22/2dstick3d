#!/bin/bash
# One GPU round on Vast.ai, run from a machine that has VAST_API_KEY (HTTPS to console.vast.ai only, no SSH).
#   rent the cheapest good single GPU -> it runs tools/vast_box.sh from BRANCH -> poll its log -> decode the result files -> DESTROY the instance
#   -> commit the results to experimental/mromi_style/rounds/<ROUND>/ on BRANCH and push.
# The instance is destroyed on every exit path (trap), and at MAX_MIN minutes at the latest. The account's instance list is printed at the end.
# usage: VAST_API_KEY=... bash experimental/mromi_style/tools/vast_round.sh <branch> <round-name> "<video> <video> ..." [MODE=all|voice|stills]
# env: GL=<flag set> to skip the GL probe (an earlier round's working set), IMAGE (default the playwright image: Node 22 + Chrome libs, fast setup)
#      MAX_PRICE ($/h, default 0.20), MAX_MIN (default 150), GPUS (default "RTX 3060,RTX 3070,RTX 3080,RTX 4060,RTX 4060 Ti,RTX 3060 Ti")
set -u
BRANCH=$1; ROUND=$2; VIDEOS=$3; MODE=${4:-all}
: "${VAST_API_KEY:?set VAST_API_KEY}"
IMAGE=${IMAGE:-mcr.microsoft.com/playwright:v1.49.1-noble}; MAX_PRICE=${MAX_PRICE:-0.20}; MAX_MIN=${MAX_MIN:-150}; GPUS=${GPUS:-"RTX 3060,RTX 3070,RTX 3080,RTX 4060,RTX 4060 Ti,RTX 3060 Ti"}
API=https://console.vast.ai/api/v0; H="Authorization: Bearer $VAST_API_KEY"
ROOT=$(git rev-parse --show-toplevel); OUT=$ROOT/experimental/mromi_style/rounds/$ROUND; mkdir -p $OUT; LOG=$OUT/instance.log
ID=""
destroy() {
  [ -n "$ID" ] || return 0
  for i in 1 2 3 4 5; do
    curl -s -X DELETE -H "$H" $API/instances/$ID/ >/dev/null
    sleep 5; curl -s -H "$H" "$API/instances/" | python3 -c "import sys,json;ids=[str(x['id']) for x in json.load(sys.stdin).get('instances',[])];sys.exit(1 if '$ID' in ids else 0)" && { echo "destroyed instance $ID"; ID=""; return 0; }
  done; echo "!!! instance $ID may still be running: destroy it in the Vast console NOW"
}
trap 'destroy; echo "instances on the account now:"; curl -s -H "$H" "$API/instances/" | python3 -c "import sys,json;print([ (x[\"id\"],x.get(\"actual_status\")) for x in json.load(sys.stdin).get(\"instances\",[])])"' EXIT
trap 'exit 130' INT TERM
# 1. cheapest verified offer
Q=$(python3 - "$GPUS" "$MAX_PRICE" <<'E'
import json, sys
g=[x.strip() for x in sys.argv[1].split(',')]
print(json.dumps({"verified":{"eq":True},"rentable":{"eq":True},"rented":{"eq":False},"num_gpus":{"eq":1},"gpu_name":{"in":g},
 "reliability2":{"gte":0.98},"inet_down":{"gte":300},"disk_space":{"gte":50},"cpu_cores_effective":{"gte":8},"cpu_ram":{"gte":16000},
 "dph_total":{"lte":float(sys.argv[2])},"type":"on-demand","order":[["dph_total","asc"]],"limit":5}))
E
)
OFFER=$(curl -s -G -H "$H" --data-urlencode "q=$Q" $API/bundles/ | python3 -c "
import sys,json; o=json.load(sys.stdin).get('offers',[])
if not o: sys.exit('no offer under the price cap')
x=o[0]; print(x['id'], x['gpu_name'], round(x['dph_total'],3), x.get('cpu_cores_effective'), x.get('geolocation'))") || { echo "offer search failed"; exit 1; }
echo "offer: $OFFER"; OID=${OFFER%% *}
# 2. create (the container's command is the box script, so its output is the instance log)
BOX="(command -v curl >/dev/null || (apt-get update -qq && apt-get install -y -qq curl ca-certificates)) >/dev/null 2>&1; curl -fsSL https://raw.githubusercontent.com/vanshs22/2dstick3d/$BRANCH/experimental/mromi_style/tools/vast_box.sh -o /root/box.sh && bash /root/box.sh"
BODY=$(python3 -c "
import json,sys
env={'BRANCH':sys.argv[2],'VIDEOS':sys.argv[3],'MODE':sys.argv[4],'NVIDIA_DRIVER_CAPABILITIES':'all'}
if sys.argv[6]: env['GL']=sys.argv[6]
print(json.dumps({'client_id':'me','image':sys.argv[5],'disk':50,'runtype':'args','args':['bash','-c',sys.argv[1]],'env':env}))" "$BOX" "$BRANCH" "$VIDEOS" "$MODE" "$IMAGE" "${GL:-}")
R=$(curl -s -X PUT -H "$H" -H "Content-Type: application/json" -d "$BODY" $API/asks/$OID/); echo "create: $R"
ID=$(echo "$R" | python3 -c "import sys,json;print(json.load(sys.stdin).get('new_contract') or '')"); [ -n "$ID" ] || { echo "create failed"; exit 1; }
echo "instance $ID rented at $(date -u +%T)"
# 3. poll the log until ==DONE== (or MAX_MIN)
getlog() { U=$(curl -s -X PUT -H "$H" -H "Content-Type: application/json" -d '{"tail":"2000000"}' $API/instances/request_logs/$ID/ | python3 -c "import sys,json;print(json.load(sys.stdin).get('result_url',''))" 2>/dev/null)
  [ -n "$U" ] || return 1; for i in 1 2 3 4 5 6; do sleep 4; curl -sf "$U" -o $LOG.tmp && { mv $LOG.tmp $LOG; return 0; }; done; return 1; }
END=$(( $(date +%s) + MAX_MIN * 60 ))
while [ $(date +%s) -lt $END ]; do
  sleep 90; getlog || continue
  grep '^==LOG==' $LOG | tail -1
  grep -q '^==DONE==' $LOG && break
done
grep -q '^==DONE==' $LOG || echo "TIMEOUT after $MAX_MIN min: destroying with partial results"
destroy
# 4. decode files, keep the readable log, commit
python3 - $LOG $OUT <<'E'
import sys, base64, os
L=open(sys.argv[1], errors='replace').read().splitlines(); out=sys.argv[2]; cur=None; buf=[]; keep=[]
for l in L:
    if l.startswith('==FILE '): cur=l[7:].rstrip('='); buf=[]; continue
    if l == '==END==' and cur: open(os.path.join(out, cur), 'wb').write(base64.b64decode(''.join(buf))); print('file', cur); cur=None; continue
    if cur: buf.append(l.strip())
    else: keep.append(l)
open(os.path.join(out, 'box.log'), 'w').write('\n'.join(keep)[-200000:])
E
rm -f $LOG
cd $ROOT && git add experimental/mromi_style/rounds/$ROUND && git commit -qm "GPU round $ROUND results ($VIDEOS)" && git pull -q --rebase origin $BRANCH && git push -q origin HEAD:$BRANCH && echo "pushed results to $BRANCH"
