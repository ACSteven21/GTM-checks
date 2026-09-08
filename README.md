# GTM Health Check

Automated weekday version of the manual Colab GTM/metrics domain check. Runs
in GitHub Actions on a schedule and emails the results, with the full log
attached.

## What it checks

1. **Metrics endpoint health** - each `https://metrics.<domain>/healthy` responds.
2. **GTM container domain** - the `gtm.js` script loaded by each site is
   served from that site's own `metrics.*` domain (or `www.googletagmanager.com`),
   not an unexpected third-party domain.
3. **GTM container ID present** - a `GTM-XXXXXXX` container ID is found on the page.

## Files

- `check_gtm.py` - main script, runs all three checks and sends the email.
- `websites.csv` - list of `original_url` values to check (one per line, the
  `.../healthy` URL). Add/remove sites here.
- `requirements.txt` - Python dependencies.
- `.github/workflows/gtm-check.yml` - schedules the run weekdays and wires up
  the secrets below.

## One-time setup

1. Push this folder to your repo: `https://github.com/ACSteven21/GTM-checks.git`.
2. In the repo, go to **Settings > Secrets and variables > Actions** and add:

   | Secret | Example | Notes |
   |---|---|---|
   | `SMTP_HOST` | `smtp.office365.com` | |
   | `SMTP_PORT` | `587` | |
   | `SMTP_USER` | `steven.gobeyn@atlascopco.com` | mailbox used to send |
   | `SMTP_PASSWORD` | *(app password)* | see note below |
   | `MAIL_FROM` | `steven.gobeyn@atlascopco.com` | optional, defaults to `SMTP_USER` |
   | `MAIL_TO` | `steven.gobeyn@atlascopco.com` | comma-separate for multiple recipients |

3. That's it - the workflow runs automatically Mon-Fri at 07:00 UTC. You can
   also trigger it manually from the **Actions** tab ("Run workflow").

### Note on the Office 365 mailbox password

Corporate Microsoft 365 tenants commonly disable SMTP AUTH / basic auth by
default. If login fails with an authentication error:

- Ask IT to enable **SMTP AUTH** for the mailbox, and use an **app password**
  if MFA is enabled (regular password won't work with MFA).
- If IT can't enable that, the simplest fallback is to use a free-tier
  transactional email service (e.g. a Gmail account with an app password, or
  a service like SendGrid/Mailgun) as the sender, with `MAIL_TO` still set to
  your Atlas Copco address.

## Local run

```powershell
$env:SMTP_HOST="smtp.office365.com"
$env:SMTP_PORT="587"
$env:SMTP_USER="you@example.com"
$env:SMTP_PASSWORD="app-password"
$env:MAIL_TO="you@example.com"
pip install -r requirements.txt
python check_gtm.py
```

## Adjusting the schedule

Edit the `cron` line in `.github/workflows/gtm-check.yml`. GitHub Actions
cron times are always UTC, so shift the hour for your local timezone /
daylight saving as needed.
