"""Weekday GTM/metrics health check.

Checks each site's /healthy endpoint, verifies the GTM container script
domain matches the site's own metrics.* domain (first-party serving), and
confirms a GTM container ID is present. Emails a summary report and
attaches the full log.

Runs unattended in GitHub Actions - all secrets come from environment
variables, no interactive input. Email is sent via the SendGrid API since
corporate M365 mailboxes commonly block SMTP AUTH.
"""
import base64
import csv
import os
import re
import sys
import time
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

import requests

SCRIPT_DIR = Path(__file__).parent
WEBSITES_CSV = SCRIPT_DIR / "websites.csv"
FULL_LOG_PATH = SCRIPT_DIR / "gtm_check_full_log.txt"
REQUEST_TIMEOUT = 10


def load_websites(csv_path):
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return [row["original_url"].strip() for row in reader if row.get("original_url", "").strip()]


def get_webpage_content(url, timeout=REQUEST_TIMEOUT):
    try:
        response = requests.get(url, timeout=timeout)
        if response.status_code == 200:
            return response.text
        return None
    except requests.RequestException:
        return None


def find_domains_before_gtmjs(html_content):
    return re.findall(r"//(.*?)/gtm\.js", html_content)


def get_base_domain(url):
    parsed_url = urlparse(url)
    domain_parts = parsed_url.netloc.split(".")
    return ".".join(domain_parts[-2:]) if len(domain_parts) > 2 else parsed_url.netloc


def find_gtm_container_ids(content):
    return sorted(set(re.findall(r"GTM-[A-Z0-9]+", content)))


def run_checks(original_websites):
    transformed_websites = [
        url.replace("https://metrics.", "https://www.").replace("http://metrics.", "http://www.").replace("/healthy", "")
        for url in original_websites
    ]

    full_log = []
    errors = []

    # 1. Metrics domain health check
    full_log.append("=== Metrics domain health check ===")
    healthy_count = 0
    for original_url in original_websites:
        content = get_webpage_content(original_url)
        if content:
            healthy_count += 1
            full_log.append(f"OK   {original_url}")
        else:
            full_log.append(f"FAIL {original_url}")
            errors.append(f"Metrics endpoint unreachable: {original_url}")
    full_log.append(f"-- {healthy_count}/{len(original_websites)} metrics endpoints healthy --\n")

    # 2. GTM container domain check
    full_log.append("=== GTM container domain check ===")
    for website_url in transformed_websites:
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
            if domain == "www.googletagmanager.com" or domain.endswith(base_domain):
                full_log.append(f"  OK   {domain}")
            else:
                full_log.append(f"  FAIL {domain} (expected to end with {base_domain})")
                errors.append(f"Unexpected GTM script domain on {website_url}: {domain}")
    full_log.append("")

    # 3. GTM container ID check
    full_log.append("=== GTM container ID check ===")
    for website_url in transformed_websites:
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

    return full_log, errors


def build_email(full_log, errors, duration):
    now_str = datetime.now().strftime("%d/%m/%Y %H:%M")
    status = "issues found" if errors else "all clear"
    subject = f"GTM health check ({now_str}) - {status}"

    if errors:
        body_lines = [f"GTM health check ran {now_str} in {duration:.1f}s.", "", f"{len(errors)} issue(s) found:", ""]
        body_lines.extend(f"- {e}" for e in errors)
    else:
        body_lines = [f"GTM health check ran {now_str} in {duration:.1f}s.", "", "No issues found. All sites healthy."]

    body_lines.append("")
    body_lines.append("Full log is attached.")
    return subject, "\n".join(body_lines)


def send_email(subject, body, attachment_path):
    api_key = os.environ["SENDGRID_API_KEY"]
    mail_from = os.environ["MAIL_FROM"]
    mail_to = [addr.strip() for addr in os.environ["MAIL_TO"].split(",") if addr.strip()]

    payload = {
        "personalizations": [{"to": [{"email": addr} for addr in mail_to]}],
        "from": {"email": mail_from},
        "subject": subject,
        "content": [{"type": "text/plain", "value": body}],
    }

    if attachment_path.exists():
        encoded = base64.b64encode(attachment_path.read_bytes()).decode("ascii")
        payload["attachments"] = [
            {
                "content": encoded,
                "filename": attachment_path.name,
                "type": "text/plain",
                "disposition": "attachment",
            }
        ]

    response = requests.post(
        "https://api.sendgrid.com/v3/mail/send",
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json=payload,
        timeout=REQUEST_TIMEOUT,
    )
    if response.status_code >= 300:
        raise RuntimeError(f"SendGrid error {response.status_code}: {response.text}")


def main():
    start_time = time.time()
    original_websites = load_websites(WEBSITES_CSV)
    full_log, errors = run_checks(original_websites)
    duration = time.time() - start_time

    FULL_LOG_PATH.write_text("\n".join(full_log), encoding="utf-8")

    subject, body = build_email(full_log, errors, duration)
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
