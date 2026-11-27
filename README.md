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
- `websites.csv` - the brands to check. Columns:
  - `brand` - display name used in the report.
  - `original_url` - the `https://metrics.<domain>/healthy` URL.
  - `status` - `live` to check it, anything else (e.g. `pending`) to skip it.
  - `gtm_checks` - `no` to run only the `/healthy` check and skip both GTM
    checks. Blank or `yes` runs everything.
  - `allowed_domains` - extra GTM script domains to accept for this brand,
    separated by `;`. Used when a site legitimately loads GTM from another
    brand's domain.
- `requirements.txt` - Python dependencies.
- `.github/workflows/gtm-check.yml` - schedules the run weekdays and wires up
  the secrets below.

## One-time setup

1. Push this folder to your repo: `https://github.com/ACSteven21/GTM-checks.git`.
2. Use a Gmail account to send the report (corporate M365 mailboxes commonly
   block SMTP AUTH, so Gmail is the simplest option that needs no IT ticket).
   `MAIL_TO` can still be your Atlas Copco address - only the *sending*
   mailbox is Gmail.
   - Enable 2-Step Verification on that Gmail account if not already on.
   - Create an **App Password**: Google Account > Security > 2-Step
     Verification > App passwords. Generate one for "Mail", copy the
     16-character password.
3. In the repo, go to **Settings > Secrets and variables > Actions** and add:

   | Secret | Example | Notes |
   |---|---|---|
   | `SMTP_USER` | `yourname@gmail.com` | the Gmail address sending the report |
   | `SMTP_PASSWORD` | the 16-character app password | not your normal Gmail password |
   | `MAIL_TO` | `steven.gobeyn@atlascopco.com` | comma-separate for multiple recipients |

4. That's it - the workflow runs automatically Mon-Fri at 07:00 UTC. You can
   also trigger it manually from the **Actions** tab ("Run workflow").

## Local run

```powershell
$env:SMTP_USER="yourname@gmail.com"
$env:SMTP_PASSWORD="app-password"
$env:MAIL_TO="you@example.com"
pip install -r requirements.txt
python check_gtm.py
```

## Adding or pausing a brand

Edit `websites.csv` - no code changes needed.

Add a new brand by appending one line:

```csv
New Brand,https://metrics.newbrand.com/healthy,pending
```

Set `status` to `pending` while the site isn't launched yet: it is left out of
the checks entirely and listed under "SKIPPED (not live)" instead of being
reported as a failure. Flip it to `live` on launch day and it starts being
checked on the next run. Anything other than `live` counts as not live, so you
can also use values like `paused` or `retired` if that reads better.

## Per-brand exceptions

Some brands legitimately don't fit the default rules. Two escape hatches, both
set in `websites.csv`:

**Health check only** - the site has no GTM container to validate, so only the
`/healthy` endpoint is checked:

```csv
Chicago Pneumatic,https://metrics.chicago-pneumatic.com/healthy,live,no,
```

These brands are listed under "GTM checks not applicable" in the log so it's
clear they were intentionally excluded rather than missed.

**Cross-domain GTM serving** - the site loads GTM from another brand's metrics
domain on purpose:

```csv
Leybold CN,https://metrics.leybold.cn/healthy,live,,metrics.leybold.com
```

Only the domains you list are accepted; any other unexpected domain still
fails, so this stays a targeted exception rather than a blanket pass. Use `;`
to list more than one.

## Adjusting the schedule

The report is sent at **07:00 Europe/Brussels, Mon-Fri**, year-round.

GitHub Actions cron is UTC-only and doesn't follow daylight saving, so a single
cron entry would drift by an hour twice a year. The workflow fires at both
05:00 and 06:00 UTC; `check_gtm.py` uses the event's cron expression and the
current Brussels offset to accept only the correct seasonal trigger. This
prevents both triggers from sending, even if GitHub delays a run. GitHub may
still start the accepted run later than 07:00; Actions schedules are best-effort
and do not guarantee an exact start time.

To change the time, set these in the workflow's `env:` block and update both
cron entries to the matching UTC hours:

- `TARGET_LOCAL_HOUR` - the local hour to send at (default `7`)
- `REPORT_TIMEZONE` - IANA timezone name (default `Europe/Brussels`)

Manual runs from the **Actions** tab ignore the hour guard and always run.
