import csv
import json
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
URL = "https://brand-alert.whoisxmlapi.com/api/v2"


def api_key():
    for line in (ROOT / ".env").read_text().splitlines():
        if line.startswith("WHOISXML_API_KEY="):
            return line.split("=", 1)[1].strip()
    raise SystemExit("WHOISXML_API_KEY missing in .env")


def call(term, since, mode, key):
    body = json.dumps({
        "apiKey": key,
        "includeSearchTerms": [term],
        "sinceDate": since,
        "mode": mode,
        "withTypos": False,
        "punycode": True,
        "responseFormat": "json",
    }).encode()
    req = urllib.request.Request(URL, data=body, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return resp.status, json.load(resp)
    except urllib.error.HTTPError as e:
        return e.code, {"error": e.read().decode(errors="replace")[:300]}


def main():
    mode, since = sys.argv[1], sys.argv[2]
    key = api_key()
    out = ROOT / "data/test-a/whoisxml"
    out.mkdir(parents=True, exist_ok=True)
    brands = list(csv.DictReader(open(ROOT / "data/brands.csv")))
    stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    rows = []
    skip = set()
    preview = out / "preview-summary.csv"
    if mode == "purchase" and preview.exists():
        skip = {r["brand"] for r in csv.DictReader(open(preview)) if r["domains_count"] == "0"}
    for b in brands:
        if b["brand"] in skip:
            continue
        status, data = call(b["brand"], since, mode, key)
        (out / f"{mode}-{b['brand']}.json").write_text(json.dumps(data, indent=1))
        rows.append([b["domain"], b["brand"], status, data.get("domainsCount", ""), stamp])
        print(b["brand"], status, data.get("domainsCount", data.get("error", ""))[:120] if isinstance(data.get("domainsCount", data.get("error", "")), str) else data.get("domainsCount"))
        time.sleep(0.3)
    with open(out / f"{mode}-summary.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["prospect", "brand", "http_status", "domains_count", "run_utc"])
        w.writerows(rows)


if __name__ == "__main__":
    main()
