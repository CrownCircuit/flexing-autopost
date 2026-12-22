# Flexing Autopost
Posts approved Reels to Instagram on schedule using the official Instagram API.
- `videos/` — the videos (served publicly by GitHub Pages so Instagram can fetch them)
- `queue.json` — each item: file, caption, post_at (ISO time with timezone), approved (true/false)
- Only items with `"approved": true` are posted. One post per run, checked every 15 minutes.
Secrets: IG_TOKEN, IG_USER_ID, GH_PAT (fine-grained token with Secrets: write on this repo, for auto-refresh).
