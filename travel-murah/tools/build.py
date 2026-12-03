#!/usr/bin/env python3
"""Generate the HyperFrames composition for "Train Switzerland: 5 rahsia jimat".

Inputs:  tools/edl.json (shot list, edited-timeline seconds),
         assets/audio/voiceover.words.json (whisper word timings of the cut voiceover).
Outputs: index.html, compositions/{hook,tip1..tip5,outro,captions,flash1..6}.html

Run from the project root:  python3 tools/build.py
Then re-apply grades:       bash tools/grade.sh
"""
import json, os, re, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
W, H = 1080, 1920
TOTAL = 89.3
VO_LEN = 87.55

edl = json.load(open("tools/edl.json"))

# ---------------------------------------------------------------- beats
SEAMS = {"t1": 4.92, "t2": 18.88, "t3": 34.96, "t4": 49.52, "t5": 62.60, "out": 77.78}
TIPS = [
    # id, start, end, num, title, chip
    ("tip1", 4.92, 18.88, "01", "SAVER DAY PASS", "Saver Day Pass"),
    ("tip2", 18.88, 34.96, "02", "SUPERSAVER TICKET", "Supersaver Ticket"),
    ("tip3", 34.96, 49.52, "03", "HALF FARE CARD", "Half Fare Card"),
    ("tip4", 49.52, 62.60, "04", "ELAK BELI LAST MINUTE", "Elak last minute"),
    ("tip5", 62.60, 77.78, "05", "GUNA APP SBB MOBILE", "SBB Mobile"),
]

FONT_HEAD = "'Montserrat', sans-serif"
FONT_BODY = "'Inter', sans-serif"
FONT_DISP = "'League Gothic', sans-serif"
GOLD = "#FFC940"
RED = "#E5352B"

def f(x):
    return f"{x:.2f}".rstrip("0").rstrip(".") if x != int(x) else str(int(x))


