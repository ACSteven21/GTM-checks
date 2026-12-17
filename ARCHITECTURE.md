# GTM Health Check Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                   Your GTM Monitoring System                     │
└─────────────────────────────────────────────────────────────────┘

                            ┌──────────────┐
                            │   Every Hour │
                            └──────┬───────┘
                                   │
                    ┌──────────────┴──────────────┐
                    │                             │
            ┌───────▼────────┐         ┌──────────▼─────────┐
            │  GitHub Actions│         │  Your SMTP Server  │
            │ gtm-quick-check│         │   (Gmail, etc)     │
            └───────┬────────┘         └────────────────────┘
                    │                           ▲
                    │                           │
         ┌──────────▼──────────┐        ┌──────┴─────────┐
         │  Python Script      │        │  If Issues Found
         │ check_gtm_quick.py  │        │  → Send Alert
         │                     │        │  → Email to you
         │ 1. Load websites    │        └────────────────┘
         │ 2. Check endpoints  │
         │ 3. Save status.json │
         │ 4. Push to gh-pages │
         └──────────┬──────────┘
                    │
                    │ Commits to
                    │ gh-pages branch
                    │
         ┌──────────▼─────────────┐
         │   GitHub Pages         │
         │  gh-pages branch       │
         │                        │
         │ ├─ index.html          │
         │ ├─ status.json         │
         │ └─ (updated every hour)│
         └──────────┬─────────────┘
                    │
                    │ Served as
                    │ website
                    │
         ┌──────────▼─────────────────────┐
         │   Your Live Dashboard          │
         │ https://user.github.io/        │
         │   GTM-checks/                  │
         │                                │
         │ Shows:                         │
         │ - Green/Red status             │
         │ - Domain names                 │
         │ - Last check time              │
         │ - Issue count                  │
         │                                │
         │ You can visit anytime 24/7     │
         └────────────────────────────────┘

Parallel Track (Unchanged):

                    ┌──────────────────┐
                    │ Weekdays 07:00   │
                    │ Brussels Time     │
                    └──────┬───────────┘
                           │
                   ┌───────▼────────┐
                   │  GitHub Actions│
                   │  gtm-check.yml │
                   └───────┬────────┘
                           │
              ┌────────────▼────────────┐
              │   Python Script         │
              │ check_gtm.py            │
              │                         │
              │ 1. Health checks        │
              │ 2. GTM domain checks    │
              │ 3. Container ID check   │
              │                         │
              │ → Detailed Report Email │
              │ → Full Log Attached     │
              └─────────────────────────┘
```

---

## Data Flow

### Hourly Check (New)

```
                        GitHub Actions
                        (Every 1 hour)
                             │
                             ▼
                  ┌─────────────────────┐
                  │  Trigger Workflow   │
                  └──────────┬──────────┘
                             │
                             ▼
                  ┌─────────────────────┐
                  │  Checkout Code      │
                  └──────────┬──────────┘
                             │
                             ▼
                  ┌─────────────────────┐
                  │  Install Python     │
                  │  + Dependencies     │
                  └──────────┬──────────┘
                             │
                             ▼
                  ┌─────────────────────┐
                  │ Run check_gtm_quick │
                  │        .py          │
                  └──────────┬──────────┘
                             │
        ┌────────────────────┼────────────────────┐
        │                    │                    │
        ▼                    ▼                    ▼
  ┌──────────┐         ┌──────────┐       ┌────────────┐
  │   Load   │         │ Test All │       │   Save     │
  │websites. │   →     │/healthy  │   →   │status.json │
  │   csv    │         │endpoints │       │            │
  └──────────┘         └──────────┘       └────┬───────┘
                                               │
                                    ┌──────────┴──────────┐
                                    │                     │
                            If Healthy:            If Issues:
                           (all working)         (any failed)
                                    │                     │
                                    │                     ▼
                                    │            ┌──────────────────┐
                                    │            │  Compose Alert   │
                                    │            │      Email       │
                                    │            └────────┬─────────┘
                                    │                     │
                                    │                     ▼
                                    │            ┌──────────────────┐
                                    │            │  Connect to SMTP │
                                    │            │  (Gmail, etc)    │
                                    │            └────────┬─────────┘
                                    │                     │
                                    │                     ▼
                                    │            ┌──────────────────┐
                                    │            │   Send Email     │
                                    │            │  To MAIL_TO      │
                                    │            └────────┬─────────┘
                                    │                     │
                    ┌───────────────┴─────────────────────┘
                    │
                    ▼
         ┌────────────────────┐
         │  Commit to GitHub  │
         │   (gh-pages        │
         │    branch)         │
         └────────┬───────────┘
                  │
                  ▼
         ┌────────────────────┐
         │ GitHub Pages       │
         │ Publishes Website  │
         └────────┬───────────┘
                  │
                  ▼
         ┌────────────────────┐
         │  Your Dashboard    │
         │  Updates Live      │
         │  (Visible in 30s)  │
         └────────────────────┘
```

---

## Daily Check (Unchanged)

```
Weekdays 07:00 Brussels
         │
         ▼
   GitHub Actions
  gtm-check.yml
         │
         ▼
 check_gtm.py
         │
    ┌────┴────┐
    │          │
    ▼          ▼
Check      Check GTM
Metrics    Domain +
Endpoints  Container ID
    │          │
    └────┬─────┘
         │
         ▼
Validation Results
         │
         ▼
Compose Email:
- Status summary
- Issues list (if any)
- Full log
         │
         ▼
Send Email to MAIL_TO
         │
         ▼
