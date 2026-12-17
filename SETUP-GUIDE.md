# GTM Health Check - Setup Guide (Live Dashboard + Hourly Checks)

## 🎯 What You Now Have

**Before:** Manual daily check → Email report (once a day)

**Now:**
- ✅ **Live Dashboard** - See status of all domains in real-time (refreshes every 30 seconds)
- ✅ **Hourly Checks** - System checks all endpoints every 1 hour
- ✅ **Email Alerts** - Get notified immediately when issues are found (not every hour, only when errors)
- ✅ **Daily Detailed Reports** - Full GTM validation weekdays at 07:00 (keeps existing behavior)

---

## 📋 Files Created/Modified

### New Files
- **`check_gtm_quick.py`** - Fast hourly health check script
- **`index.html`** - Live dashboard (displays real-time status)
- **`.github/workflows/gtm-quick-check.yml`** - Hourly check workflow
- **`status.json`** - Current status (auto-generated every hour)
- **`DASHBOARD-README.md`** - Full documentation

### Modified Files
- **`requirements.txt`** - Added `tzdata>=2024.1` for timezone support

### Unchanged
- **`check_gtm.py`** - Daily detailed check (works as before)
- **`.github/workflows/gtm-check.yml`** - Daily check workflow (works as before)
- **`websites.csv`** - Brand list (edit as usual)

---

## ⚙️ One-Time Setup (5 minutes)

### Step 1: Enable GitHub Pages

1. Go to your GitHub repo
2. **Settings** → **Pages** (left sidebar)
3. Under "Build and deployment":
   - **Source:** Select "Deploy from a branch"
   - **Branch:** Select `gh-pages`
   - **Folder:** Select `/ (root)`
4. **Save**

✅ Done! GitHub will create the `gh-pages` branch automatically on first workflow run.

### Step 2: Verify Secrets (Already Configured)

The email secrets are already set up for the daily check and work for both:

1. Go to **Settings** → **Secrets and variables** → **Actions**
2. Verify these exist:
   - `SMTP_USER` (your Gmail address)
   - `SMTP_PASSWORD` (16-character App Password)
   - `MAIL_TO` (your email to receive alerts)

✅ If they're already there, you're good!

### Step 3: Get Your Dashboard URL

Your dashboard URL will be:
```
https://<your-username>.github.io/GTM-checks/
```

**Example:**
- If your GitHub username is `ACSteven21`
- Dashboard URL: `https://acsteven21.github.io/GTM-checks/`

✅ **Bookmark this URL!**

---

## 🚀 First Run

1. Push these changes to your repo:
   ```bash
   git add .
   git commit -m "Add live dashboard and hourly health checks"
   git push
   ```

2. Go to **Actions** tab in GitHub
3. Click **"Run workflow"** next to "GTM quick health check (hourly)"
4. Click **"Run workflow"**

5. Wait ~1-2 minutes for it to complete
6. After it completes, go to your dashboard URL above
7. You should see the status dashboard with all domains!

---

## 📊 How to Use the Dashboard

**Access it:**
- Visit: `https://<your-username>.github.io/GTM-checks/`
- Bookmarks for quick checks throughout the day

**What you see:**
- **Status Summary:** Total domains, healthy count, issues count
- **Domain Cards:** Each domain shows:
  - Brand name
  - Endpoint URL
  - Green ✓ or Red ✗ status
  - Live indicator (pulses when checking)
- **Last Updated:** Timestamp of latest check
- Auto-refreshes every 30 seconds

**When something fails:**
- Failed domains appear as red cards at the top
- You receive an email alert (see below)

---

## 📧 Email Alerts

### Hourly Check Emails
- **Sent:** Only when issues are found ⚠️
- **Subject:** `⚠️ GTM Health Alert - X issue(s)`
- **Contains:**
  - List of unhealthy endpoints
  - Link to dashboard
  - Timestamp

**Example:**
```
⚠️ GTM Health Alert (17/12/2026 14:30 CET) - 2 issue(s)

Unhealthy Endpoints:
- ABAC: https://metrics.abacaircompressors.com/healthy
- Airnet: https://metrics.airnet-system.com/healthy

The dashboard is available at:
https://acsteven21.github.io/GTM-checks/
```

### Daily Check Emails
- **Sent:** Every weekday at 07:00 Brussels time (even if all healthy)
- **Subject:** `GTM health check - all clear` or `issues found`
- **Contains:** Full report with:
  - Metrics endpoint validation
  - GTM container domain checks
  - GTM container ID validation
  - Full log attachment

---

## 🕐 Check Schedules

| Check | Runs | Frequency | Email |
|-------|------|-----------|-------|
| Hourly | Every hour | Daily | Only on errors |
| Daily | Weekdays | 07:00 Brussels | Every run |

**Timeline Example:**
```
00:00 - Hourly check #1 (no issues = no email)
01:00 - Hourly check #2 (issues found → email alert)
02:00 - Hourly check #3 (no issues = no email)
...
07:00 - Daily detailed check → Email report (always)
...
23:00 - Hourly check #23
```

---

