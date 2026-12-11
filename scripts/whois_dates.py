import csv
import re
import subprocess
import sys
import time
from pathlib import Path

PATTERNS = [
    r"^\s*created:\s*(\d{4}-\d{2}-\d{2})",
    r"^\s*Registration Time:\s*(\d{4}-\d{2}-\d{2})",
    r"^\s*Creation Date:\s*(\d{4}-\d{2}-\d{2})",
    r"^\s*Registered on:\s*(\d{4}-\d{2}-\d{2})",
    r"^\s*Changed:\s*(\d{4}-\d{2}-\d{2})",
]


def created(domain):
    try:
        text = subprocess.run(["whois", domain], capture_output=True, text=True, timeout=25).stdout
    except subprocess.TimeoutExpired:
        return "timeout", ""
    if re.search(r"no entries found|not found|no match|no data found", text, re.I):
        return "not_found", ""
    for p in PATTERNS:
        m = re.search(p, text, re.I | re.M)
        if m:
            return ("registered_changed" if "Changed" in p else "registered"), m.group(1)
    return "no_date", ""


def main():
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    with out.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["domain", "status", "created", "checked_utc"])
        for domain in [l.strip() for l in src.read_text().splitlines() if l.strip()]:
            status, date = created(domain)
            w.writerow([domain, status, date, time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())])
            f.flush()
            time.sleep(1.5)


if __name__ == "__main__":
    main()
