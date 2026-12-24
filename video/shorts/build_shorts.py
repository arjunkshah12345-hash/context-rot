#!/usr/bin/env python3
"""Generate the 3 vertical HyperFrames short projects (1080x1920) from durations.json."""
import json
import os
import textwrap

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TTS_OUT = os.path.join(os.path.dirname(BASE_DIR), "shorts_tts_out")

COMMON_CSS = """
@font-face {
  font-family: "Instrument Serif";
  src: url("assets/fonts/InstrumentSerif-Regular.ttf") format("truetype");
  font-weight: 400;
  font-style: normal;
}
@font-face {
  font-family: "Instrument Serif";
  src: url("assets/fonts/InstrumentSerif-Italic.ttf") format("truetype");
  font-weight: 400;
  font-style: italic;
}
@font-face {
  font-family: "IBM Plex Sans";
  src: url("assets/fonts/IBMPlexSans-Regular.ttf") format("truetype");
  font-weight: 400 700;
  font-style: normal;
}
@font-face {
  font-family: "IBM Plex Mono";
  src: url("assets/fonts/IBMPlexMono-Regular.ttf") format("truetype");
  font-weight: 400;
  font-style: normal;
}
@font-face {
  font-family: "IBM Plex Mono";
  src: url("assets/fonts/IBMPlexMono-Medium.ttf") format("truetype");
  font-weight: 500;
  font-style: normal;
}
@font-face {
  font-family: "Caveat";
  src: url("assets/fonts/Caveat.ttf") format("truetype");
  font-weight: 400 700;
  font-style: normal;
}
* { box-sizing: border-box; }
#root {
  position: absolute;
  inset: 0;
  width: 1080px;
  height: 1920px;
  background-color: #f6f4ef;
  background-image: radial-gradient(#dcd6ca 1.4px, transparent 1.4px);
  background-size: 32px 32px;
  color: #171512;
  font-family: "IBM Plex Sans", sans-serif;
  overflow: hidden;
}
.stage {
  position: absolute;
  left: 72px;
  top: 108px;
  width: 936px;
  height: 1620px;
}
.mast {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-bottom: 18px;
  border-bottom: 2px solid #171512;
  font-family: "IBM Plex Mono", monospace;
  font-size: 22px;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: #524d45;
}
.mast .tag {
  color: #b53823;
  font-weight: 500;
}
.kicker {
  margin: 28px 0 10px;
  font-family: "IBM Plex Mono", monospace;
  font-size: 24px;
  font-weight: 500;
  letter-spacing: 0.09em;
  text-transform: uppercase;
  color: #b53823;
}
.headline {
  margin: 0;
  font-family: "Instrument Serif", Georgia, serif;
  font-size: 86px;
  line-height: 1.02;
  font-weight: 400;
  letter-spacing: -0.015em;
  color: #171512;
}
.headline em {
  font-style: italic;
  color: #b53823;
}
.visual-box {
  position: absolute;
  left: 0;
  top: 340px;
  width: 936px;
  height: 860px;
  background: #fbfaf7;
  border: 2px solid #dbd5ca;
  border-radius: 18px;
  padding: 36px;
  box-shadow: 0 14px 36px rgba(23, 21, 18, 0.06);
  overflow: hidden;
}
.caption-zone {
  position: absolute;
  left: 0;
  top: 1245px;
  width: 936px;
  height: 310px;
  display: flex;
  align-items: center;
  justify-content: center;
}
.cap-card {
  position: absolute;
  left: 0;
  right: 0;
  background: #171512;
  color: #f6f4ef;
  border-radius: 20px;
  padding: 30px 38px;
  font-family: "IBM Plex Sans", sans-serif;
  font-size: 46px;
  font-weight: 600;
  line-height: 1.26;
  text-align: center;
  box-shadow: 0 16px 40px rgba(23, 21, 18, 0.22);
  border-left: 10px solid #b53823;
  opacity: 0;
}
.cap-card .hl {
  color: #f5c84c;
}
.cap-card .red {
  color: #ff7b66;
}
.hand {
  font-family: "Caveat", cursive;
}
.mono {
  font-family: "IBM Plex Mono", monospace;
}
.serif {
  font-family: "Instrument Serif", Georgia, serif;
}
"""


def build_caption_html(captions):
    parts = []
    for idx, text in enumerate(captions):
        parts.append(f'        <div id="cap-{idx}" class="cap-card">{text}</div>')
    return "\n".join(parts)


def build_caption_js(captions, audio_dur):
    n = len(captions)
    if n == 0:
        return ""
    seg = audio_dur / n
    lines = []
    for idx in range(n):
        t0 = round(idx * seg, 3)
        t1 = round((idx + 1) * seg, 3)
        lines.append(
            f'    tl.fromTo("#cap-{idx}", {{ opacity: 0, y: 18 }}, {{ opacity: 1, y: 0, duration: 0.22, ease: "power2.out" }}, {t0});'
        )
        if idx < n - 1:
            lines.append(
                f'    tl.to("#cap-{idx}", {{ opacity: 0, y: -10, duration: 0.16, ease: "power1.in" }}, {round(t1 - 0.16, 3)});'
            )
    return "\n".join(lines)


def render_beat_html(slug, beat_idx, total_beats, short_label, kicker, headline, visual_html, anim_js, captions, slot_dur, audio_dur):
    comp_id = f"beat{beat_idx}"
    cap_html = build_caption_html(captions)
    cap_js = build_caption_js(captions, audio_dur)
    return f"""<template>
  <style>
{textwrap.indent(COMMON_CSS.strip(), "    ")}
  </style>

  <div id="root" data-composition-id="{comp_id}" data-width="1080" data-height="1920">
    <div id="{comp_id}-stage" class="clip stage" data-start="0" data-duration="{slot_dur}">
      <div class="mast">
        <span>CONTEXT ROT · {short_label}</span>
        <span class="tag">0{beat_idx} / 0{total_beats}</span>
      </div>
      <div id="kicker" class="kicker">{kicker}</div>
      <h1 id="headline" class="headline">{headline}</h1>

      <div id="vbox" class="visual-box">
{textwrap.indent(visual_html.strip(), "        ")}
      </div>

      <div class="caption-zone">
{cap_html}
      </div>
    </div>
  </div>

  <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    function prep(sel) {{
      const el = document.querySelector(sel);
      if (!el || !el.getTotalLength) return 0;
      const len = el.getTotalLength();
      gsap.set(el, {{ strokeDasharray: len, strokeDashoffset: len }});
      return len;
    }}
    tl.fromTo("#kicker", {{ opacity: 0, y: 12 }}, {{ opacity: 1, y: 0, duration: 0.35 }}, 0.05);
    tl.fromTo("#headline", {{ opacity: 0, y: 18 }}, {{ opacity: 1, y: 0, duration: 0.45 }}, 0.12);
    tl.fromTo("#vbox", {{ opacity: 0, y: 16 }}, {{ opacity: 1, y: 0, duration: 0.45 }}, 0.22);
{textwrap.indent(anim_js.strip(), "    ")}
{cap_js}
    window.__timelines = window.__timelines || {{}};
    window.__timelines["{comp_id}"] = tl;
  </script>
</template>
"""


