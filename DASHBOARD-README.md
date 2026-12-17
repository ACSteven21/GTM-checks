# GTM Health Check - Live Dashboard with Alerts

Automated GTM/metrics domain monitoring with two levels of checks:
- **Hourly quick checks** - Fast `/healthy` endpoint checks every hour with live dashboard
- **Daily detailed checks** - Full GTM validation weekdays at 07:00 Europe/Brussels with email report

## What It Does

### Hourly Quick Check (`check_gtm_quick.py`)
- Runs every hour via GitHub Actions
- Tests only the `/healthy` endpoints for each metrics domain
- Stores results in `status.json` for dashboard display
- **Sends email alert only if issues are detected** (not every hour)
- Results are automatically published to GitHub Pages dashboard

### Daily Detailed Check (`check_gtm.py`)
- Runs weekdays at 07:00 Europe/Brussels (via GitHub Actions)
- Validates:
  1. Metrics endpoint health
  2. GTM container domain (first-party serving)
  3. GTM container ID presence
- Sends comprehensive email report every time it runs

### Live Dashboard
- Real-time status display for all domains
- Auto-refreshes every 30 seconds
- Shows healthy/unhealthy status per domain
- Displays summary stats (healthy count, issues)
- Accessible via GitHub Pages

## Files

- `check_gtm_quick.py` - Hourly quick health check script
- `check_gtm.py` - Daily detailed GTM validation (unchanged)
- `index.html` - GitHub Pages dashboard (displays real-time status)
- `status.json` - Current status results (auto-generated, published to dashboard)
- `websites.csv` - List of brands to check (unchanged)
- `.github/workflows/gtm-quick-check.yml` - Hourly check workflow
- `.github/workflows/gtm-check.yml` - Daily detailed check workflow (unchanged)

## Setup

### One-Time Configuration

1. **Enable GitHub Pages:**
   - Go to repo **Settings > Pages**
   - Set **Source** to "Deploy from a branch"
   - Set **Branch** to `gh-pages` and **folder** to `/ (root)`
   - Save

2. **Secrets** (already configured for daily check, used by both):
   - `SMTP_USER` - Gmail address sending alerts
   - `SMTP_PASSWORD` - Gmail App Password (16 characters)
   - `MAIL_TO` - Email address(es) to receive alerts

3. **Dashboard URL:**
   ```
   https://<your-username>.github.io/GTM-checks/
   ```

### How It Works

**Hourly Flow:**
1. GitHub Actions runs `check_gtm_quick.py` every hour
2. Script checks all `/healthy` endpoints
3. Results saved to `status.json`
4. If issues found → email alert sent
5. Files committed to `gh-pages` branch
6. Dashboard at GitHub Pages updates automatically

**Daily Flow:**
1. GitHub Actions runs `check_gtm.py` weekdays at 07:00 Brussels time
2. Full GTM validation performed
3. Comprehensive email report sent (always, not just on errors)
4. Full log attached to email
5. Report artifact stored for 30 days

## Email Alerts

### Hourly Check
- **Sent only if issues detected** (unhealthy endpoints)
- Subject: `⚠️ GTM Health Alert - X issue(s)`
- Lists all unreachable endpoints
- Includes link to dashboard

### Daily Check
- **Sent every weekday** (even if all healthy)
- Subject: `GTM health check - all clear` or `issues found`
- Comprehensive report with all three validations
- Full log attached

## Monitoring Your Domains

**Check the dashboard:**
- Visit: `https://<your-username>.github.io/GTM-checks/`
- Bookmarks this for quick status checks
- Refreshes automatically every 30 seconds

**When something fails:**
1. You receive an email alert (hourly checks only send on errors)
2. Dashboard shows red status immediately
3. Email includes domain name and endpoint URL
4. Check full daily report for detailed validation results

## Adding/Pausing Brands

Edit `websites.csv` - no code changes needed:

**Add new brand:**
```csv
New Brand,https://metrics.newbrand.com/healthy,pending
```

**Pause checking:**
```csv
Brand Name,https://metrics.brand.com/healthy,paused
```

**Resume checking:**
```csv
Brand Name,https://metrics.brand.com/healthy,live
```

## Schedules

| Check | Frequency | Time | Email |
|-------|-----------|------|-------|
| Quick check | Every hour | Any time | Only on errors |
| Detailed check | Weekdays | 07:00 Brussels | Always |

### Adjusting the Hourly Schedule

Edit `.github/workflows/gtm-quick-check.yml`:

```yaml
schedule:
  - cron: "0 * * * *"  # Change the cron expression
```

Examples:
- `0 * * * *` - Every hour
- `0 */2 * * *` - Every 2 hours
- `0 8-17 * * 1-5` - Every hour 8 AM-5 PM on weekdays

### Adjusting Daily Schedule

Same process as before. See `check_gtm.py` comments for seasonal timezone handling.

## Troubleshooting

### Dashboard shows "Loading health check data..."
- Wait a few minutes for first check to complete
- Verify GitHub Pages is enabled (Settings > Pages)
- Check Actions tab for workflow run status

### No email alert for failures
- Check SMTP secrets are set correctly
- Verify MAIL_TO environment variable is populated
- Check GitHub Actions run logs for errors

### "Failed to send alert email" in logs
- Verify Gmail App Password (not regular password)
- Confirm 2-Step Verification is enabled on Gmail account
- Check SMTP credentials in repo Secrets

## Local Testing

```powershell
# Set environment variables
$env:SMTP_USER = "your@gmail.com"
$env:SMTP_PASSWORD = "your-app-password"
$env:MAIL_TO = "recipient@example.com"

# Install dependencies
pip install -r requirements.txt

# Run hourly check
python check_gtm_quick.py

# Run daily detailed check
python check_gtm.py
```

## Files Generated

- `status.json` - Current status (hourly check output)
- `gtm_check_full_log.txt` - Detailed log (daily check output)
- Artifacts stored in GitHub Actions for 30 days

## Architecture

```
Every Hour:
  GitHub Actions
    └─> check_gtm_quick.py
        ├─> Check all /healthy endpoints
        ├─> Save to status.json
        └─> If errors: send alert email
            └─> Commit to gh-pages branch
                └─> Dashboard updates (auto-refreshes every 30s)

Weekdays at 07:00:
  GitHub Actions
    └─> check_gtm.py
        ├─> Check metrics endpoints
        ├─> Validate GTM domains
        ├─> Check GTM container IDs
        └─> Send detailed email report
            └─> Attach full log
                └─> Store artifact (30 days)
```

## Support

For issues or questions:
1. Check GitHub Actions logs (Actions tab)
2. Verify email secrets are set
3. Test manually with environment variables set
4. Review workflow output for specific error messages
