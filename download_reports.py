"""Download Michigan CRA monthly reports from January 2022 to present."""

import os
import time
import requests
from datetime import datetime

REPORTS_DIR = os.path.join(os.path.dirname(__file__), "cra_monthly_reports")
BASE_URL = (
    "https://www.michigan.gov/cra/-/media/Project/Websites/cra/"
    "Agency-Reports/Statistical-Reports/monthly-report/"
    "{month}-{year}-Monthly-Report.pdf"
)

MONTHS = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]

START_YEAR = 2022
START_MONTH = 1

LOG_FILE = os.path.join(os.path.dirname(__file__), "extraction_log.txt")


def get_target_months():
    """Generate (year, month_num, month_name) tuples from Jan 2022 to present."""
    now = datetime.now()
    targets = []
    for year in range(START_YEAR, now.year + 1):
        for month_num in range(1, 13):
            if year == START_YEAR and month_num < START_MONTH:
                continue
            # Don't request months in the future
            if year == now.year and month_num >= now.month:
                break
            targets.append((year, month_num, MONTHS[month_num - 1]))
    return targets


def download_report(year, month_num, month_name, session):
    """Download a single monthly report PDF. Returns (success, message)."""
    url = BASE_URL.format(month=month_name, year=year)
    filename = f"{year}.{month_num:02d} CRA Report.pdf"
    filepath = os.path.join(REPORTS_DIR, filename)

    if os.path.exists(filepath) and os.path.getsize(filepath) > 0:
        return True, f"SKIP (already exists): {filename}"

    try:
        resp = session.get(url, timeout=30)
        if resp.status_code == 200 and resp.headers.get("content-type", "").startswith("application/pdf"):
            with open(filepath, "wb") as f:
                f.write(resp.content)
            size_kb = len(resp.content) / 1024
            return True, f"OK ({size_kb:.0f} KB): {filename}"
        elif resp.status_code == 200:
            # Got a 200 but not a PDF (could be an HTML error page)
            with open(filepath, "wb") as f:
                f.write(resp.content)
            size_kb = len(resp.content) / 1024
            return True, f"OK (non-pdf content-type, {size_kb:.0f} KB): {filename}"
        else:
            return False, f"FAIL (HTTP {resp.status_code}): {filename} — {url}"
    except requests.RequestException as e:
        return False, f"ERROR: {filename} — {e}"


def main():
    os.makedirs(REPORTS_DIR, exist_ok=True)
    targets = get_target_months()
    print(f"Attempting to download {len(targets)} monthly reports (Jan 2022 – Dec 2025)...\n")

    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (research project; Michigan CRA public data)"
    })

    results = {"ok": 0, "skip": 0, "fail": 0}
    log_lines = []

    for year, month_num, month_name in targets:
        success, msg = download_report(year, month_num, month_name, session)
        print(msg)
        log_lines.append(msg)

        if success:
            if msg.startswith("SKIP"):
                results["skip"] += 1
            else:
                results["ok"] += 1
        else:
            results["fail"] += 1

        # Rate-limit: 1.5 second delay between requests
        if not msg.startswith("SKIP"):
            time.sleep(1.5)

    print(f"\nDone. Downloaded: {results['ok']}, Skipped: {results['skip']}, Failed: {results['fail']}")
    print(f"Reports saved to: {REPORTS_DIR}")

    with open(LOG_FILE, "w", encoding="utf-8") as f:
        f.write(f"Download log — {datetime.now().isoformat()}\n")
        f.write(f"Total targets: {len(targets)}\n")
        f.write(f"Downloaded: {results['ok']}, Skipped: {results['skip']}, Failed: {results['fail']}\n\n")
        for line in log_lines:
            f.write(line + "\n")


if __name__ == "__main__":
    main()
