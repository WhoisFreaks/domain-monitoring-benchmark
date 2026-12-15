import csv
from collections import defaultdict
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from suffixes import is_hosted_subdomain

TOOLS = ["brand_protection", "whoisfreaks", "dnstwist", "haveibeensquatted"]
REGISTERED = {"registered", "registered_dns"}


def main():
    status = {}
    for r in csv.DictReader(open(ROOT / "data/test-b/rdap.csv")):
        status[r["domain"]] = r["status"].split("|")[0]
    rows = list(csv.DictReader(open(ROOT / "data/test-b/candidates.csv")))
    hosted = [r for r in rows if is_hosted_subdomain(r["domain"])]
    hosted_set = {r["domain"] for r in hosted}
    truth = [r for r in rows if r["domain"] not in hosted_set and status.get(r["domain"]) in REGISTERED]
    unchecked = sum(1 for r in rows if r["domain"] not in status)
    by_kind = defaultdict(lambda: defaultdict(int))
    summary = []
    for tool in TOOLS:
        reported = sum(1 for r in rows if r[tool] == "yes")
        found = sum(1 for r in truth if r[tool] == "yes")
        only = sum(1 for r in truth if r[tool] == "yes" and all(r[t] == "no" for t in TOOLS if t != tool))
        for r in truth:
            if r[tool] == "yes":
                by_kind[tool][r["match"]] += 1
        hosted_count = sum(1 for r in hosted if r[tool] == "yes")
        summary.append([tool, reported, found, len(truth), f"{found / len(truth):.0%}" if truth else "", only,
                        by_kind[tool]["tld_swap"], by_kind[tool]["typo_homoglyph"], by_kind[tool]["combo"], hosted_count])
    with open(ROOT / "data/test-b/summary.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["tool", "reported_rule_match", "registered_found", "truth_set", "share_of_truth", "only_this_tool", "tld_swap", "typo_homoglyph", "combo", "hosted_subdomains"])
        w.writerows(summary)
    print("candidates", len(rows), "registered", len(truth), "hosted", len(hosted), "unchecked", unchecked)
    for s in summary:
        print(s)


if __name__ == "__main__":
    main()
