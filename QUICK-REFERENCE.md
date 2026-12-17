# Quick Reference Card

## 🎯 What You Have

| Aspect | Details |
|--------|---------|
| **Checks** | Hourly (every 1 hour) + Daily (weekdays 07:00) |
| **Dashboard** | `https://<username>.github.io/GTM-checks/` |
| **Updates** | Every 30 seconds (auto-refresh) |
| **Alerts** | Email on issues ONLY (not every hour) |
| **Status** | Live green ✓ or red ✗ indicators |

---

## 🚀 Deploy in 3 Steps

```
1. Enable GitHub Pages
   Settings → Pages → gh-pages branch → Save

2. Push Code
   git add . && git commit -m "Add dashboard" && git push

3. First Run
   Actions → GTM quick check → Run workflow
   Wait 2 min → Visit dashboard URL
```

---

## 📁 Key Files

| File | Purpose |
|------|---------|
| `check_gtm_quick.py` | Hourly check script |
| `index.html` | Dashboard webpage |
| `.github/workflows/gtm-quick-check.yml` | Hourly workflow |
| `status.json` | Status data (auto-generated) |
| `README-DASHBOARD.md` | Quick start |
| `SETUP-GUIDE.md` | Detailed setup |

---

## ⏱️ Automation Timeline

| Time | Action | Email |
|------|--------|-------|
| Every hour | Quick check | Only if issues |
| Weekdays 07:00 | Detailed check | Always |

---

## 📧 Email Examples

### Hourly Alert (Only on issues)
```
Subject: ⚠️ GTM Health Alert - 2 issue(s)
To: you@example.com

Unhealthy Endpoints:
- ABAC: https://metrics.abacaircompressors.com/healthy
- Airnet: https://metrics.airnet-system.com/healthy

Dashboard: https://user.github.io/GTM-checks/
```

### Daily Report (Weekdays always)
```
Subject: GTM health check - all clear
To: you@example.com

[Full validation report]
[Attachment: gtm_check_full_log.txt]
```

---

## 🔧 Configuration

### Change Hourly Interval
Edit `.github/workflows/gtm-quick-check.yml` line 7:
```yaml
cron: "0 * * * *"  # Change this
```

**Examples:**
- `0 * * * *` → Every 1 hour (current)
- `0 */2 * * *` → Every 2 hours
- `0 8-17 * * 1-5` → Weekdays 8 AM-5 PM

### Add Brand
Edit `websites.csv`, add line:
```csv
Brand Name,https://metrics.brand.com/healthy,live
```

### Pause Brand
Edit `websites.csv`, change status:
```csv
Brand Name,https://metrics.brand.com/healthy,paused
```

---

## 🐛 Quick Troubleshooting

| Issue | Fix |
|-------|-----|
| Dashboard shows "Loading..." | Wait 2-3 min, refresh page |
| No email on issues | Check SMTP secrets in Settings |
| Workflow won't run | Check Actions enabled, verify file location |
| Dashboard blank | Check status.json in gh-pages branch |

---

## 📞 Help

| Need | File |
|------|------|
| Quick setup | README-DASHBOARD.md |
| Detailed help | SETUP-GUIDE.md |
| Troubleshooting | DEPLOYMENT-CHECKLIST.md |
| How it works | ARCHITECTURE.md |
| All features | DASHBOARD-README.md |

---

## ✅ Success Checklist

- [ ] GitHub Pages enabled
- [ ] Code pushed to main
- [ ] First workflow run complete
- [ ] Dashboard URL loads
- [ ] Can see domain cards with status
- [ ] Alert email received (if issues found)
- [ ] Dashboard bookmarked

---

## 📊 Dashboard Features

**Always Visible:**
- Total domains count
- Healthy domains count
- Issues count (red if any)
- Domain status cards (green ✓ or red ✗)
- Last check timestamp
- Auto-refresh indicator

**Interaction:**
- Click to sort (unhealthy first)
- Hover for details
- Refresh every 30 seconds
- Access 24/7 from anywhere

---

## 🔐 Security

✅ Credentials in GitHub Secrets (encrypted)
✅ Dashboard public (only domain names visible)
✅ Alerts to specified email only
✅ No sensitive data exposed

---

## 💡 Tips

**Bookmark the dashboard:**
```
https://<your-username>.github.io/GTM-checks/
```

**Share with team:**
- Dashboard is public
- Share the URL for team visibility
- Link to docs if they need details

**Monitor easily:**
- Check dashboard in morning
- Review alert emails during day
- Read full report at 07:00 weekdays

---

## 🎯 Remember

- **Hourly checks** = Quick `/healthy` endpoint tests
- **Email alerts** = Only when issues found (not every hour!)
- **Dashboard** = Live status visible 24/7
- **Daily report** = Full validation weekdays at 07:00
- **All automated** = Just bookmark and check!

---

**Dashboard URL:** `https://_______________.github.io/GTM-checks/`

**Ready to deploy!** 🚀 Follow SETUP-GUIDE.md for details.
