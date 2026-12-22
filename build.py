"""Render every script in specs/ that isn't in queue.json yet, add it to the queue, and prune posted videos from media/."""
import json, os, subprocess, sys, datetime as dt, glob
ROOT = os.path.dirname(os.path.abspath(__file__)); MEDIA = os.path.join(ROOT, "media", "videos")
cfg = json.load(open(os.path.join(ROOT, "config.json")))
q = json.load(open(os.path.join(ROOT, "queue.json")))
have = {x.get("spec") for x in q} | {os.path.splitext(x["file"])[0] for x in q}
os.makedirs(MEDIA, exist_ok=True)
made = 0
for sp in sorted(glob.glob(os.path.join(ROOT, "specs", "*.json"))):
    name = os.path.splitext(os.path.basename(sp))[0]
    if name in have: continue
    spec = json.load(open(sp))
    if not spec.get("post_at") or not spec.get("caption"):
        print("skip (needs post_at + caption):", name); continue
    out = os.path.join(MEDIA, name + ".mp4")
    print("rendering", name, flush=True)
    r = subprocess.run([sys.executable, os.path.join(ROOT, "render", "render.py"), sp, "--out", out])
    if r.returncode != 0 or not os.path.exists(out):
        print("FAILED", name); continue
    series = spec.get("series", "")
    q.append(dict(file=name + ".mp4", spec=name, series=series, post_at=spec["post_at"], caption=spec["caption"],
                  approved=bool(series in cfg.get("auto_approve_series", []) and not spec.get("hold"))))
    made += 1
    json.dump(q, open(os.path.join(ROOT, "queue.json"), "w"), indent=2, ensure_ascii=False)  # save after each video
# prune videos posted more than 2 days ago (Instagram has its own copy)
now = dt.datetime.now(dt.timezone.utc)
for x in q:
    p = x.get("posted")
    if p and p != "skipped-late":
        try:
            if now - dt.datetime.fromisoformat(p) > dt.timedelta(days=2):
                f = os.path.join(MEDIA, x["file"])
                if os.path.exists(f): os.remove(f); print("pruned", x["file"])
        except ValueError: pass
print("rendered", made)