def render_index_html(title, total_dur, beats_meta):
    clips = []
    cur = 0.0
    for i, b in enumerate(beats_meta, 1):
        dur = b["slot_duration"]
        clips.append(
            f"""      <div
        id="beat{i}"
        class="clip"
        data-composition-id="beat{i}"
        data-composition-src="compositions/beat{i}.html"
        data-start="{round(cur, 3)}"
        data-duration="{round(dur, 3)}"
        data-track-index="1"
        data-track-kind="graphics"
        data-width="1080"
        data-height="1920"
      ></div>"""
        )
        cur += dur

    return f"""<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <title>{title}</title>
    <style>
      html, body {{
        margin: 0;
        padding: 0;
        width: 1080px;
        height: 1920px;
        overflow: hidden;
        background: #f6f4ef;
      }}
      #root {{
        position: relative;
        width: 1080px;
        height: 1920px;
        overflow: hidden;
      }}
    </style>
  </head>
  <body>
    <div
      id="root"
      data-composition-id="main"
      data-start="0"
      data-duration="{round(total_dur, 3)}"
      data-width="1080"
      data-height="1920"
    >
{chr(10).join(clips)}

      <audio
        id="narration-track"
        class="clip"
        src="assets/audio/narration.wav"
        data-start="0"
        data-duration="{round(total_dur, 3)}"
        data-track-index="2"
        data-volume="1"
      ></audio>
    </div>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""


SHORTS_SPEC = {
    "jane-smith": {
        "title": "The Jane Smith Problem — Context Rot Short 1",
        "label": "SHORT 01",
        "beats": [
            {
                "kicker": "THE HOOK",
                "headline": "The <em>Jane Smith</em> problem",
                "captions": [
                    'Your AI saved a memory chunk for <span class="hl">Jane Smith</span>.',
                    'Later, <span class="red">Jane Smyth</span> shows up—and the model mixes them up.',
                ],
                "visual": """
<svg viewBox="0 0 864 788" width="864" height="788" fill="none" xmlns="http://www.w3.org/2000/svg">
  <g id="card-smith">
    <rect x="34" y="40" width="356" height="310" rx="16" fill="#e5eef6" stroke="#214b70" stroke-width="4"/>
    <text x="64" y="92" fill="#214b70" font-family="IBM Plex Mono" font-size="22" font-weight="500">CACHED CHUNK A</text>
    <text x="64" y="165" fill="#171512" font-family="Instrument Serif" font-size="60">Jane Smith</text>
    <text x="64" y="226" fill="#524d45" font-family="IBM Plex Mono" font-size="26">city → Boston</text>
    <rect x="64" y="264" width="210" height="44" rx="8" fill="#214b70"/>
    <text x="169" y="294" text-anchor="middle" fill="#fbfaf7" font-family="IBM Plex Mono" font-size="20">KV SAVED ALONE</text>
  </g>
  <g id="card-smyth">
    <rect x="474" y="40" width="356" height="310" rx="16" fill="#f4e3df" stroke="#b53823" stroke-width="4"/>
    <text x="504" y="92" fill="#b53823" font-family="IBM Plex Mono" font-size="22" font-weight="500">LOOK-ALIKE ARRIVES</text>
    <text x="504" y="165" fill="#171512" font-family="Instrument Serif" font-size="60">Jane Smyth</text>
    <text x="504" y="226" fill="#524d45" font-family="IBM Plex Mono" font-size="26">city → Denver</text>
    <rect x="504" y="264" width="210" height="44" rx="8" fill="#b53823"/>
    <text x="609" y="294" text-anchor="middle" fill="#fbfaf7" font-family="IBM Plex Mono" font-size="20">1 LETTER APART</text>
  </g>
  <path id="clash-arrow" d="M 390 195 L 474 195" stroke="#b53823" stroke-width="6" stroke-dasharray="10 8"/>
  <g id="query-box">
    <rect x="84" y="430" width="696" height="130" rx="16" fill="#171512"/>
    <text x="120" y="482" fill="#847d72" font-family="IBM Plex Mono" font-size="22">QUERY AT RUNTIME</text>
    <text x="120" y="532" fill="#f6f4ef" font-family="IBM Plex Sans" font-size="34" font-weight="600">“Which city does Jane Smith live in?”</text>
  </g>
  <g id="wrong-ans">
    <rect x="184" y="610" width="496" height="118" rx="16" fill="#f4e3df" stroke="#b53823" stroke-width="4"/>
    <text x="432" y="660" text-anchor="middle" fill="#b53823" font-family="IBM Plex Mono" font-size="24" font-weight="500">MODEL OUTPUT</text>
    <text x="432" y="706" text-anchor="middle" fill="#b53823" font-family="Caveat" font-size="50" font-weight="700">“Denver” — mixed up!</text>
  </g>
</svg>
""",
                "anim": """
tl.fromTo("#card-smith", { opacity: 0, x: -30 }, { opacity: 1, x: 0, duration: 0.5 }, 0.35);
tl.fromTo("#card-smyth", { opacity: 0, x: 30 }, { opacity: 1, x: 0, duration: 0.5 }, 1.6);
tl.fromTo("#clash-arrow", { opacity: 0 }, { opacity: 1, duration: 0.3 }, 2.1);
tl.fromTo("#query-box", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.5 }, 2.8);
tl.fromTo("#wrong-ans", { opacity: 0, scale: 0.9 }, { opacity: 1, scale: 1, duration: 0.5 }, 3.8);
""",
            },
            {
                "kicker": "HOW KV CACHING WORKS",
                "headline": "Precomputed <em>study notes</em>",
                "captions": [
                    'AI systems precompute <span class="hl">KV caches</span> for each chunk in isolation,',
                    'then stitch them together later to <span class="hl">skip re-reading</span>.',
                ],
                "visual": """
