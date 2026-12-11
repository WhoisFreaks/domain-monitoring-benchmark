import csv
import random
import sys
from urllib.parse import urlparse

SEED = 20261210
COUNT = 25


def load_words(path="/usr/share/dict/american-english"):
    with open(path) as f:
        return {w.strip().lower() for w in f}


def main(tranco_csv, homepage_tsv, out_csv):
    words = load_words()
    labels = {}
    for rank, domain in csv.reader(open(tranco_csv)):
        label = domain.split(".")[0].lower()
        if label not in labels:
            labels[label] = (int(rank), domain)
    checked = {}
    for line in open(homepage_tsv):
        parts = line.rstrip("\n").split("\t")
        if len(parts) == 5:
            checked[parts[1]] = parts
    pool = []
    for label, (rank, domain) in labels.items():
        if len(label) <= 4 or label in words:
            continue
        row = checked.get(domain)
        if not row:
            continue
        _, _, code, ctype, url = row
        host = urlparse(url).hostname or ""
        if code == "200" and ctype.startswith("text/html") and (host == domain or host.endswith("." + domain)):
            pool.append((rank, domain, label))
    pool.sort()
    picks = sorted(random.Random(SEED).sample(pool, COUNT))
    with open(out_csv, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["tranco_rank", "domain", "brand"])
        w.writerows(picks)
    print(f"pool {len(pool)}, picked {len(picks)}")


if __name__ == "__main__":
    main(*sys.argv[1:4])
