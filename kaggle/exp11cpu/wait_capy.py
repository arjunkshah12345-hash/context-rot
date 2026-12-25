"""Bounded waiter for Capy shards (polls + nudges until all shards DONE or max_iters)."""
import argparse
import sys
import time
import poll_capy


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arms", default="a,b")
    ap.add_argument("--interval", type=int, default=180)
    ap.add_argument("--max-iters", type=int, default=40)
    args = ap.parse_args()
    key = poll_capy.load_key()
    arms = [a.strip() for a in args.arms.split(",") if a.strip()]

    for it in range(1, args.max_iters + 1):
        tot_done = tot_all = 0
        print(f"\n=== Poll iter {it}/{args.max_iters} ===", flush=True)
        for arm in arms:
            d, t = poll_capy.check_arm(arm, key, nudge=True)
            tot_done += d
            tot_all += t
        print(f"SUMMARY: {tot_done}/{tot_all} shards done", flush=True)
        if tot_all > 0 and tot_done == tot_all:
            print("ALL SHARDS DONE!", flush=True)
            sys.exit(0)
        if it < args.max_iters:
            time.sleep(args.interval)
    print("TIMED OUT waiting for shards", flush=True)
    sys.exit(1)


if __name__ == "__main__":
    main()
