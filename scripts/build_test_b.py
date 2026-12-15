import csv
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from match_rule import classify

csv.field_size_limit(10**8)


def brands():
    return list(csv.DictReader(open(ROOT / "data/brands.csv")))


def dnstwist(domain):
    path = ROOT / f"data/test-b/dnstwist/{domain}.csv"
    rows = list(csv.DictReader(open(path))) if path.exists() else []
    return {r["domain"].lower() for r in rows if not r["fuzzer"].startswith("*")}


def hibs(domain):
    path = ROOT / f"data/test-b/haveibeensquatted/{domain}.csv"
    rows = list(csv.DictReader(open(path))) if path.exists() else []
    return {r["domain"].lower() for r in rows}


def whoisfreaks(domain):
    import json
    path = ROOT / f"data/test-b/whoisfreaks/{domain}.json"
    if not path.exists():
        return set()
    found = set()
    for page in json.load(open(path)):
        for d in page["data"].get("domains", []) if page["status"] == 200 else []:
            if not d.get("isDropped"):
                found.add(d["domainName"].lower())
    return found


def brand_protection(domain):
    path = ROOT / "data/test-b/brand-protection/matches-all.csv"
    if not path.exists():
        return set()
    return {r["domain"].lower() for r in csv.DictReader(open(path)) if r["prospect"] == domain}


def main():
    out = ROOT / "data/test-b/candidates.csv"
    tools = {"brand_protection": brand_protection, "whoisfreaks": whoisfreaks, "dnstwist": dnstwist, "haveibeensquatted": hibs}
    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["prospect", "brand", "domain", "match"] + list(tools))
        totals = defaultdict(lambda: [0, 0])
        for b in brands():
            found = {name: fn(b["domain"]) for name, fn in tools.items()}
            for domain in sorted(set().union(*found.values())):
                kind = classify(domain, b["brand"], b["domain"])
                for name in tools:
                    if domain in found[name]:
                        totals[name][0] += 1
                        totals[name][1] += kind is not None
                if kind:
                    w.writerow([b["domain"], b["brand"], domain, kind] + ["yes" if domain in found[n] else "no" for n in tools])
    for name, (raw, ok) in totals.items():
        print(name, "raw", raw, "pass rule", ok)


if __name__ == "__main__":
    main()