# ================================================================ index.html
def build_index():
    shots, tweens = [], []
    for i, (sec, clip, _sin, a, b, look) in enumerate(edl):
        n = f"{i:02d}"
        d = b - a
        src = f"assets/clips/s{n}_{clip}.mp4"
        shots.append(
            f'      <div class="shot" id="shot-{n}">\n'
            f'        <video id="v-{n}" class="clip {look}" data-start="{f(a)}" data-duration="{f(round(d, 2))}" '
            f'data-track-index="0" src="{src}" muted playsinline></video>\n'
            f"      </div>"
        )
        # camera move on the untimed wrapper: hook punches settle in, the rest drift slowly
        if sec == "hook":
            s0, s1, x0, x1, ease = 1.14, 1.02, 0, 0, "expo.out"
        else:
            k = i % 4
            s0, s1 = [(1.0, 1.08), (1.08, 1.0), (1.04, 1.1), (1.1, 1.03)][k]
            x0, x1 = [(0, -18), (18, 0), (-14, 10), (0, 0)][k]
            ease = "none"
        tweens.append(
            f'      tl.fromTo("#shot-{n}", {{ scale: {s0}, x: {x0} }}, '
            f'{{ scale: {s1}, x: {x1}, duration: {f(round(d, 2))}, ease: "{ease}" }}, {f(a)});'
        )

    hosts = []
    hosts.append(sc("hook", 0, 4.92, 1))
    for tid, a, b, *_ in TIPS:
        hosts.append(sc(tid, a, round(b - a, 2), 1))
    hosts.append(sc("outro", 77.78, round(TOTAL - 77.78, 2), 1))
    hosts.append(
        f'      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" '
        f'data-start="4.92" data-duration="{f(round(83.0 - 4.92, 2))}" data-track-index="2" data-track-kind="captions" '
        f'data-width="{W}" data-height="{H}" style="z-index:30"></div>'
    )
    for k, (name, t) in enumerate(SEAMS.items(), 1):
        hosts.append(
            f'      <div id="flash{k}" data-composition-id="flash{k}" data-composition-src="compositions/flash{k}.html" '
            f'data-start="{f(round(t - 0.29, 2))}" data-duration="0.5" data-track-index="3" data-track-kind="graphics" '
            f'data-width="{W}" data-height="{H}" style="z-index:40"></div>'
        )

    audio = [
        f'    <audio id="vo" src="assets/audio/voiceover.wav" data-start="0" data-duration="{f(VO_LEN)}" '
        f'data-track-index="12" data-volume="1"></audio>'
    ]
    # sfx: start = picture time + 1 frame - file peak
    PEAK = {"whoosh": 0.162, "whoosh-cinematic": 2.503, "pop": 0.12, "impact-bass-1": 0.073,
            "impact-bass-2": 1.986, "click-soft": 0.073, "sparkle": 0.027}
    DUR = {"whoosh": 0.575, "whoosh-cinematic": 5.544, "pop": 0.72, "impact-bass-1": 2.116,
           "impact-bass-2": 2.592, "click-soft": 0.366, "sparkle": 1.802}
    cues = [
        ("impact-bass-1", 1.95, 0.55),        # strike through HARGA PENUH
        ("pop", 3.49, 0.45),                  # 5 RAHSIA badge
        ("whoosh-cinematic", 4.92, 0.45),     # into tip 1
        ("pop", 5.12, 0.35),
        ("whoosh", 18.88, 0.5), ("pop", 19.08, 0.35),
        ("whoosh", 34.96, 0.5), ("pop", 35.16, 0.35),
        ("impact-bass-2", 39.2, 0.45),        # 50%
        ("whoosh", 49.52, 0.5), ("pop", 49.72, 0.35),
        ("pop", 58.04, 0.45),                 # 10-20%
        ("whoosh", 62.60, 0.5), ("pop", 62.80, 0.35),
        ("click-soft", 68.95, 0.4), ("click-soft", 72.45, 0.4), ("click-soft", 74.0, 0.4),
        ("click-soft", 75.3, 0.4), ("click-soft", 76.15, 0.4),
        ("whoosh-cinematic", 77.78, 0.4),
        ("pop", 83.25, 0.45), ("pop", 84.2, 0.45),   # follow / like
        ("sparkle", 84.5, 0.35),                     # brand line
    ]
    lane_end = {}
    for j, (name, t, vol) in enumerate(cues):
        st = max(0, round(t + 1 / 30 - PEAK[name], 3))
        lane = next(l for l in range(6, 12) if lane_end.get(l, -1) <= st)
        lane_end[lane] = st + DUR[name]
        audio.append(
            f'    <audio id="sfx-{j:02d}" src="assets/sfx/{name}.mp3" data-start="{st}" '
            f'data-duration="{DUR[name]}" data-track-index="{lane}" data-volume="{vol}"></audio>'
        )

    out = f"""<!doctype html>
<html lang="ms" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      :root {{ --ground: #05070c; }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: var(--ground); }}
      #root {{ position: relative; width: 100%; height: 100%; overflow: hidden; }}
      .shot {{ position: absolute; inset: 0; z-index: 1; transform-origin: 50% 50%; }}
      .shot video {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }}
      /* legibility scrims: top band for titles, bottom band for captions */
      #scrim {{ position: absolute; inset: 0; z-index: 10; pointer-events: none;
        background:
          linear-gradient(180deg, rgba(4,8,16,.62) 0%, rgba(4,8,16,.18) 26%, rgba(4,8,16,0) 38%),
          linear-gradient(0deg, rgba(4,8,16,.55) 0%, rgba(4,8,16,.25) 30%, rgba(4,8,16,0) 46%); }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{f(TOTAL)}" data-width="{W}" data-height="{H}">
{chr(10).join(shots)}
      <div id="scrim" data-layout-ignore></div>
{chr(10).join(hosts)}
    </div>
{chr(10).join(audio)}
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
{chr(10).join(tweens)}
      tl.to({{}}, {{ duration: {f(TOTAL)} }}, 0);
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
    open("index.html", "w").write(out)


def sc(cid, start, dur, lane):
    return (
        f'      <div id="{cid}" data-composition-id="{cid}" data-composition-src="compositions/{cid}.html" '
        f'data-start="{f(start)}" data-duration="{f(dur)}" data-track-index="{lane}" data-track-kind="graphics" '
        f'data-width="{W}" data-height="{H}" style="z-index:20"></div>'
    )


def scene(cid, dur, css, body, script):
    return f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; font-family: {FONT_BODY}; color: #fff; }}
{css}
  </style>
  <div id="root" data-composition-id="{cid}" data-width="{W}" data-height="{H}">
{body}
  </div>
  <script>
    window.__timelines = window.__timelines || {{}};
    const tl = gsap.timeline({{ paused: true }});
{script}
    tl.to({{}}, {{ duration: {f(dur)} }}, 0);
    window.__timelines["{cid}"] = tl;
  </script>
</template>
"""