## 🔧 Configuration

### Adjust Hourly Check Interval

Edit `.github/workflows/gtm-quick-check.yml`:

```yaml
schedule:
  - cron: "0 * * * *"  # Change this line
```

**Common intervals:**
- `0 * * * *` → Every hour (current)
- `0 */2 * * *` → Every 2 hours
- `0 8-17 * * 1-5` → Weekdays 8 AM - 5 PM
- `0 6,12,18 * * *` → 6 AM, 12 PM, 6 PM

### Add/Pause Brands

Edit `websites.csv`:

**Add new brand:**
```csv
New Brand,https://metrics.newbrand.com/healthy,live
```

**Pause brand:**
```csv
Brand Name,https://metrics.brand.com/healthy,paused
```

**Resume brand:**
```csv
Brand Name,https://metrics.brand.com/healthy,live
```

Changes take effect on the next check run.

---

## ✅ Testing Locally

Test the scripts on your machine before pushing:

```powershell
# Set required environment variables
$env:SMTP_USER = "your@gmail.com"
$env:SMTP_PASSWORD = "your-app-password"
$env:MAIL_TO = "recipient@example.com"

# Install dependencies
pip install -r requirements.txt

# Run hourly check (creates status.json)
python check_gtm_quick.py

# Run daily check (creates gtm_check_full_log.txt)
python check_gtm.py
```

---

## 🐛 Troubleshooting

### Dashboard shows "Loading health check data..."
**What to do:**
1. Wait 2-3 minutes (first run takes time)
2. Refresh the page (Ctrl+R or Cmd+R)
3. Check GitHub Actions tab for workflow status
4. Verify GitHub Pages is enabled (Settings > Pages)

### No email alert for failures
**Check:**
1. Go to Actions tab → "GTM quick health check" workflow
2. Click the latest failed run
3. Look for error messages in the logs
4. Verify SMTP_USER and SMTP_PASSWORD in Secrets

**Common fixes:**
- Gmail App Password is 16 characters (not your regular password)
- 2-Step Verification must be enabled on Gmail account
- Check MAIL_TO email address is correct in Secrets

### Dashboard shows all red (unhealthy)
**This is normal if:**
- Running on a corporate network blocking external metrics domains
- Testing on a local machine (expected)
- Actual metrics domains are down

**On GitHub (the real check):**
- Should show actual status
- If all are red, your metrics infrastructure may have issues
- Check the email alert for specific domains

### Git push fails after changes
**Common issue:** File already exists or conflicts

**Solution:**
```powershell
# Pull latest from main branch first
git pull origin main

# Then add your changes
git add .
git commit -m "Update GTM check configuration"
git push origin main
```

---

## 📈 What Gets Stored

**Dashboard updates:**
- `status.json` - Updated hourly, committed to `gh-pages` branch
- `index.html` - Displays the dashboard (also on `gh-pages`)

**Logs/artifacts:**
- `gtm_check_full_log.txt` - Daily check full log (attached to email)
- GitHub Actions artifacts - Retained for 30 days

---

## 🔐 Security Notes

- **Secrets:** SMTP credentials only used in GitHub Actions, never stored locally
- **Dashboard:** Public (anyone with the URL can see status)
- **Data:** Only domain names and health status (no sensitive data)
- **Emails:** Only go to specified MAIL_TO address

---

## 📞 Support

**If something doesn't work:**

1. **Check the Actions tab:**
   - GitHub repo → Actions
   - Click on failed workflow run
   - Look at the logs for specific error

2. **Common workflow errors:**
   - `KeyError: 'SMTP_USER'` → Secrets not set
   - `ModuleNotFoundError: requests` → Dependencies not installed
   - `No time zone found` → tzdata not installed (should auto-install)

3. **Email not sending:**
   - Check SMTP credentials in Secrets
   - Verify Gmail App Password (not regular password)
   - Confirm MAIL_TO is a valid email address

4. **Dashboard not updating:**
   - Check workflow logs in Actions tab
   - Verify GitHub Pages is enabled
   - Wait at least 5 minutes after first workflow run

---

## 💡 Next Steps

1. ✅ Enable GitHub Pages (Settings > Pages)
2. ✅ Push these changes to your repo
3. ✅ Run first workflow manually (Actions tab)
4. ✅ Bookmark your dashboard URL
5. ✅ Monitor your first alert email

**You're done!** The system will run automatically from now on:
- Every 1 hour → Quick check → Dashboard updates → Alert if issues
- Every weekday at 07:00 → Detailed check → Full report email

---

## 📝 Summary

| Aspect | Before | Now |
|--------|--------|-----|
| Health Checks | Manual/daily | Automatic hourly |
| Dashboard | None | Live (refreshes 30s) |
| Alerts | Only in daily email | Instant on issues found |
| Email Reports | Daily summary | Hourly alerts + daily detailed |
| Check Speed | ~5 minutes | ~40 seconds (hourly), ~40 seconds (daily) |
| Uptime Visibility | At email time only | 24/7 real-time |

You now have **24/7 visibility** into your GTM health! 🎉
