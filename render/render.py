"""Render an AI-tips reel from a spec: Kokoro voice -> timing -> GSAP page frames (headless Chrome) -> ffmpeg."""
import json, os, sys, math, wave, subprocess, asyncio
import numpy as np
HERE0 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE0)
import kvoice

W, H, FPS, SR = 1080, 1920, 30, 24000
HERE = os.path.dirname(os.path.abspath(__file__))

def wav_write(p, a, sr):
    with wave.open(p, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())

def music(total, sr=44100, seed=1):
    """Soft modern bed: warm pad chords, sub bass, light kick + hats, 96 bpm."""
    rng = np.random.default_rng(seed)
    t = np.arange(int(total * sr)) / sr; out = np.zeros_like(t)
    beat = 60 / 96; bar = beat * 4
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    progs = [[(50, [62, 65, 69, 72]), (46, [58, 62, 65, 69]), (43, [58, 62, 65, 67]), (45, [57, 61, 64, 67])],
             [(45, [60, 64, 67, 71]), (41, [57, 60, 64, 67]), (48, [55, 60, 64, 67]), (43, [55, 59, 62, 67])]]
    prog = progs[seed % 2]
    for b in range(int(total / bar) + 1):
        root, ch = prog[b % 4]; t0 = b * bar; i0 = int(t0 * sr); i1 = min(len(t), int((t0 + bar) * sr))
        if i0 >= len(t): break
        u = t[i0:i1] - t0
        pad = sum(np.sin(2 * np.pi * hz(m) * u + np.sin(2 * np.pi * 0.3 * u)) for m in ch) / len(ch)
        out[i0:i1] += .10 * pad * np.minimum(1, u / .6) * np.minimum(1, (bar - u) / .4)
        out[i0:i1] += .10 * np.sin(2 * np.pi * hz(root - 12) * u) * np.exp(-u * 1.2)
        for k in range(4):
            s0 = t0 + k * beat; j0 = int(s0 * sr)
            if j0 >= len(t): break
            if k in (0, 2):
                kk = min(len(t), j0 + int(.3 * sr)); u2 = t[j0:kk] - s0
                out[j0:kk] += .28 * np.sin(2 * np.pi * (48 + 70 * np.exp(-u2 * 28)) * u2) * np.exp(-u2 * 10)
            if k in (1, 3):
                kk = min(len(t), j0 + int(.15 * sr)); u2 = t[j0:kk] - s0
                out[j0:kk] += .05 * rng.standard_normal(kk - j0) * np.exp(-u2 * 30)
            for hh in (0, .5):
                h0 = int((s0 + hh * beat) * sr); h1 = min(len(t), h0 + int(.04 * sr))
                if h0 < len(t): out[h0:h1] += .025 * rng.standard_normal(h1 - h0) * np.exp(-(t[h0:h1] - t[h0]) * 80)
    out = np.convolve(out, np.ones(3) / 3, "same")
    return (out / (np.abs(out).max() + 1e-9) * .8).astype(np.float32)

def sfx(total, events):
    out = np.zeros(int(total * SR), np.float32); rng = np.random.default_rng(3)
    for t0, kind in events:
        i0 = int(max(0, t0) * SR)
        if i0 >= len(out): continue
        if kind == "whoosh":
            n = int(.5 * SR); u = np.arange(n) / SR; nz = np.convolve(rng.standard_normal(n), np.ones(8) / 8, "same")
            s = .18 * nz * np.sin(np.pi * u / .5) ** 2
        elif kind == "pop":
            n = int(.12 * SR); u = np.arange(n) / SR; s = .2 * np.sin(2 * np.pi * (500 + 900 * np.exp(-u * 40)) * u) * np.exp(-u * 35)
        elif kind == "ding":
            n = int(.7 * SR); u = np.arange(n) / SR; s = .12 * (np.sin(2 * np.pi * 1318 * u) + .5 * np.sin(2 * np.pi * 1975 * u)) * np.exp(-u * 6)
        s = s[:len(out) - i0]; out[i0:i0 + len(s)] += s
    return out

