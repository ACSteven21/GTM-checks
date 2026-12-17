# 🚀 Deployment Checklist

Use this checklist to ensure everything is set up correctly.

## Pre-Deployment

- [ ] Read `README-DASHBOARD.md` (quick overview)
- [ ] Read `SETUP-GUIDE.md` (detailed setup)
- [ ] All new files are present:
  - [ ] `check_gtm_quick.py`
  - [ ] `index.html`
  - [ ] `.github/workflows/gtm-quick-check.yml`
  - [ ] `status.json` (should exist after first run)
  - [ ] `SETUP-GUIDE.md`
  - [ ] `DASHBOARD-README.md`
  - [ ] `ARCHITECTURE.md`
  - [ ] This file (`DEPLOYMENT-CHECKLIST.md`)

- [ ] `requirements.txt` updated:
  - [ ] Contains `tzdata>=2024.1`

- [ ] Environment secrets already configured:
  - [ ] `SMTP_USER` (your Gmail address)
  - [ ] `SMTP_PASSWORD` (16-character App Password)
  - [ ] `MAIL_TO` (your email address)

---

## GitHub Setup

- [ ] GitHub Pages is enabled:
  1. Go to Repo Settings → Pages
  2. Source: Deploy from a branch
  3. Branch: gh-pages
  4. Folder: / (root)
  5. Save

- [ ] `gh-pages` branch exists (will be created automatically on first run)

- [ ] GitHub Actions is enabled in the repo

---

## Code Setup

- [ ] Latest changes committed:
  ```bash
  git add .
  git commit -m "Add live dashboard and hourly GTM checks"
  git push
  ```

- [ ] All files pushed to `main` branch

---

## First Test Run

### Part 1: Manual Trigger

- [ ] Go to GitHub repo → **Actions** tab
- [ ] Click **"GTM quick health check (hourly)"** workflow
- [ ] Click **"Run workflow"** dropdown
- [ ] Click **"Run workflow"** button (blue)
- [ ] Wait for it to complete (~2 minutes)
  - [ ] Shows ✅ if successful
  - [ ] Shows ❌ if failed

### Part 2: Verify Results

- [ ] Check GitHub Actions logs:
  - [ ] Script ran without errors
  - [ ] `status.json` created
  - [ ] Files committed to `gh-pages` branch

- [ ] Verify `status.json` file:
  - [ ] Go to Repo → gh-pages branch
  - [ ] Should see `status.json` with timestamp
  - [ ] Should have entries for all domains

- [ ] Verify `index.html` on gh-pages:
  - [ ] Go to Repo → gh-pages branch
  - [ ] Should see `index.html` file

### Part 3: Dashboard Access

- [ ] Go to your dashboard URL:
  ```
  https://<your-username>.github.io/GTM-checks/
  ```
  
  Example if username is `ACSteven21`:
  ```
  https://acsteven21.github.io/GTM-checks/
  ```

- [ ] Dashboard loads successfully

- [ ] Dashboard shows:
  - [ ] Header with "GTM Health Check Dashboard"
  - [ ] Summary stats (Total, Healthy, Issues)
  - [ ] List of domain cards
  - [ ] Status indicator (green ✓ or red ✗) for each domain
  - [ ] Last checked timestamp
  - [ ] "Dashboard refreshes every 30 seconds" message

- [ ] Dashboard auto-refreshes (wait 30 seconds, should see it refresh)

### Part 4: Verify Email Alerts

**If status has issues found:**
- [ ] Check your email (MAIL_TO address)
- [ ] Should receive alert email:
  - [ ] Subject starts with ⚠️ GTM Health Alert
  - [ ] Shows issue count
  - [ ] Lists unhealthy domains
  - [ ] Includes dashboard link
  - [ ] Sent from SMTP_USER Gmail address

**If status is all healthy:**
- [ ] No email sent (expected - only alerts on errors!)
- [ ] Verify this by running the script again on a healthy run

### Part 5: Automated Schedule Test

- [ ] Wait for next scheduled hour
  - [ ] Check GitHub Actions > "GTM quick health check"
  - [ ] Verify workflow ran automatically
  - [ ] Check dashboard update (might take 1-2 minutes)

---

## Troubleshooting During Setup

### Dashboard Shows "Loading health check data..."

