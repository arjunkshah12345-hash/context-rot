"""Launch exp11a or exp11b shards on Capy CPU."""
import argparse
import base64
import json
import os
import urllib.request
import uuid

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


def make_prompt(b64_code, env_str, sleep_s=900):
    return (
        "Run a CPU PyTorch experiment and report its log. "
        "IMPORTANT: do not end your turn while the job runs. "
        "Wait in the foreground with sleep commands of 25 minutes or less, repeatedly, until it finishes; "
        "the machine sleeps if you stop.\n"
        "1. mkdir -p ~/exp && cd ~/exp. Write the base64 below (between BEGIN and END) to e2e.b64, then: "
        "base64 -d e2e.b64 > e2e.py\n"
        "2. pip install torch --index-url https://download.pytorch.org/whl/cpu ; "
        "pip install transformers==5.2.0 datasets accelerate numpy\n"
        f"3. cd ~/exp && {env_str} nohup python3 e2e.py > run.out 2>&1 &\n"
        f"4. Keep waiting (sleep {sleep_s}; tail -5 run.out) until run.out contains DONE or a traceback.\n"
        "5. Final reply: the FULL contents of out/log.txt verbatim in a code block, "
        "then out/e2e.json verbatim in a code block. Do not truncate or summarize.\n\n"
        f"BEGIN\n{b64_code}\nEND\n"
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", choices=["a", "b"], required=True)
    ap.add_argument("--nshard", type=int, default=8)
    ap.add_argument("--true-every", type=int, default=3)
    ap.add_argument("--smoke", action="store_true")
    args = ap.parse_args()

    key = load_key()
    code = open(os.path.join(ROOT, "kaggle/exp11cpu/e2e.py"), "rb").read()
    b64_code = base64.b64encode(code).decode("ascii")

    out_dir = os.path.join(ROOT, f"results/exp11cpu/{args.arm}" + ("_smoke" if args.smoke else ""))
    os.makedirs(out_dir, exist_ok=True)
    threads_path = os.path.join(out_dir, "threads.txt")

    nshard = 1 if args.smoke else args.nshard
    lines = []
    for s in range(nshard):
        if args.arm == "a":
            if args.smoke:
                env_str = (
                    "DEV=cpu OUT=$HOME/exp/out MODELS=ibm-granite/granite-3.3-2b-instruct "
                    "TASK=directory N_EVAL=2 N_CLEAN=2 L=8000 "
                    "METHODS=ISO BUDGETS=0.5 TRUE_EVERY=0 SHARD=0 NSHARD=1"
                )
            else:
                env_str = (
                    f"DEV=cpu OUT=$HOME/exp/out MODELS=ibm-granite/granite-3.3-2b-instruct "
                    f"TASK=directory N_EVAL=48 N_CLEAN=32 L=8000 "
                    f"METHODS=ISO,RAND1K,KONLY,VONLY,SR_RAND,SR_BOUND,SR_CB BUDGETS=0.5 "
                    f"TRUE_EVERY={args.true_every} SHARD={s} NSHARD={nshard}"
                )
        else:
            if args.smoke:
                env_str = (
                    "DEV=cpu OUT=$HOME/exp/out MODELS=Qwen/Qwen2.5-1.5B-Instruct "
                    "TASK=prose K_CHUNK=12 N_EVAL=2 N_CLEAN=5 L=8000 "
                    "METHODS=ISO BUDGETS=0.5 TRUE_EVERY=0 SHARD=0 NSHARD=1"
                )
            else:
                env_str = (
                    f"DEV=cpu OUT=$HOME/exp/out MODELS=Qwen/Qwen2.5-1.5B-Instruct "
                    f"TASK=prose K_CHUNK=12 N_EVAL=48 N_CLEAN=32 L=8000 "
                    f"METHODS=ISO,RAND1K,SR_BOUND,SR_CB BUDGETS=0.5 "
                    f"TRUE_EVERY={args.true_every} SHARD={s} NSHARD={nshard}"
                )
        prompt = make_prompt(b64_code, env_str, sleep_s=120 if args.smoke else 900)
        title = f"exp11{args.arm} {'smoke' if args.smoke else f'shard {s}'}"
        resp = post(
            f"{API}/threads",
            {"requestId": str(uuid.uuid4()), "title": title, "message": prompt},
            key,
        )
        tid = resp.get("id") or resp.get("threadId") or resp["thread"]["id"]
        lines.append(f"{s} {tid}")
        print(f"arm={args.arm} shard={s} -> {tid}", flush=True)

    with open(threads_path, "w") as f:
        f.write("\n".join(lines) + "\n")
    print(f"Wrote {threads_path}")


if __name__ == "__main__":
    main()