SHADOW = "0 6px 28px rgba(0,0,0,.45), 0 2px 6px rgba(0,0,0,.35)"

# ================================================================ hook
def build_hook():
    css = f"""
    #hk-pill {{ position: absolute; top: 318px; left: 120px; right: 192px; text-align: center; }}
    #hk-pill span {{ display: inline-block; padding: 14px 30px; border-radius: 999px; background: rgba(255,255,255,.14);
      border: 1.5px solid rgba(255,255,255,.35); font: 700 30px/1 {FONT_BODY}; letter-spacing: .22em; text-shadow: {SHADOW}; }}
    #hk-title {{ position: absolute; top: 420px; left: 120px; right: 192px; text-align: center;
      font: 400 150px/0.92 {FONT_DISP}; letter-spacing: 0.005em; text-transform: uppercase; text-shadow: {SHADOW}; }}
    #hk-l1, #hk-l2 {{ display: block; }}
    #hk-l2 {{ color: {GOLD}; position: relative; font-size: 196px; }}
    #hk-l2 .txt {{ position: relative; display: inline-block; }}
    #hk-strike {{ position: absolute; left: -10px; right: -10px; top: 50%; height: 16px; margin-top: -4px; border-radius: 8px;
      background: {RED}; transform-origin: 0% 50%; box-shadow: 0 4px 18px rgba(229,53,43,.55); }}
    #hk-badge {{ position: absolute; top: 740px; left: 120px; right: 300px; text-align: center; }}
    #hk-badge span {{ display: inline-block; padding: 20px 36px; border-radius: 18px; background: {RED};
      font: 900 56px/1 {FONT_HEAD}; letter-spacing: -0.01em; box-shadow: 0 18px 50px rgba(0,0,0,.35); }}
"""
    body = """    <div id="hk-pill"><span>SWITZERLAND · TRAIN</span></div>
    <div id="hk-title">
      <span id="hk-l1">Jangan bayar</span>
      <span id="hk-l2"><span class="txt">harga penuh<span id="hk-strike"></span></span></span>
    </div>
    <div id="hk-badge"><span>5 RAHSIA JIMAT</span></div>"""
    script = f"""
    tl.fromTo("#hk-title", {{ scale: 1.07 }}, {{ scale: 1, duration: 0.9, ease: "expo.out" }}, 0);
    tl.fromTo("#hk-pill", {{ opacity: 1, y: 0 }}, {{ opacity: 1, y: 0, duration: 0.01 }}, 0);
    tl.fromTo("#hk-strike", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.22, ease: "power3.in" }}, 1.74);
    tl.fromTo("#hk-l2", {{ x: 0 }}, {{ x: -10, duration: 0.05, ease: "power2.out" }}, 1.96);
    tl.to("#hk-l2", {{ x: 0, duration: 0.35, ease: "elastic.out(1, 0.5)" }}, 2.01);
    tl.fromTo("#hk-badge span", {{ opacity: 0, scale: 0.6, rotation: -4 }}, {{ opacity: 1, scale: 1, rotation: -2, duration: 0.45, ease: "back.out(1.6)" }}, 3.4);
    tl.to(["#hk-title", "#hk-pill", "#hk-badge"], {{ opacity: 0, filter: "blur(10px)", duration: 0.18, ease: "power2.in" }}, 4.7);
"""
    open("compositions/hook.html", "w").write(scene("hook", 4.92, css, body, script))


