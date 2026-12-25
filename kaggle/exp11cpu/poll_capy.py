"""Poll and nudge Capy threads for exp11a and exp11b."""
import argparse
import json
import os
import urllib.request

ROOT = os.path.expanduser("~/Projects/context-rot")
API = "https://api.capy.ai/api/v1"


def load_key():
    if "CAPY_API_KEY" in os.environ:
        return os.environ["CAPY_API_KEY"]
    env_path = os.path.expanduser("~/.config/capy.env")
    for line in open(env_path):
        line = line.strip()
        if line.startswith("CAPY_API_KEY="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise RuntimeError("CAPY_API_KEY not found")


def get(url, key):
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {key}"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.load(resp)


def post(url, payload, key):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.load(resp)


def fetch_messages(tid, key):
    items, cur = [], None
    while True:
        u = f"{API}/threads/{tid}/messages?limit=100" + (f"&after={cur}" if cur else "")
        d = get(u, key)
        items += d.get("items", [])
        cur = d.get("cursor")
        if not cur or not d.get("items"):
            break
    return items


def check_arm(arm, key, nudge=False):
    out_dir = os.path.join(ROOT, f"results/exp11cpu/{arm}")
    tpath = os.path.join(out_dir, "threads.txt")
    if not os.path.exists(tpath):
        print(f"[arm {arm}] no threads.txt")
        return 0, 0
    done_cnt, total = 0, 0
    for line in open(tpath):
        line = line.strip()
        if not line:
            continue
        total += 1
        s, tid = line.split()
        st = get(f"{API}/threads/{tid}", key).get("status")
        items = fetch_messages(tid, key)
        assist = [m for m in items if m.get("source") == "assistant"]
        txt = assist[-1].get("text", "") if assist else ""
        is_done = ("DONE" in txt and '"near"' in txt and '"clean"' in txt)
        if is_done:
            done_cnt += 1
            open(os.path.join(out_dir, f"shard{s}.md"), "w").write(txt)
        else:
            open(os.path.join(out_dir, f"shard{s}.md"), "w").write(txt)
            if nudge and st not in ("working", "waiting", "running", "queued"):
                try:
                    post(
                        f"{API}/threads/{tid}/message",
                        {
                            "text": (
                                "Please check `ps aux | grep e2e.py` and `tail -20 ~/exp/run.out`. "
                                "If `e2e.py` is still running, keep waiting with `sleep 900` until `DONE` appears. "
                                "If it exited before `DONE`, restart it. "
                                "Once `DONE` is in `out/log.txt`, reply with the FULL verbatim contents of `out/log.txt` "
                                "and `out/e2e.json` in code blocks."
                            )
                        },
                        key,
                    )
                    st = f"{st}->NUDGED"
                except Exception as e:
                    st = f"{st}->NUDGE_ERR({e})"
        preview = txt[-160:].replace("\n", " | ") if txt else ""
        print(f"[arm {arm} s={s}] status={st:15s} done={is_done} msgs={len(items)} tail={preview}")
    return done_cnt, total


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arms", default="a,b")
    ap.add_argument("--nudge", action="store_true")
    args = ap.parse_args()
    key = load_key()
    tot_done = tot_all = 0
    for arm in args.arms.split(","):
        d, t = check_arm(arm.strip(), key, nudge=args.nudge)
        tot_done += d
        tot_all += t
    print(f"SUMMARY: {tot_done}/{tot_all} shards done")


if __name__ == "__main__":
    main()
