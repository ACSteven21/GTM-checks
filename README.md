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
2. Create a free [SendGrid](https://sendgrid.com/) account (100 emails/day
   free tier is plenty for this). Corporate M365 mailboxes commonly block
   SMTP AUTH, so we send through SendGrid's API instead - `MAIL_TO` can still
   be your Atlas Copco address, only the *sending* relay is SendGrid.
   - Under **Settings > Sender Authentication**, verify a single sender
     (an email address you control) - this becomes `MAIL_FROM`.
   - Under **Settings > API Keys**, create a key with **Mail Send** permission.
3. In the repo, go to **Settings > Secrets and variables > Actions** and add:

   | Secret | Example | Notes |
   |---|---|---|
   | `SENDGRID_API_KEY` | `SG.xxxxx` | the API key from SendGrid |
   | `MAIL_FROM` | the address you verified in SendGrid | |
   | `MAIL_TO` | `steven.gobeyn@atlascopco.com` | comma-separate for multiple recipients |

4. That's it - the workflow runs automatically Mon-Fri at 07:00 UTC. You can
   also trigger it manually from the **Actions** tab ("Run workflow").

## Local run

```powershell
$env:SENDGRID_API_KEY="SG.xxxxx"
$env:MAIL_FROM="you@example.com"
$env:MAIL_TO="you@example.com"
pip install -r requirements.txt
python check_gtm.py
```

## Adjusting the schedule

Edit the `cron` line in `.github/workflows/gtm-check.yml`. GitHub Actions
cron times are always UTC, so shift the hour for your local timezone /
daylight saving as needed.
