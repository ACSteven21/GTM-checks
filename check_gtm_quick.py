"""Quick hourly GTM health check - stores results for dashboard display.

Checks only the /healthy endpoints (no GTM validation). Results are stored
in JSON format for the GitHub Pages dashboard to display. Sends email alerts
only if issues are detected.

Runs every hour via GitHub Actions.
"""
import csv
import json
import os
import smtplib
import ssl
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path
from zoneinfo import ZoneInfo

import requests

SCRIPT_DIR = Path(__file__).parent
WEBSITES_CSV = SCRIPT_DIR / "websites.csv"
STATUS_JSON = SCRIPT_DIR / "status.json"
REQUEST_TIMEOUT = 15
MAX_WORKERS = 10
REPORT_TZ = ZoneInfo(os.environ.get("REPORT_TIMEZONE", "Europe/Brussels"))


def load_websites(csv_path):
    """Load only active (live) sites."""
    active = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            url = (row.get("original_url") or "").strip()
            if not url:
                continue

            site = {
                "brand": (row.get("brand") or "").strip() or url,
                "url": url,
                "status": ((row.get("status") or "live").strip() or "live").lower(),
            }
            if site["status"] == "live":
                active.append(site)
    return active


def check_endpoint(url, timeout=REQUEST_TIMEOUT):
    """Check if endpoint responds with 200 OK."""
    try:
        response = requests.get(url, timeout=timeout)
        return response.status_code == 200
    except requests.RequestException:
        return False


def run_checks(sites):
    """Check all endpoints in parallel and return results with timestamp."""
    results = {
        "timestamp": datetime.now(REPORT_TZ).isoformat(),
        "total": len(sites),
        "healthy": 0,
        "unhealthy": 0,
        "sites": [],
    }

    # Check endpoints in parallel for speed
    site_results = {}
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        future_to_site = {executor.submit(check_endpoint, site["url"]): site for site in sites}
        for future in as_completed(future_to_site):
            site = future_to_site[future]
            try:
                is_healthy = future.result()
                site_results[site["url"]] = is_healthy
            except Exception as exc:
                print(f"Error checking {site['url']}: {exc}", file=sys.stderr)
                site_results[site["url"]] = False

    # Build results in original order
    for site in sites:
        is_healthy = site_results.get(site["url"], False)
        if is_healthy:
            results["healthy"] += 1
        else:
            results["unhealthy"] += 1

        results["sites"].append({
            "brand": site["brand"],
            "url": site["url"],
            "healthy": is_healthy,
        })

    return results


def save_results(results):
    """Save results to JSON file."""
    STATUS_JSON.write_text(json.dumps(results, indent=2), encoding="utf-8")


def send_alert_email(results):
    """Send email alert only if issues found."""
    if results["unhealthy"] == 0:
        return

    smtp_host = os.environ.get("SMTP_HOST", "smtp.gmail.com")
    smtp_port = int(os.environ.get("SMTP_PORT", "587"))
    smtp_user = os.environ["SMTP_USER"]
    smtp_password = os.environ["SMTP_PASSWORD"]
    mail_from = os.environ.get("MAIL_FROM", smtp_user)
    mail_to = [addr.strip() for addr in os.environ["MAIL_TO"].split(",") if addr.strip()]

    now_str = datetime.now(REPORT_TZ).strftime("%d/%m/%Y %H:%M %Z")
    subject = f"⚠️ GTM Health Alert ({now_str}) - {results['unhealthy']} issue(s)"

    # Build issue list
    unhealthy_sites = [s for s in results["sites"] if not s["healthy"]]
    issue_list = "\n".join([f"- {s['brand']}: {s['url']}" for s in unhealthy_sites])

    body = f"""GTM Health Check Alert

Time: {now_str}
Issues Found: {results['unhealthy']}/{results['total']}

Unhealthy Endpoints:
{issue_list}

The dashboard is available at:
https://<your-username>.github.io/GTM-checks/

Check the full status page for more details.
"""

    msg = MIMEMultipart()
    msg["From"] = mail_from
    msg["To"] = ", ".join(mail_to)
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    try:
        context = ssl.create_default_context()
        with smtplib.SMTP(smtp_host, smtp_port) as server:
            server.starttls(context=context)
            server.login(smtp_user, smtp_password)
            server.sendmail(mail_from, mail_to, msg.as_string())
        print(f"Alert email sent: {subject}")
    except Exception as exc:
        print(f"Failed to send alert email: {exc}", file=sys.stderr)
        sys.exit(1)


def main():
    start_time = time.time()
    sites = load_websites(WEBSITES_CSV)
    print(f"Loaded {len(sites)} live sites from CSV")
    
    results = run_checks(sites)
    duration = time.time() - start_time

    # Print summary
    print(f"Check completed in {duration:.1f}s")
    print(f"Checked: {results['total']} sites")
    print(f"Healthy: {results['healthy']}/{results['total']}")
    if results['unhealthy'] > 0:
        print(f"⚠️  Unhealthy: {results['unhealthy']}")
        for site in results['sites']:
            if not site['healthy']:
                print(f"   - {site['brand']}: {site['url']}")

    # Save results for dashboard
    save_results(results)
    print(f"Results saved to {STATUS_JSON}")

    # Send alert if issues found
    if results["unhealthy"] > 0:
        send_alert_email(results)


if __name__ == "__main__":
    main()