# ================================================================ tips
def build_tip(tid, start, end, num, title, chip, extra_css="", extra_body="", extra_script=""):
    dur = round(end - start, 2)
    p = tid
    css = f"""
    #{p}-card {{ position: absolute; top: 318px; left: 120px; right: 192px; text-shadow: {SHADOW}; }}
    #{p}-num {{ display: flex; align-items: baseline; gap: 18px; }}
    #{p}-num b {{ font: 400 150px/0.9 {FONT_DISP}; color: {GOLD}; }}
    #{p}-num i {{ font: 700 30px/1 {FONT_BODY}; font-style: normal; letter-spacing: .28em; opacity: .9; }}
    #{p}-title {{ margin-top: 10px; font: 400 128px/0.92 {FONT_DISP}; letter-spacing: 0.005em; }}
    #{p}-title span {{ display: inline-block; margin-right: 0.22em; }}
    #{p}-rule {{ margin-top: 26px; width: 140px; height: 8px; border-radius: 4px; background: {RED}; transform-origin: 0 50%; }}
    #{p}-chip {{ position: absolute; top: 318px; left: 120px; display: flex; align-items: center; gap: 16px;
      padding: 14px 28px 14px 16px; border-radius: 999px; background: rgba(8,12,22,.55); border: 1.5px solid rgba(255,255,255,.22); }}
    #{p}-chip b {{ display: inline-grid; place-items: center; width: 58px; height: 58px; border-radius: 50%; background: {GOLD};
      color: #111; font: 900 28px/1 {FONT_HEAD}; }}
    #{p}-chip span {{ font: 800 34px/1 {FONT_HEAD}; letter-spacing: -0.01em; }}
{extra_css}"""
    words = "".join(f'<span class="w">{html.escape(w)}</span>' for w in title.split())
    body = f"""    <div id="{p}-card">
      <div id="{p}-num"><b>{num}</b><i>TIP</i></div>
      <div id="{p}-title">{words}</div>
      <div id="{p}-rule"></div>
    </div>
    <div id="{p}-chip"><b>{num}</b><span>{html.escape(chip)}</span></div>
{extra_body}"""
    script = f"""
    tl.fromTo("#{p}-num", {{ opacity: 0, x: -40, filter: "blur(10px)" }}, {{ opacity: 1, x: 0, filter: "blur(0px)", duration: 0.45, ease: "expo.out" }}, 0.12);
    tl.fromTo("#{p}-title .w", {{ opacity: 0, filter: "blur(8px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: 0.16, ease: "power4.out", stagger: 0.08 }}, 0.3);
    tl.fromTo("#{p}-rule", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.5, ease: "expo.out" }}, 0.55);
    tl.to("#{p}-card", {{ opacity: 0, y: -24, filter: "blur(8px)", duration: 0.22, ease: "power2.in" }}, 3.3);
    tl.fromTo("#{p}-chip", {{ opacity: 0, x: -30 }}, {{ opacity: 1, x: 0, duration: 0.4, ease: "expo.out" }}, 3.48);
    tl.to("#{p}-chip", {{ opacity: 0, duration: 0.15, ease: "power2.in" }}, {f(dur - 0.2)});
{extra_script}"""
    open(f"compositions/{tid}.html", "w").write(scene(tid, dur, css, body, script))


