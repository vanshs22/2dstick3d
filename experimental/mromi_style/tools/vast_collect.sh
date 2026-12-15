#!/bin/bash
# Collect the results of ONE instance of yours, then destroy it. Use it when vast_round.sh was cut off (a background job dies when its tool call returns).
#   VAST_API_KEY=... bash experimental/mromi_style/tools/vast_collect.sh <instance-id> <round-name> [--wait]
# Reads the instance's own env (TOKEN, ports) from the API, lists the ==OUT== files in its log, downloads them to rounds/<round>/ and destroys ONLY that instance id.
# --wait: poll once a minute (up to 27 min) until the log shows ==DONE==. Without it, it collects what exists now.
set -u
ID=$1; ROUND=$2; : "${VAST_API_KEY:?set VAST_API_KEY}"; API=https://console.vast.ai/api/v0; H="Authorization: Bearer $VAST_API_KEY"
ROOT=$(git rev-parse --show-toplevel); OUT=$ROOT/experimental/mromi_style/rounds/$ROUND; mkdir -p $OUT
info() { curl -s -m 30 -H "$H" $API/instances/$ID/ | python3 -c "
import sys,json
d=json.load(sys.stdin); d=d.get('instances',d); d=d[0] if isinstance(d,list) and d else d
env=dict((k,v) for k,v in (d.get('extra_env') or []))
p=((d.get('ports') or {}).get('8000/tcp') or [{}])[0].get('HostPort','')
print(d.get('actual_status') or '?', d.get('public_ipaddr') or '-', p or '-', env.get('TOKEN','-'))"; }
getlog() { local R U; R=$(curl -s -m 30 -X PUT -H "$H" -H "Content-Type: application/json" -d '{"tail":"400"}' $API/instances/request_logs/$ID/); U=$(echo "$R" | python3 -c "import sys,json;print(json.load(sys.stdin).get('result_url',''))" 2>/dev/null); [ -n "$U" ] || return 1; sleep 6; curl -s -m 30 "$U" > $OUT/instance.log; }
for i in $(seq 1 27); do
  getlog; if grep -aq '==DONE==' $OUT/instance.log 2>/dev/null || [ "${3:-}" != --wait ]; then break; fi
  echo "[$i min] $(grep -a '==LOG==' $OUT/instance.log | tail -1 | cut -c1-160)"; sleep 60
done
read ST IP PORT TOKEN <<<"$(info)"; echo "instance $ID: $ST $IP:$PORT"
for f in $(grep -ao '==OUT== [^ ]*' $OUT/instance.log | awk '{print $2}' | sort -u); do
  curl -sf -m 300 -o $OUT/$f "http://$IP:$PORT/$TOKEN/$f" && echo "got $f ($(stat -c %s $OUT/$f) bytes)" || echo "FAILED $f"
done
grep -a '==LOG==' $OUT/instance.log | cut -c1-200 > $OUT/box.log; rm -f $OUT/instance.log
for i in 1 2 3; do curl -s -m 30 -X DELETE -H "$H" $API/instances/$ID/ >/dev/null; sleep 4; curl -s -m 20 -H "$H" $API/instances/ | python3 -c "import sys,json;sys.exit(1 if '$ID' in [str(x['id']) for x in json.load(sys.stdin).get('instances',[])] else 0)" && { echo "destroyed $ID"; break; }; done
echo "instances on the account now:"; curl -s -m 30 -H "$H" $API/instances/ | python3 -c "import sys,json;print([(x['id'],x.get('actual_status')) for x in json.load(sys.stdin).get('instances',[])])"
curl -s -m 30 -H "$H" $API/users/current/ | python3 -c "import sys,json;print('credit', round(json.load(sys.stdin)['credit'],3))"