<svg viewBox="0 0 864 788" width="864" height="788" fill="none" xmlns="http://www.w3.org/2000/svg">
  <text x="432" y="54" text-anchor="middle" fill="#524d45" font-family="IBM Plex Mono" font-size="24">PRECOMPUTE EACH CHUNK SEPARATELY</text>
  <g id="ch1">
    <rect x="44" y="96" width="230" height="220" rx="14" fill="#e5eef6" stroke="#214b70" stroke-width="3.5"/>
    <text x="159" y="150" text-anchor="middle" fill="#214b70" font-family="IBM Plex Mono" font-size="24" font-weight="500">CHUNK 1</text>
    <text x="159" y="210" text-anchor="middle" fill="#171512" font-family="Caveat" font-size="40">KV notes</text>
    <text x="159" y="268" text-anchor="middle" fill="#524d45" font-family="IBM Plex Mono" font-size="20">encoded alone</text>
  </g>
  <g id="ch2">
    <rect x="317" y="96" width="230" height="220" rx="14" fill="#e5eef6" stroke="#214b70" stroke-width="3.5"/>
    <text x="432" y="150" text-anchor="middle" fill="#214b70" font-family="IBM Plex Mono" font-size="24" font-weight="500">CHUNK 2</text>
    <text x="432" y="210" text-anchor="middle" fill="#171512" font-family="Caveat" font-size="40">KV notes</text>
    <text x="432" y="268" text-anchor="middle" fill="#524d45" font-family="IBM Plex Mono" font-size="20">encoded alone</text>
  </g>
  <g id="ch3">
    <rect x="590" y="96" width="230" height="220" rx="14" fill="#e5eef6" stroke="#214b70" stroke-width="3.5"/>
    <text x="705" y="150" text-anchor="middle" fill="#214b70" font-family="IBM Plex Mono" font-size="24" font-weight="500">CHUNK 3</text>
    <text x="705" y="210" text-anchor="middle" fill="#171512" font-family="Caveat" font-size="40">KV notes</text>
    <text x="705" y="268" text-anchor="middle" fill="#524d45" font-family="IBM Plex Mono" font-size="20">encoded alone</text>
  </g>
  <path id="down-arrows" d="M 159 330 L 159 440 M 432 330 L 432 440 M 705 330 L 705 440" stroke="#171512" stroke-width="4.5" stroke-linecap="round"/>
  <g id="stitched">
    <rect x="44" y="465" width="776" height="175" rx="16" fill="#171512"/>
    <text x="432" y="528" text-anchor="middle" fill="#f5c84c" font-family="IBM Plex Mono" font-size="24" font-weight="500">STITCHED LONG CONTEXT (UP TO 30K TOKENS)</text>
    <rect x="84" y="556" width="210" height="54" rx="8" fill="#214b70"/>
    <text x="189" y="591" text-anchor="middle" fill="#fbfaf7" font-family="IBM Plex Mono" font-size="22">KV 1</text>
    <rect x="327" y="556" width="210" height="54" rx="8" fill="#214b70"/>
    <text x="432" y="591" text-anchor="middle" fill="#fbfaf7" font-family="IBM Plex Mono" font-size="22">KV 2</text>
    <rect x="570" y="556" width="210" height="54" rx="8" fill="#214b70"/>
    <text x="675" y="591" text-anchor="middle" fill="#fbfaf7" font-family="IBM Plex Mono" font-size="22">KV 3</text>
  </g>
  <text id="fast-note" x="432" y="715" text-anchor="middle" fill="#524d45" font-family="Caveat" font-size="48" font-weight="700">Fast at query time — until look-alikes collide!</text>
</svg>
""",
                "anim": """
tl.fromTo("#ch1", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.45 }, 0.35);
tl.fromTo("#ch2", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.45 }, 0.8);
tl.fromTo("#ch3", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.45 }, 1.25);
tl.fromTo("#down-arrows", { strokeDashoffset: prep("#down-arrows") }, { strokeDashoffset: 0, duration: 0.6 }, 2.1);
tl.fromTo("#stitched", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.55 }, 2.8);
tl.fromTo("#fast-note", { opacity: 0 }, { opacity: 1, duration: 0.5 }, 4.2);
""",
            },
            {
                "kicker": "THE CATCH",
                "headline": "Encoded <em>alone</em> in a room",
                "captions": [
                    'When Jane Smith’s chunk was encoded alone, it <span class="red">never saw Jane Smyth</span>.',
                    'So it never wrote down <span class="hl">what sets them apart</span>.',
                ],
                "visual": """
<svg viewBox="0 0 864 788" width="864" height="788" fill="none" xmlns="http://www.w3.org/2000/svg">
  <path id="room1" d="M 38 60 L 392 56 L 396 560 L 34 564 Z" stroke="#171512" stroke-width="5" stroke-dasharray="14 10" fill="#ffffff"/>
  <text x="215" y="112" text-anchor="middle" fill="#524d45" font-family="IBM Plex Mono" font-size="22">WRITE TIME (ALONE)</text>
  <g id="fig1">
    <circle cx="215" cy="215" r="44" stroke="#214b70" stroke-width="6" fill="#e5eef6"/>
    <path d="M 215 259 L 215 390 M 155 305 Q 215 288 275 305 M 215 390 L 168 475 M 215 390 L 262 475" stroke="#214b70" stroke-width="6" stroke-linecap="round"/>
    <text x="215" y="532" text-anchor="middle" fill="#214b70" font-family="Caveat" font-size="48" font-weight="700">Jane Smith</text>
  </g>
  <path id="wall" d="M 432 40 L 432 585" stroke="#b53823" stroke-width="7" stroke-linecap="round"/>
  <g id="fig2">
    <path d="M 472 60 L 826 56 L 830 560 L 468 564 Z" stroke="#b53823" stroke-width="5" fill="#f4e3df"/>
    <text x="649" y="112" text-anchor="middle" fill="#b53823" font-family="IBM Plex Mono" font-size="22">HIDDEN COMPETITOR</text>
    <circle cx="649" cy="215" r="44" stroke="#b53823" stroke-width="6" fill="#fbfaf7"/>
    <path d="M 649 259 L 649 390 M 589 305 Q 649 288 709 305 M 649 390 L 602 475 M 649 390 L 696 475" stroke="#b53823" stroke-width="6" stroke-linecap="round"/>
    <text x="649" y="532" text-anchor="middle" fill="#b53823" font-family="Caveat" font-size="48" font-weight="700">Jane Smyth</text>
  </g>
  <g id="punch">
    <rect x="44" y="625" width="776" height="106" rx="14" fill="#f4e3df" stroke="#b53823" stroke-width="3"/>
    <text x="432" y="690" text-anchor="middle" fill="#b53823" font-family="Caveat" font-size="46" font-weight="700">No contrast at write time = blurred memory keys</text>
  </g>
</svg>
""",
                "anim": """