def stat_parts(p, value, label, t_in, t_out, color=GOLD, top=720):
    css = f"""
    #{p}-stat {{ position: absolute; top: {top}px; left: 120px; right: 300px; text-align: center; text-shadow: {SHADOW}; }}
    #{p}-stat b {{ display: block; font: 400 280px/0.88 {FONT_DISP}; color: {color}; }}
    #{p}-stat span {{ display: inline-block; margin-top: 18px; padding: 14px 30px; border-radius: 999px;
      background: rgba(8,12,22,.6); font: 800 40px/1.1 {FONT_HEAD}; letter-spacing: .02em; }}"""
    body = f"""    <div id="{p}-stat"><b>{html.escape(value)}</b><span>{html.escape(label)}</span></div>"""
    script = f"""
    tl.fromTo("#{p}-stat b", {{ opacity: 0, scale: 0.55, filter: "blur(14px)" }}, {{ opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.55, ease: "back.out(1.5)" }}, {f(t_in)});
    tl.fromTo("#{p}-stat span", {{ opacity: 0, y: 24 }}, {{ opacity: 1, y: 0, duration: 0.4, ease: "expo.out" }}, {f(t_in + 0.25)});
    tl.to("#{p}-stat", {{ opacity: 0, filter: "blur(10px)", duration: 0.2, ease: "power2.in" }}, {f(t_out)});"""
    return css, body, script


def note_parts(p, text, t_in, t_out, warn=False, top=760):
    bg = RED if warn else "rgba(255,255,255,.92)"
    fg = "#fff" if warn else "#0b1220"
    css = f"""
    #{p}-note {{ position: absolute; top: {top}px; left: 120px; right: 300px; text-align: center; }}
    #{p}-note span {{ display: inline-block; max-width: 660px; padding: 22px 34px; border-radius: 20px; background: {bg}; color: {fg};
      font: 900 46px/1.1 {FONT_HEAD}; letter-spacing: -0.01em; box-shadow: 0 18px 50px rgba(0,0,0,.35); }}"""
    body = f"""    <div id="{p}-note"><span>{html.escape(text)}</span></div>"""
    script = f"""
    tl.fromTo("#{p}-note span", {{ opacity: 0, scale: 0.8, rotation: -3 }}, {{ opacity: 1, scale: 1, rotation: -1.5, duration: 0.45, ease: "back.out(1.5)" }}, {f(t_in)});
    tl.to("#{p}-note", {{ opacity: 0, filter: "blur(8px)", duration: 0.2, ease: "power2.in" }}, {f(t_out)});"""
    return css, body, script


