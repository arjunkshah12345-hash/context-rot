import json
import os
import subprocess
import sys
import traceback

BEATS = [
    {
        "id": "beat1",
        "text": "When you ask an AI a question about a long document, reading every word from scratch is slow. So modern AI systems cheat a little: they save reusable study notes to go faster.",
    },
    {
        "id": "beat2",
        "text": "Those study notes are called a KV cache—a saved set of internal memory notes the model creates while reading text, so it can stitch chunks together later without re-reading from scratch.",
    },
    {
        "id": "beat3",
        "text": "Here is the catch. Imagine taking notes about Jane Smith alone in a room, without knowing a look-alike cousin named Jane Smyth will show up later. You would never write down what sets her apart.",
    },
    {
        "id": "beat4",
        "text": "I tested three open language models on name-to-city lookups up to thirty thousand tokens. Reading the whole document fresh stayed ninety-four to one hundred percent accurate. But stitching isolated notes dropped accuracy all the way down to twenty-eight to fifty percent.",
    },
    {
        "id": "beat5",
        "text": "In controlled single-chunk tests, the fix was surprisingly simple. Showing a chunk a short list of look-alike names, about two hundred fifty tokens,—a contrast prefix—before taking notes restored accuracy up to one hundred percent.",
    },
    {
        "id": "beat6",
        "text": "But in realistic end-to-end tests, where every chunk is cached without knowing the question, the repairs mostly failed. Recomputing five to fifteen percent of tokens recovered essentially none of the gap. Even recomputing fifty percent only recovered about half—zero point four two to zero point four four versus zero point one seven isolated and zero point six nine full—and cost more time than reading fresh.",
    },
    {
        "id": "beat7",
        "text": "Why does this matter? Real-world retrieval systems rely on cached chunks every day. Fixing this means building competitor-aware caching, so saved notes know who their look-alikes are before they are written.",
    },
    {
        "id": "beat8",
        "text": "Encoded Alone, Lost in a Crowd, by Arjun Shah. Explore the code and full paper on GitHub.",
    },
]

OUT_DIR = "/kaggle/working"
os.makedirs(OUT_DIR, exist_ok=True)


def run_cmd(cmd):
    print(f"$ {' '.join(cmd)}", flush=True)
    subprocess.check_call(cmd)


def try_chatterbox():
    print("Attempting Chatterbox-TTS installation...", flush=True)
    import torch
    import torchaudio
    import soundfile as sf
    import numpy as np
    from chatterbox.tts import ChatterboxTTS
    import perth
    if perth.PerthImplicitWatermarker is None:  # optional watermark deps missing
        perth.PerthImplicitWatermarker = perth.DummyWatermarker

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Loading ChatterboxTTS on {device}...", flush=True)
    model = ChatterboxTTS.from_pretrained(device=device)
    sr = model.sr
    results = []
    segments = []
    pause_samples = int(0.65 * sr)
    pause = np.zeros(pause_samples, dtype=np.float32)

    cur_start = 0.4
    segments.append(np.zeros(int(cur_start * sr), dtype=np.float32))

    for i, beat in enumerate(BEATS):
        print(f"Synthesizing {beat['id']}...", flush=True)
        wav = model.generate(beat["text"], exaggeration=0.5, cfg_weight=0.5)
        audio = wav.squeeze().detach().cpu().numpy().astype(np.float32)
        # Peak normalize slightly to -1 dB
        peak = float(np.max(np.abs(audio))) if audio.size > 0 else 1.0
        if peak > 0:
            audio = audio * (0.89 / peak)
        out_path = os.path.join(OUT_DIR, f"{beat['id']}.wav")
        sf.write(out_path, audio, sr)
        dur = float(len(audio) / sr)
        results.append({
            "id": beat["id"],
            "file": f"{beat['id']}.wav",
            "start": round(cur_start, 3),
            "audio_duration": round(dur, 3),
            "slot_duration": round(dur + (0.65 if i < len(BEATS) - 1 else 1.2), 3),
        })
        segments.append(audio)
        if i < len(BEATS) - 1:
            segments.append(pause)
            cur_start += dur + 0.65
        else:
            segments.append(np.zeros(int(1.2 * sr), dtype=np.float32))
            cur_start += dur + 1.2

    full_audio = np.concatenate(segments)
    sf.write(os.path.join(OUT_DIR, "narration.wav"), full_audio, sr)
    return {
        "engine": "chatterbox-tts",
        "device": device,
        "sample_rate": sr,
        "total_duration": round(float(len(full_audio) / sr), 3),
        "beats": results,
    }