def build_audio(spec, wd):
    segs = [spec["hook"]["say"]] + [it["say"] for it in spec["items"]] + [spec["cta"]["say"]]
    timing, lines, parts = [], [], []; t = 0.45
    for i, s in enumerate(segs):
        a, sr = kvoice.say(s, f"{wd}/v{i}.wav", spec.get("voice", "am_michael"), spec.get("speed", 1.08)); a = np.asarray(a, np.float32)
        timing.append(dict(start=round(t, 3), dur=round(len(a) / SR, 3))); lines.append(dict(text=s, start=round(t, 3), dur=round(len(a) / SR, 3)))
        parts.append((t, a)); t += len(a) / SR + (0.55 if i in (0, len(segs) - 2) else 0.4)
    total = t + 1.4
    voice = np.zeros(int(total * SR), np.float32)
    for t0, a in parts: i0 = int(t0 * SR); voice[i0:i0 + len(a)] += a
    ev = [(tm["start"] - .35, "whoosh") for tm in timing[1:]] + [(timing[0]["start"] - .1, "pop"), (timing[-1]["start"] + 1.3, "ding")]
    wav_write(f"{wd}/voice.wav", voice, SR); wav_write(f"{wd}/fx.wav", sfx(total, ev), SR)
    wav_write(f"{wd}/music.wav", music(total, seed=spec.get("seed", 1)), 44100)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{wd}/voice.wav", "-i", f"{wd}/music.wav", "-i", f"{wd}/fx.wav", "-filter_complex",
        "[0:a]aresample=44100,highpass=f=70,equalizer=f=180:t=q:w=1:g=2,equalizer=f=5000:t=q:w=1.5:g=2.5,acompressor=threshold=0.12:ratio=3:attack=8:release=120,volume=1.8,asplit=2[v][sc];"
        "[1:a]volume=0.16,afade=t=out:st=%.2f:d=1.2[m];[m][sc]sidechaincompress=threshold=0.03:ratio=5:attack=20:release=400[md];[2:a]aresample=44100[fx];"
        "[v][md][fx]amix=inputs=3:normalize=0,alimiter=limit=0.95[out]" % (total - 1.3), "-map", "[out]", "-ar", "44100", f"{wd}/mix.wav"], check=True)
    hop = SR // FPS
    env = np.array([math.sqrt(float(np.mean(voice[k:k + hop] ** 2))) for k in range(0, len(voice) - hop, hop)])
    env = np.clip(env / (np.percentile(env[env > 0.01], 90) + 1e-6), 0, 1); env = np.convolve(env, [.25, .5, .25], "same")
    return timing, lines, total, [round(float(x), 2) for x in env]

async def frames(spec_full, wd, out, preview=None):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path=os.environ.get("CHROME", "/usr/bin/google-chrome"), args=["--disable-gpu", "--font-render-hinting=none"])
        pg = await br.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        await pg.add_init_script("window.SPEC=" + json.dumps(spec_full) + ";")
        await pg.goto("file://" + HERE + "/" + "engine.html"); await pg.wait_for_function("window.READY===true")
        await pg.evaluate("document.fonts.ready")
        n = int(spec_full["total"] * FPS)
        if preview:
            for tt in preview:
                await pg.evaluate(f"renderAt({tt})"); await pg.screenshot(path=f"{wd}/prev_{tt:05.1f}.jpg", type="jpeg", quality=85)
            await br.close(); return
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-", "-i", f"{wd}/mix.wav",
                               "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", out + ".tmp.mp4"], stdin=subprocess.PIPE)
        for fi in range(n):
            await pg.evaluate(f"renderAt({fi / FPS})")
            ff.stdin.write(await pg.screenshot(type="jpeg", quality=92))
        ff.stdin.close(); ff.wait(); await br.close()
        if ff.returncode == 0: os.replace(out + ".tmp.mp4", out)

def main(spec_path, out=None, preview=None):
    spec = json.load(open(spec_path)); name = os.path.splitext(os.path.basename(spec_path))[0]
    wd = f"{HERE}/work/{name}"; os.makedirs(wd, exist_ok=True)
    timing, lines, total, env = build_audio(spec, wd)
    full = dict(spec, timing=timing, lines=lines, total=total, env=env)
    out = out or f"{HERE}/out/{name}.mp4"; os.makedirs(os.path.dirname(out), exist_ok=True)
    asyncio.run(frames(full, wd, out, preview))
    print(name, "total", round(total, 1))

if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument("spec"); ap.add_argument("--out"); ap.add_argument("--preview", nargs="*", type=float)
    a = ap.parse_args(); main(a.spec, a.out, a.preview)
