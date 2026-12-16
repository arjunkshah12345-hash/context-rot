#!/bin/zsh
# Sequential Kaggle runner (2-GPU-session cap). Log: kaggle/orchestrate.log
cd ~/Projects/context-rot
st() { kaggle kernels status aks1321/context-rot-$1 2>&1 | tail -1; }
waitk() { while :; do s=$(st $1); case "$s" in *COMPLETE*|*ERROR*|*CANCEL*) echo "$(date) $1 $s"; return;; esac; sleep 300; done; }
fetch() { mkdir -p results/$1; for t in 1 2 3; do kaggle kernels output aks1321/context-rot-$1 -p results/$1 >/dev/null 2>&1 && break; sleep 60; done; echo "$(date) fetched $1: $(ls results/$1 | tr '\n' ' ')"; }
pushk() { for t in $(seq 1 400); do o=$(kaggle kernels push -p kaggle/$1 2>&1 | tail -1); echo "$(date) push $1: $o"; [[ "$o" == *successfully* ]] && return; sleep 300; done; }
chain() { waitk $1; fetch $1; [[ -n "$2" ]] && { pushk $2; sleep 120; waitk $2; fetch $2; }; }
( waitk exp7a; fetch exp7a ) &
( waitk exp6b; fetch exp6b ) &
wait; echo "$(date) ALL DONE"
