import os
import shutil
import subprocess

WORK_DIR = "/tmp/project"
OUT_MP4 = "/kaggle/working/explainer.mp4"


def run(cmd, cwd=None):
    print(f"$ {cmd}", flush=True)
    subprocess.check_call(cmd, shell=True, cwd=cwd)


def find_dataset_dir():
    # Walk /kaggle/input; extract any project archive if the files are still packed.
    for root, dirs, files in os.walk("/kaggle/input"):
        print("input:", root, files[:10], flush=True)
    for root, dirs, files in os.walk("/kaggle/input"):
        if "index.html" in files:
            return root
    for root, dirs, files in os.walk("/kaggle/input"):
        for f in files:
            if f.endswith((".tar.gz", ".tgz", ".zip")):
                dst = "/tmp/extracted"
                os.makedirs(dst, exist_ok=True)
                shutil.unpack_archive(os.path.join(root, f), dst)
                for r2, d2, f2 in os.walk(dst):
                    if "index.html" in f2:
                        return r2
    raise FileNotFoundError("Could not locate HyperFrames project in /kaggle/input")


def main():
    src = find_dataset_dir()
    print(f"Found project at {src}", flush=True)
    if os.path.exists(WORK_DIR):
        shutil.rmtree(WORK_DIR)
    shutil.copytree(src, WORK_DIR)

    # Install Node 22 + ffmpeg + Chromium deps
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

    # Ensure browser for HyperFrames and render 1920x1080 MP4
    run("npx -y hyperframes browser ensure", cwd=WORK_DIR)
    run(f"npx -y hyperframes render --quality delivery --output {OUT_MP4}", cwd=WORK_DIR)

    # Verify output with ffprobe
    run(f"ls -lh {OUT_MP4}")
    run(f"ffprobe -v error -show_entries format=duration,size -show_entries stream=width,height,codec_name -of default=noprint_wrappers=1 {OUT_MP4}")


if __name__ == "__main__":
    main()