def build_tips():
    s = {t[0]: t[1] for t in TIPS}
    # tip 1: "lagi awal korang beli, lagi lah murah" @16.12
    c, b, sc_ = note_parts("tip1", "Lagi awal beli, lagi murah", 16.12 - s["tip1"], 18.88 - s["tip1"] - 0.3)
    build_tip(*TIPS[0], c, b, sc_)
    # tip 2: "cari ... di apps ataupun laman web SBB" @23.72 ; "terikat kepada train tertentu" @32.02
    c1, b1, s1 = note_parts("tip2", "Cari di app / laman web SBB", 23.72 - s["tip2"], 29.0 - s["tip2"])
    c2, b2, s2 = note_parts("tip2w", "Terikat pada train tertentu", 32.02 - s["tip2"], 34.96 - s["tip2"] - 0.3, warn=True)
    build_tip(*TIPS[1], c1 + c2, b1 + "\n" + b2, s1 + s2)
    # tip 3: 50% @39.14 ; "train · aktiviti · gunung" @43.48
    c1, b1, s1 = stat_parts("tip3", "50%", "harga train", 39.14 - s["tip3"], 43.2 - s["tip3"])
    c2, b2, s2 = note_parts("tip3b", "Train · Aktiviti · Gunung", 43.48 - s["tip3"], 49.52 - s["tip3"] - 0.3)
    build_tip(*TIPS[2], c1 + c2, b1 + "\n" + b2, s1 + s2)
    # tip 4: 10–20% @57.98
    c, b, sc_ = stat_parts("tip4", "10–20%", "beza harga last minute", 57.98 - s["tip4"], 62.6 - s["tip4"] - 0.3, color="#FF5A4E")
    build_tip(*TIPS[3], c, b, sc_)
    # tip 5: app card with five features ticking in on their words
    p = "tip5"
    items = [("Jadual train", 68.90), ("Pilihan tiket", 72.42), ("Destinasi", 73.96), ("Tarikh & masa", 75.26), ("Perjalanan", 76.10)]
    css = f"""
    #{p}-app {{ position: absolute; top: 560px; left: 120px; right: 300px; padding: 40px 44px 30px; border-radius: 44px;
      background: rgba(10,14,24,.62); border: 1.5px solid rgba(255,255,255,.22); box-shadow: 0 30px 80px rgba(0,0,0,.4); }}
    #{p}-app h3 {{ font: 900 46px/1 {FONT_HEAD}; letter-spacing: -0.01em; margin-bottom: 24px; }}
    #{p}-app h3 em {{ font-style: normal; color: {RED}; }}
    #{p}-app .row {{ display: flex; align-items: center; gap: 22px; padding: 16px 0; border-top: 1px solid rgba(255,255,255,.14);
      font: 700 42px/1.1 {FONT_BODY}; }}
    #{p}-app .row b {{ display: inline-grid; place-items: center; width: 48px; height: 48px; border-radius: 50%; background: {GOLD};
      color: #111; font: 900 28px/1 {FONT_HEAD}; }}"""
    rows = "\n".join(f'      <div class="row" id="{p}-r{k}"><b>✓</b><span>{html.escape(t)}</span></div>' for k, (t, _) in enumerate(items))
    body = f"""    <div id="{p}-app">
      <h3><em>SBB</em> Mobile</h3>
{rows}
    </div>"""
    scr = f"""
    tl.fromTo("#{p}-app", {{ opacity: 0, y: 80, scale: 0.94 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "expo.out" }}, {f(66.35 - s[p])});
    tl.fromTo("#{p}-app .row", {{ opacity: 0.18 }}, {{ opacity: 0.18, duration: 0.01 }}, {f(66.35 - s[p])});"""
    for k, (_, t) in enumerate(items):
        scr += f"""
    tl.to("#{p}-r{k}", {{ opacity: 1, duration: 0.2, ease: "power2.out" }}, {f(t - s[p])});
    tl.fromTo("#{p}-r{k} b", {{ scale: 0.4 }}, {{ scale: 1, duration: 0.35, ease: "back.out(2)" }}, {f(t - s[p])});"""
    scr += f"""
    tl.to("#{p}-app", {{ opacity: 0, y: -30, filter: "blur(8px)", duration: 0.22, ease: "power2.in" }}, {f(77.78 - s[p] - 0.3)});"""
    build_tip(*TIPS[4], css, body, scr)