Attach Log File
```

---

## GitHub Pages Workflow

```
                Your GitHub Repo
                       │
           ┌───────────┴───────────┐
           │                       │
        Main Branch            gh-pages Branch
       (source code)          (website files)
           │                       │
           │                       │
      ┌────▼─────────┐    ┌────────▼────────┐
      │ check_gtm_   │    │                 │
      │ quick.py     │    │ ├─ index.html   │
      │              │    │ ├─ status.json  │
      │ websites.csv │    │ └─ (served as   │
      │              │    │   website)      │
      └──────────────┘    └────────┬────────┘
                                   │
                    ┌──────────────┘
                    │
         ┌──────────▼──────────────┐
         │   GitHub Pages Service  │
         │   Hosts your website    │
         │   at:                   │
         │                         │
         │   https://              │
         │   username.github.io/   │
         │   GTM-checks/           │
         │                         │
         │   index.html is served  │
         │   status.json is loaded │
         │   by JavaScript         │
         └─────────────────────────┘
```

---

## Email Alert Flow

```
Hourly Check detects issues
        │
        ▼
Builds Email:
┌─────────────────────────────────┐
│ To: you@example.com             │
│ From: github-actions@gmail.com  │
│ Subject: ⚠️ GTM Health Alert    │
│          - 2 issue(s)           │
│                                 │
│ Body:                           │
│ Time: 17/12/2026 14:30 CET      │
│ Issues: 2/57                    │
│                                 │
│ Unhealthy Endpoints:            │
│ - ABAC: https://metrics...      │
│ - Airnet: https://metrics...    │
│                                 │
│ Dashboard:                      │
│ https://user.github.io/         │
│   GTM-checks/                   │
│                                 │
└─────────────────────────────────┘
        │
        ▼
Connects to Gmail SMTP
(using stored credentials)
        │
        ▼
Authenticates
        │
        ▼
Sends Email
        │
        ▼
You receive alert!
```

---

## Status.json Format

```json
{
  "timestamp": "2026-12-17T14:34:35.913785+01:00",
  "total": 57,
  "healthy": 2,
  "unhealthy": 55,
  "sites": [
    {
      "brand": "Atlas Copco",
      "url": "https://metrics.atlascopco.com/healthy",
      "healthy": true
    },
    {
      "brand": "ABAC",
      "url": "https://metrics.abacaircompressors.com/healthy",
      "healthy": false
    }
  ]
}
```

Dashboard JavaScript reads this file every 30 seconds
and updates the UI in real-time.

---

## Timeline Example

```
00:00  │ Hourly check #1 runs
       │ ├─ All domains healthy
       │ ├─ ✓ No email (all good)
       │ └─ Dashboard updates: 57 healthy, 0 issues
       │
01:00  │ Hourly check #2 runs
       │ ├─ 2 domains down: ABAC, Airnet
       │ ├─ ⚠️ ALERT EMAIL SENT
       │ └─ Dashboard updates: 55 healthy, 2 issues
       │    └─ Shows red cards for failed domains
       │
02:00  │ You check dashboard
       │ ├─ See red status immediately
       │ └─ Already got email alert
       │
02:15  │ Domain recovered
       │ (but check doesn't run until next hour)
       │
03:00  │ Hourly check #3 runs
       │ ├─ All domains healthy again
       │ ├─ ✓ No email (recovered)
       │ └─ Dashboard updates: 57 healthy, 0 issues
       │
...
       │
07:00  │ DAILY DETAILED CHECK (Weekday only)
       │ ├─ Full GTM validation
       │ ├─ Comprehensive report emailed
       │ └─ Full log attached
       │
...
       │
23:00  │ Hourly check #23 runs
       │
Next   │ Day starts again
Day    │ (Hourly checks continue 24/7)
```

---

## Component Summary

| Component | Purpose | Frequency | Output |
|-----------|---------|-----------|--------|
| `check_gtm_quick.py` | Fast endpoint checks | Every 1 hour | status.json |
| `index.html` | Dashboard webpage | Static | Rendered by browser |
| `status.json` | Current status (JSON) | Generated hourly | Loaded by dashboard |
| `check_gtm.py` | Detailed GTM checks | Weekdays 07:00 | Email + log file |
| GitHub Pages | Hosts dashboard | Always | Website at github.io URL |
| Email (SMTP) | Sends alerts | Only on issues | Email to MAIL_TO |

---

## Security Notes

```
┌─────────────────────────────────────────────┐
│          Security & Privacy                 │
├─────────────────────────────────────────────┤
│                                             │
│ GitHub Secrets (ENCRYPTED):                 │
│ ├─ SMTP_USER (your Gmail)                   │
│ ├─ SMTP_PASSWORD (app password)             │
│ └─ MAIL_TO (recipient email)                │
│                                             │
│ Public Dashboard:                           │
│ ├─ Anyone with URL can see status           │
│ ├─ Shows domain names and health only       │
│ ├─ No sensitive metrics data                │
│ └─ No API keys or credentials exposed       │
│                                             │
│ Email Alerts:                               │
│ ├─ Sent only to specified MAIL_TO address   │
│ ├─ Contains domain list and status          │
│ ├─ No sensitive data in email body          │
│ └─ Credentials never shared in email        │
│                                             │
└─────────────────────────────────────────────┘
```

---

## Summary

You now have a **24/7 automated monitoring system**:

1. **Every hour** → Fast check → Results in JSON
2. **Every 30 seconds** → Dashboard refreshes → Live status visible
3. **On issues** → Email alert sent immediately
4. **Every weekday** → Detailed check → Comprehensive report
5. **Dashboard URL** → Check anytime from anywhere

All automated, runs continuously, keeps you informed! 🚀