tl.fromTo("#room1", { strokeDashoffset: prep("#room1") }, { strokeDashoffset: 0, duration: 0.7 }, 0.3);
tl.fromTo("#fig1", { opacity: 0, scale: 0.9 }, { opacity: 1, scale: 1, duration: 0.5 }, 0.9);
tl.fromTo("#wall", { strokeDashoffset: prep("#wall") }, { strokeDashoffset: 0, duration: 0.5 }, 1.8);
tl.fromTo("#fig2", { opacity: 0, x: 30 }, { opacity: 1, x: 0, duration: 0.6 }, 2.3);
tl.fromTo("#punch", { opacity: 0, y: 16 }, { opacity: 1, y: 0, duration: 0.5 }, 3.8);
""",
            },
            {
                "kicker": "3 OPEN MODELS · UP TO 30K TOKENS",
                "headline": "Accuracy <em>crashes</em>",
                "captions": [
                    'Full prefill stays <span class="hl">94–100%</span> accurate up to 30k tokens.',
                    'Isolated KV chunks crash to <span class="red">28–50%</span>.',
                ],
                "visual": """
<svg viewBox="0 0 864 788" width="864" height="788" fill="none" xmlns="http://www.w3.org/2000/svg">
  <text x="44" y="62" fill="#524d45" font-family="IBM Plex Mono" font-size="22">NAME → CITY RETRIEVAL (QWEN2.5-1.5B/3B, GRANITE-3.3-2B)</text>
  <line x1="44" y1="600" x2="820" y2="600" stroke="#171512" stroke-width="3.5"/>
  <!-- Full prefill bar -->
  <g id="bar-full">
    <rect x="120" y="130" width="240" height="470" rx="14" fill="#214b70"/>
    <text x="240" y="106" text-anchor="middle" fill="#214b70" font-family="Instrument Serif" font-size="68">94–100%</text>
    <text x="240" y="655" text-anchor="middle" fill="#171512" font-family="IBM Plex Sans" font-size="30" font-weight="600">Full Prefill</text>
    <text x="240" y="694" text-anchor="middle" fill="#524d45" font-family="IBM Plex Mono" font-size="22">reads together</text>
  </g>
  <!-- Isolated bar -->
  <g id="bar-iso">
    <rect x="504" y="395" width="240" height="205" rx="14" fill="#b53823"/>
    <text x="624" y="370" text-anchor="middle" fill="#b53823" font-family="Instrument Serif" font-size="68">28–50%</text>
    <text x="624" y="655" text-anchor="middle" fill="#171512" font-family="IBM Plex Sans" font-size="30" font-weight="600">Isolated KV</text>
    <text x="624" y="694" text-anchor="middle" fill="#b53823" font-family="IBM Plex Mono" font-size="22">encoded alone</text>
  </g>
  <path id="drop-curve" d="M 378 190 Q 450 220 492 350" stroke="#b53823" stroke-width="5" stroke-linecap="round" fill="none"/>
  <text id="drop-lbl" x="456" y="210" fill="#b53823" font-family="Caveat" font-size="44" font-weight="700">huge drop!</text>
</svg>
""",
                "anim": """
tl.fromTo("#bar-full", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.6 }, 0.4);
tl.fromTo("#bar-iso", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.6 }, 2.2);
tl.fromTo("#drop-curve", { strokeDashoffset: prep("#drop-curve") }, { strokeDashoffset: 0, duration: 0.6 }, 2.9);
tl.fromTo("#drop-lbl", { opacity: 0 }, { opacity: 1, duration: 0.4 }, 3.4);
""",
            },
            {
                "kicker": "THE CORE MECHANISM",
                "headline": "<em>Write-time</em> damage",
                "captions": [
                    'Reading a full-context chunk from a short position is <span class="hl">harmless</span>.',
                    'This is <span class="red">write-time damage</span>, not read-time damage.',
                ],
                "visual": """
<svg viewBox="0 0 864 788" width="864" height="788" fill="none" xmlns="http://www.w3.org/2000/svg">
  <g id="w-card">
    <rect x="44" y="54" width="776" height="240" rx="18" fill="#f4e3df" stroke="#b53823" stroke-width="4"/>
    <text x="84" y="114" fill="#b53823" font-family="IBM Plex Mono" font-size="24" font-weight="500">WRITE TIME  ×  BROKEN</text>
    <text x="84" y="182" fill="#171512" font-family="Instrument Serif" font-size="54">Encoded without look-alikes</text>
    <text x="84" y="242" fill="#524d45" font-family="IBM Plex Sans" font-size="28">Damage happens when the KV cache is created.</text>
  </g>
  <g id="r-card">
    <rect x="44" y="344" width="776" height="210" rx="18" fill="#e5eef6" stroke="#214b70" stroke-width="4"/>
    <text x="84" y="404" fill="#214b70" font-family="IBM Plex Mono" font-size="24" font-weight="500">READ TIME  ·  HARMLESS</text>
    <text x="84" y="468" fill="#171512" font-family="Instrument Serif" font-size="50">Full-context KV read from short pos</text>
    <text x="84" y="520" fill="#524d45" font-family="IBM Plex Sans" font-size="28">Barely degrades at all once written properly.</text>
  </g>
  <g id="title-foot">
    <text x="432" y="655" text-anchor="middle" fill="#171512" font-family="Instrument Serif" font-size="58">Encoded Alone, Lost in a Crowd</text>
    <text x="432" y="715" text-anchor="middle" fill="#847d72" font-family="IBM Plex Mono" font-size="24">arjunkshah12345-hash.github.io/context-rot</text>
  </g>
</svg>
""",
                "anim": """
tl.fromTo("#r-card", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.55 }, 0.4);
tl.fromTo("#w-card", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.55 }, 2.1);
tl.fromTo("#title-foot", { opacity: 0 }, { opacity: 1, duration: 0.6 }, 4.0);
""",
            },
        ],
    },
    "contrast-prefix": {
        "title": "The Fix That Works: Show It the Competitors — Context Rot Short 2",
        "label": "SHORT 02",
        "beats": [
            {
                "kicker": "THE FIX",
                "headline": "Show it the <em>competitors</em>",
                "captions": [
                    'How do you fix an isolated KV chunk? Don’t just add <span class="hl">more context</span>.',
                    'Show it the <span class="red">competitors</span> before it writes its notes.',
                ],
                "visual": """
