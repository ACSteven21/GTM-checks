# 🎉 Your GTM Live Dashboard is Ready!

## What Was Built

A complete live monitoring solution with:

### 1. **Live Dashboard** (`index.html`)
- **Access:** `https://<your-username>.github.io/GTM-checks/`
- Shows green ✓ or red ✗ status for each domain
- Auto-refreshes every 30 seconds
- Shows summary: total domains, healthy count, issues count
- Real-time status indicator with pulse animation

### 2. **Hourly Health Checks** (`check_gtm_quick.py`)
- Runs every 1 hour automatically
- Tests only `/healthy` endpoints (fast: ~40 seconds)
- Stores results in `status.json`
- **Email alerts ONLY when issues found** (not every hour!)

### 3. **Email Alerts on Issues**
- Alert subject: `⚠️ GTM Health Alert - X issue(s)`
- Lists unhealthy endpoints
- Includes link to dashboard
- Only sent when problems detected

### 4. **Daily Reports** (unchanged)
- Still runs weekdays at 07:00 Brussels time
- Full GTM validation (domain, container ID, etc.)
- Comprehensive email with detailed report

---

## Quick Setup (5 minutes)

### Step 1: Enable GitHub Pages
1. Go to repo Settings → **Pages**
2. Set Source: **Deploy from a branch**
3. Branch: **gh-pages**, Folder: **/ (root)**
4. Save

### Step 2: Push Changes
```bash
git add .
git commit -m "Add live dashboard and hourly checks"
git push
```

### Step 3: First Run
1. Go to Actions tab
2. Click "GTM quick health check (hourly)"
3. Click "Run workflow" → "Run workflow"
4. Wait 1-2 minutes

### Step 4: Check Dashboard
Visit: `https://<your-username>.github.io/GTM-checks/`

✅ **Done!** You'll see live status and get alerts automatically.

---

## Files Overview

| File | Purpose | Auto-runs |
|------|---------|-----------|
| `check_gtm_quick.py` | Fast hourly check | Every 1 hour |
| `index.html` | Dashboard webpage | N/A (served by GitHub Pages) |
| `status.json` | Current status (JSON) | Generated hourly |
| `.github/workflows/gtm-quick-check.yml` | Hourly workflow | Every 1 hour |
| `.github/workflows/gtm-check.yml` | Daily workflow | Weekdays 07:00 |
| `SETUP-GUIDE.md` | Detailed setup instructions | N/A |
| `DASHBOARD-README.md` | Full documentation | N/A |

---

## How You'll Use It

**Throughout the day:**
1. Bookmark: `https://<your-username>.github.io/GTM-checks/`
2. Check status anytime (live, refreshes every 30 seconds)
3. If red ✗ appears → You'll get an email alert
4. Click the alert link to see dashboard

**Daily:**
1. Receive detailed weekly report at 07:00 Brussels time
2. Full validation results attached to email

---

## Email Alert Example

**Subject:** `⚠️ GTM Health Alert (17/12/2026 14:30 CET) - 2 issue(s)`

```
GTM Health Check Alert

Time: 17/12/2026 14:30 CET
Issues Found: 2/57

Unhealthy Endpoints:
- ABAC: https://metrics.abacaircompressors.com/healthy
- Airnet: https://metrics.airnet-system.com/healthy

The dashboard is available at:
https://acsteven21.github.io/GTM-checks/
```

---

## Troubleshooting Quick Links

- **Dashboard not loading?** → Check Actions tab for workflow errors
- **No email on failure?** → Verify SMTP_USER and SMTP_PASSWORD in Secrets
- **GitHub Pages not working?** → Go to Settings > Pages, ensure gh-pages branch is set
- **Full help** → See `SETUP-GUIDE.md` or `DASHBOARD-README.md`

---

## What Happens Automatically

```
Every hour:
  ✓ GitHub Actions runs check_gtm_quick.py
  ✓ Checks all /healthy endpoints (~40 seconds)
  ✓ Saves results to status.json
  ✓ Commits to gh-pages branch
  ✓ Dashboard updates (you see it in 30-60 seconds)
  ✓ If issues found → email alert sent

Every weekday at 07:00 Brussels time:
  ✓ GitHub Actions runs check_gtm.py
  ✓ Full GTM validation (domain, container ID)
  ✓ Comprehensive email report
  ✓ Full log attached
```

---

## Key Features

| Feature | Details |
|---------|---------|
| **Check Frequency** | Every 1 hour (adjustable) |
| **Dashboard Refresh** | Every 30 seconds |
| **Alert Type** | Email (only on errors) |
| **Dashboard URL** | `https://<username>.github.io/GTM-checks/` |
| **Historical Data** | Last run timestamp shown |
| **Uptime Visibility** | 24/7 real-time status |
| **Daily Report** | Weekdays 07:00 (unchanged) |

---

## Next: Customize (Optional)

**Change check interval:**
- Edit `.github/workflows/gtm-quick-check.yml`
- Change cron from `0 * * * *` (hourly) to desired interval
- Push changes

**Add or pause brands:**
- Edit `websites.csv`
- Change status to `live`, `paused`, or other value
- Push changes (takes effect on next check)

**More configuration:**
- See `DASHBOARD-README.md` for advanced options

---

## Support Docs

- **Quick Setup** → This file
- **Detailed Setup** → `SETUP-GUIDE.md`
- **Full Documentation** → `DASHBOARD-README.md`
- **GitHub Actions Logs** → Repo → Actions tab (troubleshooting)

---

**You're all set!** 🚀

Your GTM health is now monitored live 24/7 with instant alerts. Bookmark the dashboard and you'll always know if something goes wrong.

Questions? Check the docs above or look at workflow logs in the Actions tab.
