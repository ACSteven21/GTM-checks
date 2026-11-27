"""Weekday GTM/metrics health check.

Checks each site's /healthy endpoint, verifies the GTM container script
domain matches the site's own metrics.* domain (first-party serving), and
confirms a GTM container ID is present. Emails a summary report and
attaches the full log.

Runs unattended in GitHub Actions - all secrets come from environment
variables, no interactive input. Email is sent over SMTP (defaults tuned
for Gmail, since corporate M365 mailboxes commonly block SMTP AUTH).
"""
import csv
import os
import re
import smtplib
import ssl
import sys
import time
from datetime import datetime
from email.mime.application import MIMEApplication
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

import requests

SCRIPT_DIR = Path(__file__).parent
WEBSITES_CSV = SCRIPT_DIR / "websites.csv"
FULL_LOG_PATH = SCRIPT_DIR / "gtm_check_full_log.txt"
REQUEST_TIMEOUT = 10
REPORT_TZ = ZoneInfo(os.environ.get("REPORT_TIMEZONE", "Europe/Brussels"))
TARGET_LOCAL_HOUR = int(os.environ.get("TARGET_LOCAL_HOUR", "7"))


def load_websites(csv_path):
    # status other than "live" (e.g. "pending") means the brand isn't launched
    # yet, so it is skipped rather than reported as a failure.
    active, skipped = [], []
    with open(csv_path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            url = (row.get("original_url") or "").strip()
            if not url:
                continue

            site = {
                "brand": (row.get("brand") or "").strip() or url,
                "url": url,
                "status": ((row.get("status") or "live").strip() or "live").lower(),
                "gtm_checks": ((row.get("gtm_checks") or "yes").strip() or "yes").lower() not in ("no", "false", "0"),
                # semicolon-separated: comma is the CSV delimiter
                "allowed_domains": [d.strip().lower() for d in (row.get("allowed_domains") or "").split(";") if d.strip()],
                "site_url": url.replace("https://metrics.", "https://www.")
                .replace("http://metrics.", "http://www.")
                .replace("/healthy", ""),
            }
            (active if site["status"] == "live" else skipped).append(site)
    return active, skipped


def get_webpage_content(url, timeout=REQUEST_TIMEOUT):
    try:
        response = requests.get(url, timeout=timeout)
        if response.status_code == 200:
            return response.text
        return None
    except requests.RequestException:
        return None


def find_domains_before_gtmjs(html_content):
    # Character class (not ".*?") so an unrelated "//" earlier in the page can't
    # swallow everything up to the next "/gtm.js" as a bogus "domain".
    return re.findall(r'//([^/\s"\'<>]+)/gtm\.js', html_content)


def get_base_domain(url):
    parsed_url = urlparse(url)
    domain_parts = parsed_url.netloc.split(".")
    return ".".join(domain_parts[-2:]) if len(domain_parts) > 2 else parsed_url.netloc


def find_gtm_container_ids(content):
    return sorted(set(re.findall(r"GTM-[A-Z0-9]+", content)))


def run_checks(active_sites, skipped_sites):
    full_log = []
    errors = []
    gtm_sites = [s for s in active_sites if s["gtm_checks"]]
    health_only = [s for s in active_sites if not s["gtm_checks"]]

    # 1. Metrics domain health check
    full_log.append("=== Metrics domain health check ===")
    healthy_count = 0
    for site in active_sites:
        content = get_webpage_content(site["url"])
        if content:
            healthy_count += 1
            full_log.append(f"OK   {site['url']}")
        else:
            full_log.append(f"FAIL {site['url']}")
            errors.append(f"Metrics endpoint unreachable: {site['url']}")
    full_log.append(f"-- {healthy_count}/{len(active_sites)} metrics endpoints healthy --\n")

    if health_only:
        full_log.append("=== GTM checks not applicable (health check only) ===")
        full_log += [f"- {s['brand']}: {s['url']}" for s in health_only]
        full_log.append("")

    # 2. GTM container domain check
    full_log.append("=== GTM container domain check ===")
    for site in gtm_sites:
        website_url = site["site_url"]
        content = get_webpage_content(website_url)
        if not content:
            full_log.append(f"FAIL {website_url}: page unreachable")
            errors.append(f"Site unreachable for domain check: {website_url}")
            continue

        base_domain = get_base_domain(website_url)
        domains = find_domains_before_gtmjs(content)
        if not domains:
            full_log.append(f"FAIL {website_url}: no domain found before /gtm.js")
            errors.append(f"No GTM script domain found: {website_url}")
            continue

        full_log.append(f"{website_url}")
        for domain in domains:
            allowed = (
                domain == "www.googletagmanager.com"
                or domain.endswith(base_domain)
                or domain.lower() in site["allowed_domains"]
            )
            if allowed:
                full_log.append(f"  OK   {domain}")
            else:
                full_log.append(f"  FAIL {domain} (expected to end with {base_domain})")
                errors.append(f"Unexpected GTM script domain on {website_url}: {domain}")
    full_log.append("")

    # 3. GTM container ID check
    full_log.append("=== GTM container ID check ===")
    for site in gtm_sites:
        website_url = site["site_url"]
        content = get_webpage_content(website_url)
        if not content:
            full_log.append(f"FAIL {website_url}: page unreachable")
            errors.append(f"Site unreachable for container ID check: {website_url}")
            continue

        container_ids = find_gtm_container_ids(content)
        if container_ids:
            full_log.append(f"OK   {website_url}: {', '.join(container_ids)}")
        else:
            full_log.append(f"FAIL {website_url}: no GTM container ID found")
            errors.append(f"No GTM container ID found: {website_url}")
    full_log.append("")

    # Issues summary goes first in the saved log, full per-site run below it.
    if errors:
        summary = ["=== ISSUES SUMMARY ==="] + [f"- {e}" for e in errors] + [""]
    else:
        summary = ["=== ISSUES SUMMARY ===", "No issues found. All sites healthy.", ""]

    if skipped_sites:
        summary += [f"=== SKIPPED (not live) - {len(skipped_sites)} brand(s) ==="]
        summary += [f"- {s['brand']} [{s['status']}]: {s['url']}" for s in skipped_sites]
        summary += [""]

    full_log = summary + full_log

    return full_log, errors


def build_email(errors, skipped_sites, duration):
    # No URLs/domains at all in the body - mail clients (Outlook Safe Links)
    # auto-linkify and rewrap any URL-like text, even defanged (hxxp://) ones.
    now_str = datetime.now(REPORT_TZ).strftime("%d/%m/%Y %H:%M %Z")
    status = "issues found" if errors else "all clear"
    subject = f"GTM health check ({now_str}) - {status}"

    if errors:
        body_lines = [
            f"GTM health check ran {now_str} in {duration:.1f}s.",
            "",
            f"{len(errors)} issue(s) found. See the attached log (issues are listed first) for details.",
        ]
    else:
        body_lines = [f"GTM health check ran {now_str} in {duration:.1f}s.", "", "No issues found. All sites healthy."]

    if skipped_sites:
        body_lines += ["", f"{len(skipped_sites)} brand(s) skipped as not live: " + ", ".join(s["brand"] for s in skipped_sites)]

    body_lines.append("")
    body_lines.append("Full log is attached.")
    return subject, "\n".join(body_lines)


def send_email(subject, body, attachment_path):
    smtp_host = os.environ.get("SMTP_HOST", "smtp.gmail.com")
    smtp_port = int(os.environ.get("SMTP_PORT", "587"))
    smtp_user = os.environ["SMTP_USER"]
    smtp_password = os.environ["SMTP_PASSWORD"]
    mail_from = os.environ.get("MAIL_FROM", smtp_user)
    mail_to = [addr.strip() for addr in os.environ["MAIL_TO"].split(",") if addr.strip()]

    msg = MIMEMultipart()
    msg["From"] = mail_from
    msg["To"] = ", ".join(mail_to)
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    if attachment_path.exists():
        with open(attachment_path, "rb") as f:
            part = MIMEApplication(f.read(), Name=attachment_path.name)
        part["Content-Disposition"] = f'attachment; filename="{attachment_path.name}"'
        msg.attach(part)

    context = ssl.create_default_context()
    with smtplib.SMTP(smtp_host, smtp_port) as server:
        server.starttls(context=context)
        server.login(smtp_user, smtp_password)
        server.sendmail(mail_from, mail_to, msg.as_string())


def should_run_now():
    # GitHub cron is UTC-only; only allow the cron matching today's local UTC offset.
    if os.environ.get("GITHUB_EVENT_NAME") != "schedule":
        return True

    local_now = datetime.now(REPORT_TZ)
    scheduled_cron = os.environ.get("GITHUB_EVENT_SCHEDULE", "")
    utc_offset_hours = int(local_now.utcoffset().total_seconds() // 3600)
    expected_utc_hour = (TARGET_LOCAL_HOUR - utc_offset_hours) % 24
    expected_cron = f"0 {expected_utc_hour} * * 1-5"

    if scheduled_cron != expected_cron:
        print(f"Skipping: schedule {scheduled_cron!r} is not the active Brussels-time schedule ({expected_cron!r}).")
        return False
    return True


def main():
    if not should_run_now():
        return

    start_time = time.time()
    active_sites, skipped_sites = load_websites(WEBSITES_CSV)
    full_log, errors = run_checks(active_sites, skipped_sites)
    duration = time.time() - start_time

    FULL_LOG_PATH.write_text("\n".join(full_log), encoding="utf-8")

    subject, body = build_email(errors, skipped_sites, duration)
    print(subject)
    print(body)

    try:
        send_email(subject, body, FULL_LOG_PATH)
        print("Email sent.")
    except Exception as exc:
        print(f"Failed to send email: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