<svg viewBox="0 0 864 788" width="864" height="788" fill="none" xmlns="http://www.w3.org/2000/svg">
  <g id="pre-box">
    <rect x="44" y="68" width="776" height="230" rx="18" fill="#f4e3df" stroke="#b53823" stroke-width="4"/>
    <text x="84" y="122" fill="#b53823" font-family="IBM Plex Mono" font-size="24" font-weight="500">CONTRAST PREFIX (BEFORE ENCODING)</text>
    <text x="84" y="186" fill="#171512" font-family="IBM Plex Mono" font-size="30">Jane Smyth → Denver</text>
    <text x="84" y="232" fill="#171512" font-family="IBM Plex Mono" font-size="30">John Smith → Seattle</text>
    <text x="84" y="274" fill="#847d72" font-family="Caveat" font-size="36">colliding names in the room!</text>
  </g>
  <path id="arr1" d="M 432 315 L 432 415" stroke="#171512" stroke-width="5" stroke-linecap="round"/>
  <g id="target-box">
    <rect x="44" y="438" width="776" height="230" rx="18" fill="#e5eef6" stroke="#214b70" stroke-width="4"/>
    <text x="84" y="494" fill="#214b70" font-family="IBM Plex Mono" font-size="24" font-weight="500">NOW ENCODE TARGET CHUNK</text>
    <text x="84" y="564" fill="#171512" font-family="Instrument Serif" font-size="58">Jane Smith → Boston</text>
    <text x="84" y="624" fill="#214b70" font-family="Caveat" font-size="40" font-weight="700">Now the KV keys record what makes her unique!</text>
  </g>
</svg>
""",
                "anim": """
tl.fromTo("#pre-box", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.55 }, 0.5);
tl.fromTo("#arr1", { strokeDashoffset: prep("#arr1") }, { strokeDashoffset: 0, duration: 0.45 }, 1.8);
tl.fromTo("#target-box", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.55 }, 2.3);
""",
            },
            {
                "kicker": "CONTROLLED TEST · 2K UNRELATED PREFIX",
                "headline": "Random names <em>don’t help</em>",
                "captions": [
                    'Prepend <span class="hl">2,000 tokens</span> of unrelated names before encoding,',
                    'and accuracy only reaches <span class="red">4–35%</span>. Still broken.',
                ],
                "visual": """
<svg viewBox="0 0 864 788" width="864" height="788" fill="none" xmlns="http://www.w3.org/2000/svg">
  <g id="rand-pre">
    <rect x="44" y="52" width="776" height="220" rx="16" fill="#fbfaf7" stroke="#847d72" stroke-width="3.5" stroke-dasharray="10 8"/>
    <text x="84" y="106" fill="#524d45" font-family="IBM Plex Mono" font-size="22">2,000 TOKENS · UNRELATED NAMES</text>
    <text x="84" y="164" fill="#847d72" font-family="IBM Plex Mono" font-size="28">Carlos Rivera → Austin</text>
    <text x="84" y="210" fill="#847d72" font-family="IBM Plex Mono" font-size="28">Priya Patel → Miami</text>
    <text x="84" y="250" fill="#847d72" font-family="IBM Plex Mono" font-size="24">... (no overlap with Jane Smith)</text>
  </g>
  <g id="rand-bar">
    <rect x="192" y="450" width="480" height="190" rx="18" fill="#f4e3df" stroke="#b53823" stroke-width="4"/>
    <text x="432" y="538" text-anchor="middle" fill="#b53823" font-family="Instrument Serif" font-size="96">4–35%</text>
    <text x="432" y="604" text-anchor="middle" fill="#b53823" font-family="IBM Plex Mono" font-size="26" font-weight="500">ACCURACY · STILL BROKEN</text>
  </g>
  <text id="rand-note" x="432" y="720" text-anchor="middle" fill="#524d45" font-family="Caveat" font-size="46" font-weight="700">Prefix length alone is NOT what matters</text>
</svg>
""",
                "anim": """
tl.fromTo("#rand-pre", { opacity: 0, y: 18 }, { opacity: 1, y: 0, duration: 0.55 }, 0.35);
tl.fromTo("#rand-bar", { opacity: 0, scale: 0.92 }, { opacity: 1, scale: 1, duration: 0.55 }, 2.1);
tl.fromTo("#rand-note", { opacity: 0 }, { opacity: 1, duration: 0.45 }, 3.4);
""",
            },
            {
                "kicker": "CONTROLLED TRANSPLANT · +SHIFT",
                "headline": "Contrast prefix: <em>92–100%</em>",
                "captions": [
                    'Prepend <span class="hl">colliding names</span> + calibrated shift:',
                    'accuracy jumps to <span class="hl">92–100%</span>, matching full prefill.',
                ],
                "visual": """
<svg viewBox="0 0 864 788" width="864" height="788" fill="none" xmlns="http://www.w3.org/2000/svg">
  <line x1="44" y1="600" x2="820" y2="600" stroke="#171512" stroke-width="3.5"/>
  <g id="c-rand">
    <rect x="112" y="455" width="240" height="145" rx="14" fill="#b53823"/>
    <text x="232" y="430" text-anchor="middle" fill="#b53823" font-family="Instrument Serif" font-size="64">4–35%</text>
    <text x="232" y="655" text-anchor="middle" fill="#171512" font-family="IBM Plex Sans" font-size="28" font-weight="600">Unrelated Prefix</text>
    <text x="232" y="692" text-anchor="middle" fill="#847d72" font-family="IBM Plex Mono" font-size="22">2,000 tokens</text>
  </g>
  <g id="c-con">
    <rect x="512" y="135" width="240" height="465" rx="14" fill="#214b70"/>
    <text x="632" y="110" text-anchor="middle" fill="#214b70" font-family="Instrument Serif" font-size="68">92–100%</text>
    <text x="632" y="655" text-anchor="middle" fill="#171512" font-family="IBM Plex Sans" font-size="28" font-weight="600">Contrast Prefix</text>
    <text x="632" y="692" text-anchor="middle" fill="#214b70" font-family="IBM Plex Mono" font-size="22">colliding names + shift</text>
  </g>
  <path id="up-arr" d="M 366 445 Q 425 290 492 230" stroke="#214b70" stroke-width="5.5" stroke-linecap="round" fill="none"/>
  <text id="up-lbl" x="385" y="210" text-anchor="middle" fill="#214b70" font-family="Caveat" font-size="40" font-weight="700">matches full!</text>
</svg>
""",
                "anim": """
tl.fromTo("#c-rand", { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.5 }, 0.35);
tl.fromTo("#c-con", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.65 }, 1.6);
tl.fromTo("#up-arr", { strokeDashoffset: prep("#up-arr") }, { strokeDashoffset: 0, duration: 0.6 }, 2.4);
tl.fromTo("#up-lbl", { opacity: 0 }, { opacity: 1, duration: 0.4 }, 3.0);
""",
            },
            {
                "kicker": "HOW SHORT CAN IT BE?",
                "headline": "Just <em>250 tokens</em> is enough",
                "captions": [
                    'You don’t need 2,000 tokens.',
                    'About <span class="hl">250 tokens</span> (~25 competitor lines) suffices for one entity.',
                ],
                "visual": """
