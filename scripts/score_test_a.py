import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from match_rule import classify

WINDOW = ("2026-12-03", "2026-12-10")
XML_BRANDS = {"t-online", "hcaptcha", "criteo", "datadoghq", "launchdarkly"}


def registry_dates():
    dates = {}
    for path in [ROOT / "data/test-a/rdap.csv", ROOT / "data/test-a/rdap-whoisxml.csv"]:
        if path.exists():
            for r in csv.DictReader(open(path)):
                if r["created"]:
                    dates[r["domain"]] = (r["created"], "rdap")
    path = ROOT / "data/test-a/whois.csv"
    if path.exists():
        for r in csv.DictReader(open(path)):
            if r["created"] and r["status"] == "registered" and r["domain"] not in dates:
                dates[r["domain"]] = (r["created"], "whois")
    return dates


def main():
    brands = {r["brand"]: r["domain"] for r in csv.DictReader(open(ROOT / "data/brands.csv"))}
    reported = defaultdict(lambda: defaultdict(set))
    for r in csv.DictReader(open(ROOT / "data/test-a/whoisfreaks/matches-7d.csv")):
        reported["whoisfreaks"][r["brand"]].add(r["domain"].lower())
    for b in XML_BRANDS:
        data = json.load(open(ROOT / f"data/test-a/whoisxml/purchase-{b}.json"))
        for x in data.get("domainsList", []):
            if x["action"] in ("added", "discovered"):
                reported["whoisxml"][b].add(x["domainName"].lower())
    dates = registry_dates()
    rows, truth = [], defaultdict(set)
    for tool, per in reported.items():
        for brand, domains in per.items():
            for d in domains:
                kind = classify(d, brand, brands[brand])
                created, source = dates.get(d, ("", "none"))
                in_window = bool(created) and WINDOW[0] <= created <= WINDOW[1]
                valid = bool(kind) and in_window
                if valid:
                    truth[brand].add(d)
                rows.append([tool, brand, d, kind or "", created, source, "yes" if in_window else ("unknown" if not created else "no"), "yes" if valid else "no"])
    with open(ROOT / "data/test-a/scored.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["tool", "brand", "domain", "match", "created", "date_source", "in_window", "valid"])
        w.writerows(sorted(rows))
    summary = []
    for tool, scope in [("whoisfreaks", set(brands)), ("whoisxml", XML_BRANDS), ("whoisfreaks_on_5", XML_BRANDS)]:
        name = tool.replace("_on_5", "")
        rep = sum(len(reported[name][b]) for b in scope)
        val = sum(len({d for d in reported[name][b] if d in truth[b]}) for b in scope)
        tru = sum(len(truth[b]) for b in scope)
        unknown = sum(1 for r in rows if r[0] == name and r[1] in scope and r[6] == "unknown" and r[3])
        summary.append([tool, len(scope), rep, val, tru, unknown, f"{val / tru:.0%}" if tru else "", f"{val / rep:.0%}" if rep else ""])
    with open(ROOT / "data/test-a/summary.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["tool", "brands", "reported", "valid", "truth_set", "rule_match_no_date", "recall", "precision"])
        w.writerows(summary)
    for s in summary:
        print(s)


if __name__ == "__main__":
    main()
