import csv
import socket
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import dns.exception
import dns.resolver

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from suffixes import is_hosted_subdomain

UA = "Mozilla/5.0 (compatible; domain-monitoring-benchmark/1.0)"
FIELDS = ["domain", "ns", "mx", "spf", "address", "tls_valid", "http_status", "final_host",
          "redirects_off_domain", "parked", "checked_utc", "error"]
PARKING_NS = ("sedoparking.com", "parkingcrew.net", "bodis.com", "above.com", "dan.com",
              "afternic.com", "hugedomains.com", "parklogic.com", "uniregistrymarket.link",
              "ztomy.com", "dsredirection.com", "namebrightdns.com", "cashparking.com",
              "parkpage.foundationapi.com", "voodoo.com", "rookdns.com", "fabulous.com")
PARKING_TEXT = ("domain is for sale", "buy this domain", "this domain may be for sale",
                "domain may be for sale", "is for sale!", "make an offer", "parked free",
                "this domain is parked", "domain parking", "sedoparking", "parkingcrew",
                "bodis", "hugedomains")

resolver = dns.resolver.Resolver(configure=False)
resolver.nameservers = ["1.1.1.1", "8.8.8.8"]
resolver.timeout = 4
resolver.lifetime = 8


def query(name, rtype):
    try:
        return [r.to_text().lower() for r in resolver.resolve(name, rtype)]
    except dns.resolver.NXDOMAIN:
        return None
    except (dns.resolver.NoAnswer, dns.resolver.NoNameservers, dns.exception.Timeout):
        return []
    except Exception:
        return []


def registrable_host(host):
    return (host or "").lower().rstrip(".").removeprefix("www.")


def tls_valid(domain):
    ctx = ssl.create_default_context()
    try:
        with socket.create_connection((domain, 443), timeout=8) as sock:
            with ctx.wrap_socket(sock, server_hostname=domain):
                return "yes"
    except ssl.SSLCertVerificationError:
        return "invalid"
    except (OSError, ssl.SSLError):
        return "no"


def fetch(domain):
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    opener = urllib.request.build_opener(urllib.request.HTTPSHandler(context=ctx))
    last = ""
    for scheme in ("https", "http"):
        req = urllib.request.Request(f"{scheme}://{domain}/", headers={"User-Agent": UA})
        try:
            with opener.open(req, timeout=10) as resp:
                body = resp.read(65536).decode("utf-8", "ignore").lower()
                return resp.status, urllib.parse.urlsplit(resp.geturl()).hostname, body, ""
        except urllib.error.HTTPError as e:
            return e.code, urllib.parse.urlsplit(e.geturl() or "").hostname or domain, "", ""
        except Exception as e:
            last = type(e).__name__
    return "", "", "", last


def check(domain):
    ns = query(domain, "NS")
    mx = query(domain, "MX") or []
    txt = query(domain, "TXT") or []
    a = (query(domain, "A") or []) + (query(domain, "AAAA") or [])
    mx_hosts = [m.split()[-1] for m in mx]
    if not mx:
        mx_state = "no"
    elif mx_hosts == ["."]:
        mx_state = "null"
    else:
        mx_state = "yes"
    spf_records = [" ".join(t.replace('"', "").split()) for t in txt if "v=spf1" in t]
    if not spf_records:
        spf = "no"
    elif all(r.strip() == "v=spf1 -all" for r in spf_records):
        spf = "deny"
    else:
        spf = "yes"
    status, final_host, body, error = ("", "", "", "") if not a else fetch(domain)
    final = registrable_host(final_host)
    off = "yes" if final and final != domain and not final.endswith("." + domain) else "no"
    parked = "no"
    if any(p in n for n in (ns or []) for p in PARKING_NS):
        parked = "ns"
    elif body and any(t in body for t in PARKING_TEXT):
        parked = "page"
    return {
        "domain": domain,
        "ns": "nxdomain" if ns is None else ("yes" if ns else "no"),
        "mx": mx_state,
        "spf": spf,
        "address": "yes" if a else "no",
        "tls_valid": tls_valid(domain) if a else "no",
        "http_status": status,
        "final_host": final,
        "redirects_off_domain": off,
        "parked": parked,
        "checked_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "error": error,
    }


def truth_set():
    registered = {r["domain"] for r in csv.DictReader(open(ROOT / "data/test-b/rdap.csv"))
                  if r["status"].split("|")[0] in ("registered", "registered_dns")}
    return sorted({r["domain"] for r in csv.DictReader(open(ROOT / "data/test-b/candidates.csv"))
                   if r["domain"] in registered and not is_hosted_subdomain(r["domain"])})


def main():
    out = ROOT / "data/test-c/exposure.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    domains = truth_set()
    (out.parent / "domains.txt").write_text("\n".join(domains) + "\n")
    done = set()
    if out.exists():
        done = {r["domain"] for r in csv.DictReader(open(out))}
    todo = [d for d in domains if d not in done]
    print(f"{len(domains)} domains, {len(done)} done, {len(todo)} to check", flush=True)
    new = not out.exists()
    with open(out, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new:
            w.writeheader()
        start = time.time()
        with ThreadPoolExecutor(max_workers=int(sys.argv[1]) if len(sys.argv) > 1 else 48) as pool:
            for i, row in enumerate(pool.map(check, todo), 1):
                w.writerow(row)
                if i % 500 == 0:
                    f.flush()
                    print(f"{i}/{len(todo)} in {time.time() - start:.0f}s", flush=True)
    print("done", flush=True)


if __name__ == "__main__":
    main()