<svg viewBox="0 0 864 788" width="864" height="788" fill="none" xmlns="http://www.w3.org/2000/svg">
  <g id="tok-big">
    <rect x="44" y="96" width="776" height="150" rx="16" fill="#fbfaf7" stroke="#dbd5ca" stroke-width="3"/>
    <text x="84" y="156" fill="#847d72" font-family="IBM Plex Mono" font-size="24">2,000 TOKENS (LONG PREFIX)</text>
    <rect x="84" y="182" width="696" height="32" rx="8" fill="#dbd5ca"/>
  </g>
  <g id="tok-small">
    <rect x="44" y="310" width="776" height="240" rx="18" fill="#e5eef6" stroke="#214b70" stroke-width="4"/>
    <text x="84" y="370" fill="#214b70" font-family="IBM Plex Mono" font-size="26" font-weight="500">250 TOKENS (~25 LINES) · ENOUGH!</text>
    <rect x="84" y="400" width="110" height="36" rx="8" fill="#214b70"/>
    <text x="218" y="428" fill="#171512" font-family="IBM Plex Sans" font-size="28" font-weight="600">1/8th the length — same accuracy</text>
    <text x="84" y="505" fill="#214b70" font-family="Caveat" font-size="46" font-weight="700">1.00 on Qwen2.5-3B &amp; Granite-3.3-2B</text>
  </g>
  <text id="dense-note" x="432" y="660" text-anchor="middle" fill="#524d45" font-family="IBM Plex Mono" font-size="24">DENSITY OF COMPETITORS BEATS RAW LENGTH</text>
</svg>
""",
                "anim": """
tl.fromTo("#tok-big", { opacity: 0, y: 16 }, { opacity: 1, y: 0, duration: 0.45 }, 0.35);
tl.fromTo("#tok-small", { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.6 }, 1.6);
tl.fromTo("#dense-note", { opacity: 0 }, { opacity: 1, duration: 0.5 }, 3.2);
""",
            },
            {
                "kicker": "THE CRITICAL RULE",
                "headline": "Need <em>both</em> name halves",
                "captions": [
                    'You need <span class="hl">both</span> first-name and last-name look-alikes.',
                    'Cover only one axis of confusion, and <span class="red">the fix fails</span>.',
                ],
                "visual": """
<svg viewBox="0 0 864 788" width="864" height="788" fill="none" xmlns="http://www.w3.org/2000/svg">
  <g id="ax1">
    <rect x="44" y="64" width="370" height="230" rx="16" fill="#f4e3df" stroke="#b53823" stroke-width="3.5"/>
    <text x="76" y="118" fill="#b53823" font-family="IBM Plex Mono" font-size="22" font-weight="500">FIRST-NAME ONLY  ×</text>
    <text x="76" y="182" fill="#171512" font-family="IBM Plex Mono" font-size="28">Jane Smyth</text>
    <text x="76" y="228" fill="#171512" font-family="IBM Plex Mono" font-size="28">Jane Alvarez</text>
    <text x="76" y="272" fill="#b53823" font-family="Caveat" font-size="36" font-weight="700">fails alone!</text>
  </g>
  <g id="ax2">
    <rect x="450" y="64" width="370" height="230" rx="16" fill="#f4e3df" stroke="#b53823" stroke-width="3.5"/>
    <text x="482" y="118" fill="#b53823" font-family="IBM Plex Mono" font-size="22" font-weight="500">LAST-NAME ONLY  ×</text>
    <text x="482" y="182" fill="#171512" font-family="IBM Plex Mono" font-size="28">John Smith</text>
    <text x="482" y="228" fill="#171512" font-family="IBM Plex Mono" font-size="28">Maya Smith</text>
    <text x="482" y="272" fill="#b53823" font-family="Caveat" font-size="36" font-weight="700">fails alone!</text>
  </g>
  <g id="ax-both">
    <rect x="44" y="365" width="776" height="260" rx="18" fill="#e5eef6" stroke="#214b70" stroke-width="4.5"/>
    <text x="84" y="425" fill="#214b70" font-family="IBM Plex Mono" font-size="26" font-weight="500">BOTH FIRST-NAME + LAST-NAME  ·  WORKS</text>
    <text x="84" y="498" fill="#171512" font-family="Instrument Serif" font-size="56">Cover every way to be confused</text>
    <text x="84" y="568" fill="#214b70" font-family="Caveat" font-size="46" font-weight="700">Restores 92–100% accuracy</text>
  </g>
  <text x="432" y="715" text-anchor="middle" fill="#847d72" font-family="IBM Plex Mono" font-size="22">Encoded Alone, Lost in a Crowd</text>
</svg>
""",
                "anim": """
tl.fromTo("#ax1", { opacity: 0, y: 18 }, { opacity: 1, y: 0, duration: 0.45 }, 0.35);
tl.fromTo("#ax2", { opacity: 0, y: 18 }, { opacity: 1, y: 0, duration: 0.45 }, 0.9);
tl.fromTo("#ax-both", { opacity: 0, scale: 0.95 }, { opacity: 1, scale: 1, duration: 0.6 }, 2.2);
""",
            },
        ],
    },
    "why-fixes-fail": {
        "title": "Why the Obvious Fixes Fail — Context Rot Short 3",
        "label": "SHORT 03",
        "beats": [
            {
                "kicker": "END-TO-END REALITY CHECK",
                "headline": "Why the obvious fixes <em>fail</em>",
                "captions": [
                    'Can’t we just <span class="hl">patch a broken KV cache</span> at query time?',
                    'We tested the obvious end-to-end fixes—and <span class="red">they mostly fail</span>.',
                ],
                "visual": """
<svg viewBox="0 0 864 788" width="864" height="788" fill="none" xmlns="http://www.w3.org/2000/svg">
  <text x="432" y="74" text-anchor="middle" fill="#524d45" font-family="IBM Plex Mono" font-size="24">END-TO-END · ALL CHUNKS CACHED · QUERY UNKNOWN</text>
  <g id="f1">
    <rect x="64" y="130" width="736" height="145" rx="16" fill="#fbfaf7" stroke="#b53823" stroke-width="3.5"/>
    <text x="104" y="192" fill="#171512" font-family="Instrument Serif" font-size="48">1. Selective Recompute (5–15%)</text>
    <text x="104" y="244" fill="#b53823" font-family="IBM Plex Mono" font-size="24">×  recovers essentially nothing</text>
  </g>
  <g id="f2">
    <rect x="64" y="315" width="736" height="145" rx="16" fill="#fbfaf7" stroke="#b53823" stroke-width="3.5"/>
    <text x="104" y="377" fill="#171512" font-family="Instrument Serif" font-size="48">2. Selective Recompute (50%)</text>
    <text x="104" y="429" fill="#b53823" font-family="IBM Plex Mono" font-size="24">×  only half the gap · 2.0–2.2× CPU time</text>
  </g>
  <g id="f3">
    <rect x="64" y="500" width="736" height="145" rx="16" fill="#fbfaf7" stroke="#b53823" stroke-width="3.5"/>
    <text x="104" y="562" fill="#171512" font-family="Instrument Serif" font-size="48">3. Swap Only K or Only V</text>
    <text x="104" y="614" fill="#b53823" font-family="IBM Plex Mono" font-size="24">×  collapses to 0.00 accuracy</text>
  </g>
