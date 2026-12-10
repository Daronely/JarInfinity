# 🫙 JarInfinity

**An infinite jar of commits — it never empties.**

A tiny heartbeat bot drops one commit into this jar **every 5 minutes**, so the
repo (and its contribution graph) never goes quiet.

## How it works

1. `.github/workflows/heartbeat.yml` fires on `*/5 * * * *` — the shortest
   schedule GitHub Actions supports.
2. It fetches `bot.py` straight from this repo and runs it.
3. `bot.py` talks only to the GitHub REST API using the workflow's built-in
   ephemeral `GITHUB_TOKEN` — **no plugins, no stored tokens, no third-party
   actions**.
4. Each beat appends a line to `activity.log`, bumps `stats.json`, and commits
   `heartbeat #N @ <UTC time>`.

## Files

| file | role |
|---|---|
| `bot.py` | the heartbeat — pure stdlib + REST API |
| `.github/workflows/heartbeat.yml` | the 5-minute timer |
| `activity.log` | every heartbeat, one line each |
| `stats.json` | running counters (`total_heartbeats`, ...) |

## About the 5-minute rate

- 5 minutes is GitHub's **minimum** scheduled interval, so `*/5` stays inside
  the allowed range — no rate-limit problem.
- Public repos get **free, unlimited** standard runner minutes, so ~288
  beats/day cost nothing.
- If this repo were private, `*/5` would need roughly 8,600 Actions
  minutes/month and would blow past the 2,000 free minutes — that is why the
  jar is public.
- Scheduled runs can start a few minutes late under platform load; the jar
  does not mind.
- A scheduled workflow gets auto-disabled after 60 days of repo silence —
  impossible here, because the jar keeps committing.

## Run a beat by hand

```bash
GH_TOKEN=<a PAT with repo scope> python3 bot.py
```

Or open the **Actions** tab, pick **Heartbeat**, and click *Run workflow*.

---

## 🫙 به فارسی

این مخزن یک ربات «ضربان قلب» است: هر ۵ دقیقه یک کامیت کوچک توی جار
می‌اندازد. هیچ توکن دائمی در این مخزن ذخیره نشده — ربات از توکن موقتِ خودِ
GitHub Actions استفاده می‌کند، بنابراین بعد از راه‌اندازی می‌توانید PAT
خودتان را با خیال راحت باطل (revoke) کنید.
