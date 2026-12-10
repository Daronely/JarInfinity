# JarInfinity

Automated hourly-commit bot, powered by GitHub Actions.

A workflow runs at the top of every hour, appends a timestamped entry to
`commits.log`, and pushes it back to this branch. The repository keeps a
steady commit history completely on its own: no server, no cron job on a
local machine, nothing to keep running.

این یک بات کامیت خودکار است: هر یک ساعت یک‌بار، GitHub Actions یک خط با تاریخ و
ساعت به فایل `commits.log` اضافه می‌کند و همان‌جا کامیت و پوش می‌کند. تاریخچه
کامل در `commits.log` و تب Actions قابل مشاهده است.

## How it works

| Item | Value |
| --- | --- |
| Workflow file | `.github/workflows/commit-bot.yml` |
| Schedule | `0 * * * *` (top of every hour, UTC) |
| Each run | appends one line to `commits.log`, then commits and pushes |
| Manual run | Actions tab -> Hourly Commit Bot -> Run workflow |

## Notes

- Times are in UTC. GitHub may delay scheduled runs by a few minutes under load.
- Because the bot itself pushes a commit every hour, the repository always
  counts as active, so GitHub will not disable the scheduled workflow.