# ================================================================ outro
def build_outro():
    dur = round(TOTAL - 77.78, 2)
    t_follow, t_like, t_brand = 83.18 - 77.78, 84.16 - 77.78, 84.44 - 77.78
    css = f"""
    #ou-card {{ position: absolute; top: 560px; left: 120px; right: 300px; padding: 48px 34px 52px; border-radius: 48px; text-align: center;
      background: rgba(8,12,22,.66); border: 1.5px solid rgba(255,255,255,.2); box-shadow: 0 40px 100px rgba(0,0,0,.45); }}
    #ou-kicker {{ font: 700 34px/1.2 {FONT_BODY}; letter-spacing: .02em; opacity: .9; }}
    #ou-btns {{ display: flex; justify-content: center; gap: 26px; margin: 34px 0 40px; }}
    #ou-btns span {{ display: inline-block; padding: 22px 34px; border-radius: 999px; font: 900 42px/1 {FONT_HEAD}; letter-spacing: .02em; }}
    #ou-follow {{ background: {RED}; }}
    #ou-like {{ background: #fff; color: #0b1220; }}
    #ou-brand {{ font: 900 54px/1.04 {FONT_HEAD}; letter-spacing: -0.02em; color: {GOLD}; }}
    #ou-brand2 {{ margin-top: 10px; font: 700 34px/1 {FONT_BODY}; letter-spacing: .32em; }}
    #ou-brand .ch {{ display: inline-block; }}
    #ou-tt {{ display: inline-block; margin-bottom: 14px; padding: 8px 18px; border-radius: 999px; font: 800 26px/1 {FONT_BODY}; letter-spacing: .18em;
      background: #000; color: #fff; box-shadow: -3px 0 0 #25F4EE, 3px 0 0 #FE2C55; }}"""
    brand = "Kembara Eropah"
    chars = "".join(f'<span class="ch">{"&nbsp;" if c == " " else html.escape(c)}</span>' for c in brand)
    body = f"""    <div id="ou-card">
      <div id="ou-kicker">Nak lagi tips travel Eropah?</div>
      <div id="ou-btns"><span id="ou-follow">FOLLOW</span><span id="ou-like">LIKE</span></div>
      <div id="ou-tt">TIKTOK</div>
      <div id="ou-brand">{chars}</div>
      <div id="ou-brand2">TRAVEL &amp; TOURS</div>
    </div>"""
    script = f"""
    tl.fromTo("#ou-card", {{ opacity: 0, y: 90, scale: 0.94 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.7, ease: "expo.out" }}, {f(t_follow - 0.6)});
    tl.fromTo("#ou-kicker", {{ opacity: 0 }}, {{ opacity: 0.9, duration: 0.3 }}, {f(t_follow - 0.4)});
    tl.fromTo("#ou-follow", {{ opacity: 0, scale: 0.5 }}, {{ opacity: 1, scale: 1, duration: 0.45, ease: "back.out(1.8)" }}, {f(t_follow)});
    tl.fromTo("#ou-like", {{ opacity: 0, scale: 0.5 }}, {{ opacity: 1, scale: 1, duration: 0.45, ease: "back.out(1.8)" }}, {f(t_like)});
    tl.fromTo("#ou-tt", {{ opacity: 0, y: 12 }}, {{ opacity: 1, y: 0, duration: 0.4, ease: "expo.out" }}, {f(t_brand - 0.3)});
    tl.fromTo("#ou-brand .ch", {{ opacity: 0.25, filter: "blur(6px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: 0.2, stagger: 0.05, ease: "power2.out" }}, {f(t_brand)});
    tl.fromTo("#ou-brand2", {{ opacity: 0, y: 16 }}, {{ opacity: 1, y: 0, duration: 0.6, ease: "expo.out" }}, {f(t_brand + 0.5)});
"""
    open("compositions/outro.html", "w").write(scene("outro", dur, css, body, script))


# ================================================================ captions
FIX = {"7-day": "Saver Day", "lamawet": "laman web", "half-fair": "Half Fare", "10%-20%": "10–20%",
       "kembar": "Kembara", "eropa": "Eropah", "tren": "train", "sekejapkan,": "Sekejap,"}
KEY = {"saver", "day", "supersaver", "half", "fare", "50%", "10–20%", "sbb", "mobile", "murah", "last", "minute", "card", "ticket"}


def caption_words():
    d = json.load(open("assets/audio/voiceover.words.json"))
    ws = []
    for s in d["segments"]:
        for w in s["words"]:
            t = w["w"].strip()
            if ws and (t.startswith("-") or t == "%"):
                ws[-1] = [ws[-1][0] + t, ws[-1][1], w["e"]]
            else:
                ws.append([t, w["s"], w["e"]])
    out = []
    i = 0
    while i < len(ws):
        t, a, b = ws[i]
        # "Super 7 Tickets" -> "Supersaver Ticket"
        if t == "Super" and i + 1 < len(ws) and ws[i + 1][0] == "7":
            out.append(["Supersaver", a, ws[i + 1][2]])
            i += 2
            continue
        if t == "Tickets":
            t = "Ticket"
        t = FIX.get(t.lower(), t)
        out.append([t, a, b])
        i += 1
    return out