</svg>
""",
                "anim": """
tl.fromTo("#f1", { opacity: 0, x: -20 }, { opacity: 1, x: 0, duration: 0.45 }, 0.6);
tl.fromTo("#f2", { opacity: 0, x: -20 }, { opacity: 1, x: 0, duration: 0.45 }, 1.5);
tl.fromTo("#f3", { opacity: 0, x: -20 }, { opacity: 1, x: 0, duration: 0.45 }, 2.4);
""",
            },
            {
                "kicker": "FIX 1 · SELECTIVE RECOMPUTE (5–15%)",
                "headline": "5–15% recovers <em>nothing</em>",
                "captions": [
                    'Even with an <span class="hl">oracle CacheBlend selector</span>,',
                    'recomputing <span class="red">5–15% of tokens</span> recovers essentially none of the gap.',
                ],
                "visual": """
<svg viewBox="0 0 864 788" width="864" height="788" fill="none" xmlns="http://www.w3.org/2000/svg">
  <text x="44" y="58" fill="#524d45" font-family="IBM Plex Mono" font-size="22">NEAR CONTEXTS · QWEN2.5-1.5B (N=48 PAIRED)</text>
  <line x1="44" y1="600" x2="820" y2="600" stroke="#171512" stroke-width="3.5"/>
  <g id="sr-iso">
    <rect x="74" y="485" width="170" height="115" rx="12" fill="#847d72"/>
    <text x="159" y="462" text-anchor="middle" fill="#524d45" font-family="Instrument Serif" font-size="52">0.17</text>
    <text x="159" y="650" text-anchor="middle" fill="#171512" font-family="IBM Plex Mono" font-size="22">ISO</text>
  </g>
  <g id="sr-5">
    <rect x="294" y="472" width="170" height="128" rx="12" fill="#b53823"/>
    <text x="379" y="448" text-anchor="middle" fill="#b53823" font-family="Instrument Serif" font-size="52">0.19</text>
    <text x="379" y="650" text-anchor="middle" fill="#171512" font-family="IBM Plex Mono" font-size="22">SR 5%</text>
  </g>
  <g id="sr-15">
    <rect x="514" y="430" width="170" height="170" rx="12" fill="#b53823"/>
    <text x="599" y="406" text-anchor="middle" fill="#b53823" font-family="Instrument Serif" font-size="52">0.25</text>
    <text x="599" y="650" text-anchor="middle" fill="#171512" font-family="IBM Plex Mono" font-size="22">SR 15%</text>
  </g>
  <line id="full-ref" x1="44" y1="135" x2="820" y2="135" stroke="#214b70" stroke-width="4" stroke-dasharray="12 8"/>
  <text x="815" y="116" text-anchor="end" fill="#214b70" font-family="IBM Plex Mono" font-size="24" font-weight="500">FULL PREFILL: 0.69</text>
  <text id="flat-lbl" x="432" y="730" text-anchor="middle" fill="#b53823" font-family="Caveat" font-size="46" font-weight="700">Oracle selector still stuck near ISO!</text>
</svg>
""",
                "anim": """
tl.fromTo("#sr-iso", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.45 }, 0.35);
tl.fromTo("#sr-5", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.45 }, 1.1);
tl.fromTo("#sr-15", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.45 }, 1.8);
tl.fromTo("#flat-lbl", { opacity: 0 }, { opacity: 1, duration: 0.5 }, 2.7);
""",
            },
            {
                "kicker": "FIX 2 · 50% RECOMPUTE BUDGET",
                "headline": "Half the gap, <em>2× the cost</em>",
                "captions": [
                    'At <span class="hl">50% recompute</span>: only <span class="red">0.42–0.44</span> (vs. ISO 0.17, FULL 0.69).',
                    'And it costs <span class="red">2.0–2.2×</span> the CPU time of a full prefill.',
                ],
                "visual": """
<svg viewBox="0 0 864 788" width="864" height="788" fill="none" xmlns="http://www.w3.org/2000/svg">
  <line x1="44" y1="490" x2="820" y2="490" stroke="#171512" stroke-width="3.5"/>
  <g id="b-iso">
    <rect x="84" y="395" width="180" height="95" rx="12" fill="#847d72"/>
    <text x="174" y="372" text-anchor="middle" fill="#524d45" font-family="Instrument Serif" font-size="52">0.17</text>
    <text x="174" y="538" text-anchor="middle" fill="#171512" font-family="IBM Plex Mono" font-size="24">ISO</text>
  </g>
  <g id="b-50">
    <rect x="342" y="250" width="180" height="240" rx="12" fill="#b53823"/>
    <text x="432" y="226" text-anchor="middle" fill="#b53823" font-family="Instrument Serif" font-size="52">0.42–0.44</text>
    <text x="432" y="538" text-anchor="middle" fill="#b53823" font-family="IBM Plex Mono" font-size="24" font-weight="500">SR 50%</text>
  </g>
  <g id="b-full">
    <rect x="600" y="105" width="180" height="385" rx="12" fill="#214b70"/>
    <text x="690" y="82" text-anchor="middle" fill="#214b70" font-family="Instrument Serif" font-size="52">0.69</text>
    <text x="690" y="538" text-anchor="middle" fill="#214b70" font-family="IBM Plex Mono" font-size="24" font-weight="500">FULL</text>
  </g>
  <g id="cpu-badge">
    <rect x="64" y="592" width="736" height="145" rx="16" fill="#171512"/>
    <text x="432" y="652" text-anchor="middle" fill="#ff7b66" font-family="IBM Plex Mono" font-size="30" font-weight="500">CPU WALL TIME: 2.0–2.2× FULL PREFILL</text>
    <text x="432" y="704" text-anchor="middle" fill="#f6f4ef" font-family="IBM Plex Sans" font-size="22">66.8–73.4 s vs. 33.1 s full prefill — slower than starting fresh!</text>
  </g>
</svg>
""",
                "anim": """
