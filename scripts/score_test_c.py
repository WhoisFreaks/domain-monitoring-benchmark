import csv
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    cand = {r["domain"]: r for r in csv.DictReader(open(ROOT / "data/test-b/candidates.csv"))}
    rows = list(csv.DictReader(open(ROOT / "data/test-c/exposure.csv")))

    def to_brand(r):
        p, f = cand[r["domain"]]["prospect"], r["final_host"]
        return bool(f) and (f == p or f.endswith("." + p))

    def live(r):
        return str(r["http_status"]).startswith("2") and r["parked"] == "no" and r["redirects_off_domain"] == "no"

    checks = {
        "mail_servers": lambda r: r["mx"] == "yes",
        "spf_allows_sending": lambda r: r["spf"] == "yes",
        "resolves": lambda r: r["address"] == "yes",
        "valid_tls": lambda r: r["tls_valid"] == "yes",
        "own_live_site": live,
        "parked": lambda r: r["parked"] != "no",
        "redirects_to_brand": to_brand,
        "redirects_elsewhere": lambda r: r["redirects_off_domain"] == "yes" and not to_brand(r),
        "mail_and_live_site": lambda r: r["mx"] == "yes" and live(r),
        "mail_not_parked_not_brand": lambda r: r["mx"] == "yes" and r["parked"] == "no" and not to_brand(r),
    }
    groups = defaultdict(list)
    for r in rows:
        groups["all"].append(r)
        groups[cand[r["domain"]]["match"]].append(r)
    with open(ROOT / "data/test-c/summary.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["match", "domains"] + [f"{k}_{u}" for k in checks for u in ("count", "share")])
        for g in ("all", "combo", "typo_homoglyph", "tld_swap"):
            rs = groups[g]
            row = [g, len(rs)]
            for fn in checks.values():
                n = sum(1 for r in rs if fn(r))
                row += [n, f"{100 * n / len(rs):.0f}%"]
            w.writerow(row)
    print(open(ROOT / "data/test-c/summary.csv").read())


if __name__ == "__main__":
    main()
