import json
import os
import subprocess
import sys
import traceback

SHORTS = {
    "jane-smith": [
        {
            "id": "beat1",
            "text": "Your AI saved a memory chunk for Jane Smith. Later, Jane Smyth shows up—and the model gets them completely mixed up.",
        },
        {
            "id": "beat2",
            "text": "Modern AI systems precompute KV caches—reusable memory notes—for each text chunk in isolation, then stitch them together to save time.",
        },
        {
            "id": "beat3",
            "text": "Here is the catch. When Jane Smith's chunk was encoded alone, it never saw Jane Smyth. So it never wrote down what sets them apart.",
        },
        {
            "id": "beat4",
            "text": "Across three open models up to thirty thousand tokens, full prefill stays ninety-four to one hundred percent accurate. Isolated chunks crash to twenty-eight to fifty percent.",
        },
        {
            "id": "beat5",
            "text": "Reading a full-context chunk from a short position is harmless. This is write-time damage, not read-time damage. Encoded alone, lost in a crowd.",
        },
    ],
    "contrast-prefix": [
        {
            "id": "beat1",
            "text": "If isolated KV chunks fail on look-alikes, how do you fix them? Don't give the chunk more context. Show it the competitors.",
        },
        {
            "id": "beat2",
            "text": "Prepend two thousand tokens of unrelated names before encoding a chunk, and accuracy only reaches four to thirty-five percent. Still broken.",
        },
        {
            "id": "beat3",
            "text": "Now prepend a contrast prefix—names that collide with the target. With a calibrated shift, accuracy jumps to ninety-two to one hundred percent, matching full prefill.",
        },
        {
            "id": "beat4",
            "text": "Even better: you don't need two thousand tokens. Just two hundred fifty tokens—about twenty-five competitor lines—is enough for one entity.",
        },
        {
            "id": "beat5",
            "text": "One catch: you need both first-name and last-name look-alikes. Cover only one way the target can be confused, and the fix fails.",
        },
    ],
    "why-fixes-fail": [
        {
            "id": "beat1",
            "text": "Can't we just patch a broken KV cache at query time? We tested the obvious end-to-end fixes—and they mostly fail.",
        },
        {
            "id": "beat2",
            "text": "First, selective recomputation. Even with an oracle CacheBlend selector, recomputing five to fifteen percent of tokens recovers essentially none of the gap.",
        },
        {
            "id": "beat3",
            "text": "Push the budget all the way to fifty percent, and accuracy only reaches zero point four two to zero point four four—halfway between zero point one seven isolated and zero point six nine full—while costing two point zero to two point two times the CPU time of a full prefill.",
        },
        {
            "id": "beat4",
            "text": "What about swapping only the keys or only the values? Mixing isolated and full encodings collapses accuracy to zero point zero zero in both directions.",
        },
        {
            "id": "beat5",
            "text": "When every chunk is cached without knowing the question, the end-to-end gap to full prefill remains wide open.",
        },
    ],
}

OUT_DIR = "/kaggle/working"
os.makedirs(OUT_DIR, exist_ok=True)


def run_cmd(cmd):
    print(f"$ {' '.join(cmd)}", flush=True)
    subprocess.check_call(cmd)


def synth_all_with_fn(synth_beat_fn, sr, engine_name, device_name):
    import numpy as np
    import soundfile as sf

    pause_sec = 0.45
    lead_sec = 0.30
    tail_sec = 0.85
    pause = np.zeros(int(pause_sec * sr), dtype=np.float32)

    shorts_meta = {}
    for slug, beats in SHORTS.items():
        results = []
        segments = [np.zeros(int(lead_sec * sr), dtype=np.float32)]
        cur_start = lead_sec
        for i, beat in enumerate(beats):
            print(f"[{slug}] Synthesizing {beat['id']}...", flush=True)
            audio = synth_beat_fn(beat["text"])
            peak = float(np.max(np.abs(audio))) if audio.size > 0 else 1.0
            if peak > 0:
                audio = audio * (0.89 / peak)
            beat_fname = f"{slug}_{beat['id']}.wav"
            sf.write(os.path.join(OUT_DIR, beat_fname), audio, sr)
            dur = float(len(audio) / sr)
            pad = pause_sec if i < len(beats) - 1 else tail_sec
            results.append({
                "id": beat["id"],
                "file": beat_fname,
                "start": round(cur_start, 3),
                "audio_duration": round(dur, 3),
                "slot_duration": round(dur + pad, 3),
            })
            segments.append(audio)
            if i < len(beats) - 1:
                segments.append(pause)
                cur_start += dur + pause_sec
            else:
                segments.append(np.zeros(int(tail_sec * sr), dtype=np.float32))
                cur_start += dur + tail_sec

        full_audio = np.concatenate(segments)
        nar_fname = f"{slug}_narration.wav"
        sf.write(os.path.join(OUT_DIR, nar_fname), full_audio, sr)
        shorts_meta[slug] = {
            "narration_file": nar_fname,
            "total_duration": round(float(len(full_audio) / sr), 3),
            "beats": results,
        }

    return {
        "engine": engine_name,
        "device": device_name,
        "sample_rate": sr,
        "shorts": shorts_meta,
    }


def try_chatterbox():
    import torch
    import numpy as np
    from chatterbox.tts import ChatterboxTTS
    import perth
    if perth.PerthImplicitWatermarker is None:
        perth.PerthImplicitWatermarker = perth.DummyWatermarker

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Loading ChatterboxTTS on {device}...", flush=True)
    model = ChatterboxTTS.from_pretrained(device=device)

    def synth(text):
        wav = model.generate(text, exaggeration=0.5, cfg_weight=0.5)
        return wav.squeeze().detach().cpu().numpy().astype(np.float32)

    return synth_all_with_fn(synth, model.sr, "chatterbox-tts", device)


def try_kokoro():
    print("Falling back to Kokoro-82M...", flush=True)
    run_cmd([sys.executable, "-m", "pip", "install", "-q", "kokoro>=0.9.2", "soundfile", "misaki[en]"])
    subprocess.call(["apt-get", "update", "-qq"])
    subprocess.call(["apt-get", "install", "-y", "-qq", "espeak-ng"])
    import numpy as np
    from kokoro import KPipeline

    pipeline = KPipeline(lang_code="a")

    def synth(text):
        chunks = [audio for _, _, audio in pipeline(text, voice="am_michael", speed=1.0)]
        return np.concatenate(chunks).astype(np.float32)

    return synth_all_with_fn(synth, 24000, "kokoro-82m (am_michael)", "gpu/cpu")


def outer():
    run_cmd([sys.executable, "-m", "pip", "install", "-q", "uv"])
    run_cmd(["uv", "venv", "--seed", "--python", "3.11", "/tmp/v"])
    run_cmd(["uv", "pip", "install", "--python", "/tmp/v/bin/python", "chatterbox-tts", "soundfile", "numpy", "setuptools<81"])
    env = dict(os.environ, INNER="1")
    print("$ inner run", flush=True)
    subprocess.check_call(["/tmp/v/bin/python", os.path.abspath(__file__)], env=env)


def main():
    if not os.environ.get("INNER"):
        return outer()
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