def build_captions():
    start0, end0 = 4.92, 83.0
    words = [w for w in caption_words() if start0 - 0.01 <= w[1] < end0]
    groups, cur = [], []
    for w in words:
        if cur:
            gap = w[1] - cur[-1][2]
            chars = sum(len(x[0]) + 1 for x in cur) + len(w[0])
            seam = any(abs(w[1] - t) < 0.05 for t in SEAMS.values())
            if len(cur) >= 3 or chars > 18 or gap >= 0.15 or re.search(r"[,.!?]$", cur[-1][0]) or seam:
                groups.append(cur)
                cur = []
        cur.append(w)
    if cur:
        groups.append(cur)

    css = f"""
    .cg {{ position: absolute; left: 120px; right: 300px; top: 1060px; height: 170px; display: flex; align-items: flex-end;
      justify-content: center; text-align: center; overflow: visible; }}
    .cg .line {{ display: inline-block; max-width: 660px; font: 800 60px/1.12 {FONT_HEAD}; letter-spacing: -0.01em;
      text-shadow: 0 4px 18px rgba(0,0,0,.55), 0 2px 4px rgba(0,0,0,.5); }}
    .cg .cw {{ display: inline-block; margin: 0 0.12em; color: #fff; transform-origin: 50% 80%; }}
    .cg .k {{ color: {GOLD}; }}"""
    body, script = [], []
    for gi, g in enumerate(groups):
        a = round(g[0][1] - start0 - 0.04, 2)
        nxt = groups[gi + 1][0][1] - start0 if gi + 1 < len(groups) else g[-1][2] - start0 + 0.4
        b = round(min(max(g[-1][2] - start0 + 0.25, a + 0.5), nxt - 0.08), 2)
        a = max(0.1 if gi == 0 else 0, a)
        spans = []
        for wi, (t, ws_, we) in enumerate(g):
            k = " k" if t.lower().strip(",.!?") in KEY or any(x in t.lower() for x in ("saver", "fare", "%")) else ""
            spans.append(f'<span class="cw{k}" id="cw-{gi}-{wi}">{html.escape(t)}</span>')
        body.append(
            f'    <div class="cg clip" id="cg-{gi}" data-start="{f(a)}" data-duration="{f(round(b - a, 2))}" data-track-index="0" '
            f'data-layout-allow-caption-zone><span class="line">{" ".join(spans)}</span></div>'
        )
        script.append(
            f'    tl.fromTo("#cg-{gi} .line", {{ opacity: 0, y: 14 }}, {{ opacity: 1, y: 0, duration: 0.12, ease: "power3.out" }}, {f(a)});'
            f'\n    tl.to("#cg-{gi} .line", {{ opacity: 0, duration: 0.06, ease: "power2.in" }}, {f(round(b - 0.07, 2))});'
            f'\n    tl.set("#cg-{gi} .line", {{ opacity: 0 }}, {f(b)});'
        )
        for wi, (t, ws_, we) in enumerate(g):
            tw = round(ws_ - start0, 2)
            script.append(
                f'    tl.fromTo("#cw-{gi}-{wi}", {{ scale: 1 }}, {{ scale: 1.12, duration: 0.08, ease: "power2.out" }}, {f(max(a, tw))});'
                f'\n    tl.to("#cw-{gi}-{wi}", {{ scale: 1, duration: 0.18, ease: "power2.out" }}, {f(max(a, tw) + 0.1)});'
            )
    open("compositions/captions.html", "w").write(
        scene("captions", round(end0 - start0, 2), css, "\n".join(body), "\n".join(script))
    )
    return len(groups)


# ================================================================ flashes (registry block, re-sized for 9:16)
def build_flashes():
    src = open("compositions/editorial-flash-overlay.html").read()
    src = src.replace("width: 1920px;", f"width: {W}px;").replace("height: 1080px;", f"height: {H}px;")
    src = src.replace('data-width="1920"', f'data-width="{W}"').replace('data-height="1080"', f'data-height="{H}"')
    for k in range(1, len(SEAMS) + 1):
        s = src.replace('id="editorial-flash-overlay"', f'id="flash{k}-root"')
        s = s.replace('data-composition-id="editorial-flash-overlay"', f'data-composition-id="flash{k}"')
        s = s.replace('data-duration="4"', 'data-duration="0.5"')
        open(f"compositions/flash{k}.html", "w").write(s)


if __name__ == "__main__":
    os.makedirs("compositions", exist_ok=True)
    build_index()
    build_hook()
    build_tips()
    build_outro()
    n = build_captions()
    build_flashes()
    print("built: index + hook + 5 tips + outro + captions (%d groups) + %d flashes" % (n, len(SEAMS)))
