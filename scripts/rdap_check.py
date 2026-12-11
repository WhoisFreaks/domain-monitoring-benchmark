import csv
import json
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

BOOTSTRAP = "https://data.iana.org/rdap/dns.json"
UA = "domain-monitoring-benchmark/1.0"


def fetch(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/rdap+json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.load(resp)


def load_bootstrap(cache):
    if cache.exists():
        return json.loads(cache.read_text())
    data = fetch(BOOTSTRAP)
    cache.write_text(json.dumps(data))
    return data


def servers_for(domain, bootstrap):
    labels = domain.split(".")
    for i in range(1, len(labels)):
        suffix = ".".join(labels[i:])
        for tlds, urls in bootstrap["services"]:
            if suffix in tlds:
                return urls
    return []


def lookup(domain, bootstrap):
    urls = servers_for(domain, bootstrap)
    if not urls:
        return domain, "no_rdap", "", ""
    for attempt in range(3):
        try:
            base = urls[0].rstrip("/")
            data = fetch(f"{base}/domain/{domain}")
            created = ""
            for event in data.get("events", []):
                if event.get("eventAction") == "registration":
                    created = event.get("eventDate", "")[:10]
            return domain, "registered", created, base
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return domain, "not_found", "", urls[0]
            if e.code == 429:
                time.sleep(5 * (attempt + 1))
                continue
            return domain, f"http_{e.code}", "", urls[0]
        except Exception as e:
            time.sleep(2)
            last = type(e).__name__
    return domain, f"error_{last if 'last' in dir() else 'retry'}", "", urls[0]


def dns_fallback(domain):
    try:
        import dns.resolver
        dns.resolver.resolve(domain, "NS", lifetime=8)
        return "registered_dns"
    except Exception as e:
        name = type(e).__name__
        return "not_found_dns" if name == "NXDOMAIN" else f"dns_{name}"


def check(domain, bootstrap):
    domain, status, created, server = lookup(domain, bootstrap)
    if status not in ("registered", "not_found"):
        status = dns_fallback(domain) + "|" + status
    return domain, status, created, server


def main():
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    domains = sorted({line.strip().lower() for line in src.read_text().splitlines() if line.strip()})
    done = set()
    if out.exists():
        with out.open() as f:
            done = {row["domain"] for row in csv.DictReader(f)}
    todo = [d for d in domains if d not in done]
    bootstrap = load_bootstrap(out.parent / "iana-rdap-bootstrap.json")
    new = not out.exists()
    with out.open("a", newline="") as f:
        writer = csv.writer(f)
        if new:
            writer.writerow(["domain", "status", "created", "rdap_server", "checked_utc"])
        with ThreadPoolExecutor(max_workers=8) as pool:
            for domain, status, created, server in pool.map(lambda d: check(d, bootstrap), todo):
                writer.writerow([domain, status, created, server, time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())])
                f.flush()
    print(f"checked {len(todo)}, total {len(domains)}")


if __name__ == "__main__":
    main()