- [ ] Wait 2-3 minutes (first run takes time)
- [ ] Refresh page (Ctrl+R or Cmd+R)
- [ ] Check GitHub Actions logs for errors
- [ ] Verify `status.json` exists in gh-pages branch

**Fix if needed:**
1. Check Actions tab for workflow errors
2. If error, click workflow run → see detailed logs
3. Common issues: missing secrets, tzdata not installed

### No Email Alert Received

- [ ] Check SMTP_USER is correct (Gmail address)
- [ ] Check SMTP_PASSWORD is 16-character app password (not regular password)
- [ ] Check MAIL_TO is correct email address
- [ ] Verify Gmail account has 2-Step Verification enabled
- [ ] Check GitHub Actions logs for error messages

**Fix:**
1. Go to GitHub Actions run logs
2. Look for "Failed to send alert email" error
3. See SETUP-GUIDE.md troubleshooting section

### Workflow Won't Run

- [ ] Check GitHub Actions is enabled (Repo Settings)
- [ ] Check `.github/workflows/gtm-quick-check.yml` syntax
- [ ] Make sure file is in correct location: `.github/workflows/gtm-quick-check.yml`
- [ ] Try manual trigger first (Actions tab → Run workflow)

---

## Post-Deployment

### Bookmarks & Access

- [ ] Bookmark your dashboard URL:
  ```
  https://<your-username>.github.io/GTM-checks/
  ```

- [ ] Add to any shared status pages (if applicable)

- [ ] Share dashboard URL with team members (it's public)

### Configuration (Optional)

- [ ] Edit `websites.csv` to add/remove brands as needed
- [ ] Adjust hourly check interval if needed (see SETUP-GUIDE.md)
- [ ] Update MAIL_TO if adding more recipients

### Documentation

- [ ] Team knows about new dashboard
- [ ] Team knows about email alerts
- [ ] Team has bookmark to dashboard URL
- [ ] Link to `SETUP-GUIDE.md` for new team members

---

## Ongoing Monitoring

### Daily Routine

- [ ] Check dashboard when you start work
- [ ] Review any alert emails received overnight
- [ ] Check full daily report at 07:00 (or in email)

### Weekly

- [ ] Review any recurring issues
- [ ] Check if any brands need to be added/removed from checks
- [ ] Update `websites.csv` if needed

### Monthly

- [ ] Review automation trends
- [ ] Check if alert frequency is appropriate
- [ ] Adjust check frequency if needed

---

## Success Indicators ✅

Your setup is complete and working if:

✅ Dashboard URL is accessible and shows real-time status
✅ Domains appear as green (✓) or red (✗) cards
✅ Last check timestamp updates every hour
✅ Email alerts are received when issues occur
✅ No email is sent when all domains are healthy
✅ Daily detailed reports still arrive weekdays at 07:00
✅ You can bookmark and check dashboard anytime 24/7

---

## Rollback (If Needed)

If you need to revert to the old system (daily check only):

1. Keep these files:
   - `check_gtm.py`
   - `.github/workflows/gtm-check.yml`
   - `websites.csv`

2. Delete these files:
   - `check_gtm_quick.py`
   - `index.html`
   - `.github/workflows/gtm-quick-check.yml`
   - Documentation files (optional)

3. Update `requirements.txt`:
   - Remove `tzdata>=2024.1` line
   - Keep `requests>=2.31.0`

4. Push changes:
   ```bash
   git add .
   git commit -m "Revert to daily GTM check only"
   git push
   ```

5. Delete gh-pages branch if desired:
   ```bash
   git push origin --delete gh-pages
   ```

---

## Support

Having issues? Check these in order:

1. **Quick Questions** → `README-DASHBOARD.md`
2. **Setup Help** → `SETUP-GUIDE.md`
3. **How it Works** → `ARCHITECTURE.md`
4. **Full Details** → `DASHBOARD-README.md`
5. **GitHub Actions Logs** → Repo → Actions tab (most helpful!)

---

## Sign-Off

After completing this checklist:

- [ ] I have verified the dashboard is working
- [ ] I have received at least one test email (if issues were present)
- [ ] I know my dashboard URL and have bookmarked it
- [ ] I understand the hourly check + daily report schedule
- [ ] I know where to find help (documentation files)

**Date Completed:** _______________

**Dashboard URL:** `https://__________________.github.io/GTM-checks/`

---

🎉 **Congratulations!** Your GTM health monitoring system is now live and monitoring 24/7!
