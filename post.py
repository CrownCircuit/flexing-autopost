"""Posts due Reels from queue.json to Instagram via the official Instagram API (Instagram Login).
Secrets needed: IG_TOKEN (long-lived token), IG_USER_ID. Videos are served by GitHub Pages."""
import json, os, sys, time, datetime as dt, urllib.request, urllib.parse

TOKEN = os.environ["IG_TOKEN"].strip(); USER = os.environ["IG_USER_ID"].strip()
# Instagram-login tokens start with "IG"; Facebook/system-user tokens (Unified login) use graph.facebook.com
API = "https://graph.instagram.com/v23.0" if TOKEN.startswith("IG") else "https://graph.facebook.com/v23.0"
BASE = os.environ["PAGES_BASE"].rstrip("/")  # e.g. https://<user>.github.io/<repo>

def call(method, path, **params):
    params["access_token"] = TOKEN
    data = urllib.parse.urlencode(params).encode()
    url = f"{API}/{path}"
    req = urllib.request.Request(url if method == "POST" else f"{url}?{data.decode()}", data=data if method == "POST" else None, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as r: return json.load(r)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{method} {path} -> {e.code}: {e.read().decode()[:500]}")

def publish(item):
    video_url = f"{BASE}/videos/{urllib.parse.quote(item['file'])}"
    c = call("POST", f"{USER}/media", media_type="REELS", video_url=video_url, caption=item["caption"], share_to_feed="true")
    cid = c["id"]; print("container", cid)
    for _ in range(60):  # up to ~10 min processing
        s = call("GET", cid, fields="status_code,status")
        print("status", s.get("status_code"), s.get("status", ""))
        if s.get("status_code") == "FINISHED": break
        if s.get("status_code") in ("ERROR", "EXPIRED"): raise RuntimeError(f"processing failed: {s}")
        time.sleep(10)
    else: raise RuntimeError("processing timed out")
    p = call("POST", f"{USER}/media_publish", creation_id=cid)
    return p["id"]

def main():
    if os.environ.get("CHECK_ONLY"):
        me = call("GET", USER, fields="username,media_count")
        print("Connected to Instagram as @%s (%s posts)" % (me.get("username"), me.get("media_count"))); return
    q = json.load(open("queue.json"))
    now = dt.datetime.now(dt.timezone.utc); changed = False
    for item in q:
        if item.get("posted") or not item.get("approved"): continue
        when = dt.datetime.fromisoformat(item["post_at"])
        if when > now: continue
        if now - when > dt.timedelta(hours=6):
            print("skipping, more than 6h late:", item["file"]); item["posted"] = "skipped-late"; changed = True; continue
        print("posting", item["file"])
        try:
            item["media_id"] = publish(item); item["posted"] = now.isoformat(); print("posted", item["media_id"])
        except Exception as e:
            item["last_error"] = str(e)[:300]; print("ERROR", e, file=sys.stderr)
        changed = True
        break  # one post per run
    if changed:
        json.dump(q, open("queue.json", "w"), indent=2, ensure_ascii=False)

if __name__ == "__main__":
    main()
