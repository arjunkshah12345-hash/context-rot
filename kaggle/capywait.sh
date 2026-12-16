#!/bin/bash
set -a; . ~/.config/capy.env; set +a
R=~/Projects/context-rot/results/exp8cpu
while true; do
  busy=0
  while read s t; do
    st=$(curl -s -m 60 -H "Authorization: Bearer $CAPY_API_KEY" https://api.capy.ai/api/v1/threads/$t | python3 -c "import json,sys;print(json.load(sys.stdin).get('status'))" 2>/dev/null)
    [ "$st" = "working" ] || [ "$st" = "waiting" ] || [ -z "$st" ] || [ "$st" = "None" ] && busy=1
  done < $R/threads.txt
  [ $busy = 0 ] && break
  sleep 600
done
while read s t; do
  curl -s -m 120 -H "Authorization: Bearer $CAPY_API_KEY" "https://api.capy.ai/api/v1/threads/$t/messages" | python3 -c "
import json,sys;d=json.load(sys.stdin)
a=[m for m in d['items'] if m['source']=='assistant']
print(a[-1]['text'] if a else 'NO ASSISTANT MSG')" > $R/shard$s.md
done < $R/threads.txt
echo ALLDONE
