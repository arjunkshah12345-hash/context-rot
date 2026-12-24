import os
import shutil
import subprocess

WORK_BASE = "/tmp/shorts_projects"
SLUGS = ["jane-smith", "contrast-prefix", "why-fixes-fail"]


def run(cmd, cwd=None):
    print(f"$ {cmd}", flush=True)
    subprocess.check_call(cmd, shell=True, cwd=cwd)


def unpack_projects():
    os.makedirs(WORK_BASE, exist_ok=True)
    for root, dirs, files in os.walk("/kaggle/input"):
        print("input:", root, files[:10], flush=True)
    for root, dirs, files in os.walk("/kaggle/input"):
        for f in files:
            if f.endswith((".tar.gz", ".tgz", ".zip")):
                print(f"Unpacking {os.path.join(root, f)} -> {WORK_BASE}", flush=True)
                shutil.unpack_archive(os.path.join(root, f), WORK_BASE)
    found = {}
    for slug in SLUGS:
        for r, d, f in os.walk(WORK_BASE):
            if os.path.basename(r) == slug and "index.html" in f:
                found[slug] = r
                break
        if slug not in found:
            for r, d, f in os.walk("/kaggle/input"):
                if os.path.basename(r) == slug and "index.html" in f:
                    dest = os.path.join(WORK_BASE, slug)
                    if os.path.exists(dest):
                        shutil.rmtree(dest)
                    print(f"Copying {r} -> {dest}", flush=True)
                    shutil.copytree(r, dest, ignore=shutil.ignore_patterns("._*", ".DS_Store"))
                    found[slug] = dest
                    break
        if slug not in found:
            raise FileNotFoundError(f"Could not locate {slug}/index.html in {WORK_BASE} or /kaggle/input")
    return found


def main():
    projects = unpack_projects()
    print("Found projects:", projects, flush=True)

    run("apt-get update -qq")
    run(
        "apt-get install -y -qq curl ffmpeg ca-certificates gnupg "
        "libnss3 libatk1.0-0 libatk-bridge2.0-0 libcups2 libdrm2 "
        "libxkbcommon0 libxcomposite1 libxdamage1 libxfixes3 libxrandr2 "
        "libgbm1 libpango-1.0-0 libcairo2 fonts-liberation"
    )
    run("apt-get install -y -qq libasound2t64 || apt-get install -y -qq libasound2 || true")
    run("curl -fsSL https://deb.nodesource.com/setup_22.x | bash -")
    run("apt-get install -y -qq nodejs")
    run("node --version && npm --version && ffmpeg -version | head -n 1")

    first_dir = projects[SLUGS[0]]
    run("npx -y hyperframes browser ensure", cwd=first_dir)

    for slug in SLUGS:
        proj_dir = projects[slug]
        out_mp4 = f"/kaggle/working/{slug}.mp4"
        print(f"=== Rendering {slug} ===", flush=True)
        run(f"npx -y hyperframes render --quality delivery --output {out_mp4}", cwd=proj_dir)
        run(f"ls -lh {out_mp4}")
        run(
            f"ffprobe -v error -show_entries format=duration,size "
            f"-show_entries stream=width,height,codec_name "
            f"-of default=noprint_wrappers=1 {out_mp4}"
        )


if __name__ == "__main__":
    main()