def try_kokoro():
    print("Falling back to Kokoro-82M...", flush=True)
    run_cmd([sys.executable, "-m", "pip", "install", "-q", "kokoro>=0.9.2", "soundfile", "misaki[en]"])
    # Ensure espeak-ng is available if needed
    subprocess.call(["apt-get", "update", "-qq"])
    subprocess.call(["apt-get", "install", "-y", "-qq", "espeak-ng"])
    import numpy as np
    import soundfile as sf
    from kokoro import KPipeline

    pipeline = KPipeline(lang_code="a")
    sr = 24000
    results = []
    segments = []
    pause_samples = int(0.65 * sr)
    pause = np.zeros(pause_samples, dtype=np.float32)

    cur_start = 0.4
    segments.append(np.zeros(int(cur_start * sr), dtype=np.float32))

    for i, beat in enumerate(BEATS):
        print(f"Synthesizing {beat['id']} with Kokoro (am_michael)...", flush=True)
        chunks = []
        for _, _, audio in pipeline(beat["text"], voice="am_michael", speed=0.98):
            chunks.append(audio)
        audio = np.concatenate(chunks).astype(np.float32)
        peak = float(np.max(np.abs(audio))) if audio.size > 0 else 1.0
        if peak > 0:
            audio = audio * (0.89 / peak)
        out_path = os.path.join(OUT_DIR, f"{beat['id']}.wav")
        sf.write(out_path, audio, sr)
        dur = float(len(audio) / sr)
        results.append({
            "id": beat["id"],
            "file": f"{beat['id']}.wav",
            "start": round(cur_start, 3),
            "audio_duration": round(dur, 3),
            "slot_duration": round(dur + (0.65 if i < len(BEATS) - 1 else 1.2), 3),
        })
        segments.append(audio)
        if i < len(BEATS) - 1:
            segments.append(pause)
            cur_start += dur + 0.65
        else:
            segments.append(np.zeros(int(1.2 * sr), dtype=np.float32))
            cur_start += dur + 1.2

    full_audio = np.concatenate(segments)
    sf.write(os.path.join(OUT_DIR, "narration.wav"), full_audio, sr)
    return {
        "engine": "kokoro-82m (am_michael)",
        "device": "gpu/cpu",
        "sample_rate": sr,
        "total_duration": round(float(len(full_audio) / sr), 3),
        "beats": results,
    }


def outer():
    # Kaggle's Python 3.13 image breaks chatterbox deps; run TTS in an isolated py3.11 venv.
    run_cmd([sys.executable, "-m", "pip", "install", "-q", "uv"])
    run_cmd(["uv", "venv", "--seed", "--python", "3.11", "/tmp/v"])
    run_cmd(["uv", "pip", "install", "--python", "/tmp/v/bin/python", "chatterbox-tts", "soundfile", "numpy", "setuptools<81"])
    env = dict(os.environ, INNER="1")
    print(f"$ inner run", flush=True)
    subprocess.check_call(["/tmp/v/bin/python", os.path.abspath(__file__)], env=env)


def main():
    if not os.environ.get("INNER"):
        return outer()
    meta = None
    try:
        meta = try_chatterbox()
    except Exception as e:
        print(f"Chatterbox failed: {e}", flush=True)
        traceback.print_exc()
        meta = try_kokoro()

    with open(os.path.join(OUT_DIR, "durations.json"), "w") as f:
        json.dump(meta, f, indent=2)
    print("DONE! Metadata:", json.dumps(meta, indent=2), flush=True)


if __name__ == "__main__":
    main()