tl.fromTo("#b-iso", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.45 }, 0.35);
tl.fromTo("#b-50", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.55 }, 1.1);
tl.fromTo("#b-full", { opacity: 0, y: 35 }, { opacity: 1, y: 0, duration: 0.55 }, 2.0);
tl.fromTo("#cpu-badge", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.55 }, 4.2);
""",
            },
            {
                "kicker": "FIX 3 · MIXING K & V",
                "headline": "K-only or V-only: <em>0.00</em>",
                "captions": [
                    'Swapping only the <span class="hl">keys</span> or only the <span class="hl">values</span>?',
                    'Mixing isolated and full encodings collapses to <span class="red">0.00</span>.',
                ],
                "visual": """
<svg viewBox="0 0 864 788" width="864" height="788" fill="none" xmlns="http://www.w3.org/2000/svg">
  <g id="k-card">
    <rect x="44" y="88" width="370" height="360" rx="18" fill="#f4e3df" stroke="#b53823" stroke-width="4"/>
    <text x="229" y="150" text-anchor="middle" fill="#b53823" font-family="IBM Plex Mono" font-size="24" font-weight="500">KONLY</text>
    <text x="229" y="198" text-anchor="middle" fill="#524d45" font-family="IBM Plex Sans" font-size="24">ISO Keys + FULL Values</text>
    <text x="229" y="348" text-anchor="middle" fill="#b53823" font-family="Instrument Serif" font-size="132">0.00</text>
  </g>
  <g id="v-card">
    <rect x="450" y="88" width="370" height="360" rx="18" fill="#f4e3df" stroke="#b53823" stroke-width="4"/>
    <text x="635" y="150" text-anchor="middle" fill="#b53823" font-family="IBM Plex Mono" font-size="24" font-weight="500">VONLY</text>
    <text x="635" y="198" text-anchor="middle" fill="#524d45" font-family="IBM Plex Sans" font-size="24">FULL Keys + ISO Values</text>
    <text x="635" y="348" text-anchor="middle" fill="#b53823" font-family="Instrument Serif" font-size="132">0.00</text>
  </g>
  <g id="kv-note">
    <rect x="44" y="518" width="776" height="175" rx="16" fill="#fbfaf7" stroke="#171512" stroke-width="3.5"/>
    <text x="432" y="586" text-anchor="middle" fill="#171512" font-family="Instrument Serif" font-size="48">Worse than consistent ISO (0.17)</text>
    <text x="432" y="646" text-anchor="middle" fill="#b53823" font-family="Caveat" font-size="44" font-weight="700">K and V must come from the same encoding!</text>
  </g>
</svg>
""",
                "anim": """
tl.fromTo("#k-card", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.5 }, 0.5);
tl.fromTo("#v-card", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.5 }, 1.2);
tl.fromTo("#kv-note", { opacity: 0, y: 18 }, { opacity: 1, y: 0, duration: 0.55 }, 2.6);
""",
            },
            {
                "kicker": "THE OPEN PROBLEM",
                "headline": "The gap remains <em>open</em>",
                "captions": [
                    'When every chunk is cached without knowing the question,',
                    'the <span class="red">end-to-end gap</span> to full prefill remains wide open.',
                ],
                "visual": """
<svg viewBox="0 0 864 788" width="864" height="788" fill="none" xmlns="http://www.w3.org/2000/svg">
  <g id="gap-box">
    <rect x="44" y="84" width="776" height="390" rx="20" fill="#171512"/>
    <text x="432" y="160" text-anchor="middle" fill="#f5c84c" font-family="IBM Plex Mono" font-size="26" font-weight="500">UNSOLVED END-TO-END GAP</text>
    <text x="432" y="274" text-anchor="middle" fill="#f6f4ef" font-family="Instrument Serif" font-size="76">ISO 0.17  →  FULL 0.69</text>
    <text x="432" y="362" text-anchor="middle" fill="#dbd5ca" font-family="IBM Plex Sans" font-size="30">Query-agnostic caching still needs</text>
    <text x="432" y="408" text-anchor="middle" fill="#ff7b66" font-family="IBM Plex Sans" font-size="30" font-weight="600">competitor-aware write-time representations.</text>
  </g>
  <g id="end-foot">
    <text x="432" y="590" text-anchor="middle" fill="#171512" font-family="Instrument Serif" font-size="56">Encoded Alone, Lost in a Crowd</text>
    <text x="432" y="655" text-anchor="middle" fill="#524d45" font-family="IBM Plex Mono" font-size="24">Paper + code: arjunkshah12345-hash.github.io/context-rot</text>
  </g>
</svg>
""",
                "anim": """
tl.fromTo("#gap-box", { opacity: 0, scale: 0.96 }, { opacity: 1, scale: 1, duration: 0.6 }, 0.35);
tl.fromTo("#end-foot", { opacity: 0, y: 16 }, { opacity: 1, y: 0, duration: 0.55 }, 2.2);
""",
            },
        ],
    },
}


def main():
    dur_path = os.path.join(TTS_OUT, "durations.json")
    durations = None
    if os.path.exists(dur_path):
        with open(dur_path) as f:
            durations = json.load(f)
        print(f"Loaded real TTS durations from {dur_path} (engine: {durations.get('engine')})")
    else:
        print("No durations.json yet; using 8.0s placeholder per beat")

    for slug, spec in SHORTS_SPEC.items():
        proj_dir = os.path.join(BASE_DIR, slug)
        comp_dir = os.path.join(proj_dir, "compositions")
        os.makedirs(comp_dir, exist_ok=True)

        if durations and slug in durations.get("shorts", {}):
            s_meta = durations["shorts"][slug]
            beats_meta = s_meta["beats"]
            total_dur = s_meta["total_duration"]
        else:
            beats_meta = [{"slot_duration": 8.0, "audio_duration": 7.4} for _ in spec["beats"]]
            total_dur = sum(b["slot_duration"] for b in beats_meta)

        for i, (beat, bm) in enumerate(zip(spec["beats"], beats_meta), 1):
            html = render_beat_html(
                slug=slug,
                beat_idx=i,
                total_beats=len(spec["beats"]),
                short_label=spec["label"],
                kicker=beat["kicker"],
                headline=beat["headline"],
                visual_html=beat["visual"],
                anim_js=beat["anim"],
                captions=beat["captions"],
                slot_dur=bm["slot_duration"],
                audio_dur=bm["audio_duration"],
            )
            with open(os.path.join(comp_dir, f"beat{i}.html"), "w") as f:
                f.write(html)

        idx_html = render_index_html(spec["title"], total_dur, beats_meta)
        with open(os.path.join(proj_dir, "index.html"), "w") as f:
            f.write(idx_html)
        print(f"Built {slug}: {len(spec['beats'])} beats, total {total_dur:.2f}s")


if __name__ == "__main__":
    main()
