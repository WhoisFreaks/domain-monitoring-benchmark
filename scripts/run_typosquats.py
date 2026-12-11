import csv
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
URL = "https://api.whoisfreaks.com/v3.0/domain/typos"
MAX_PAGES = 30


def api_key():
    for line in (ROOT / ".env").read_text().splitlines():
        if line.startswith("WHOISFREAKS_API_KEY="):
            return line.split("=", 1)[1].strip()
    raise SystemExit("WHOISFREAKS_API_KEY missing in .env")


def get(params):
    url = URL + "?" + urllib.parse.urlencode(params)
    err = "rate_limited"
    for attempt in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "domain-monitoring-benchmark/1.0"}), timeout=150) as r:
                return r.status, json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 429:
                err = "http_429"
                time.sleep(20 * (attempt + 1))
                continue
            return e.code, {"error": e.read().decode(errors="replace")[:300]}
        except Exception as e:
            time.sleep(5)
            err = type(e).__name__
    return 0, {"error": err}


def main():
    key = api_key()
    out = ROOT / "data/test-b/whoisfreaks"
    out.mkdir(parents=True, exist_ok=True)
    for b in csv.DictReader(open(ROOT / "data/brands.csv")):
        target = out / f"{b['domain']}.json"
        if target.exists():
            continue
        pages, token = [], None
        for _ in range(MAX_PAGES):
            params = {"apiKey": key, "keyword": b["brand"]}
            if token:
                params["pageToken"] = token
            status, data = get(params)
            pages.append({"status": status, "data": data})
            token = data.get("nextPageToken") if status == 200 else None
            if not token:
                break
        if pages[0]["status"] != 200:
            print(b["brand"], "failed", pages[0])
            continue
        target.write_text(json.dumps(pages, indent=1))
        time.sleep(5)
        first = pages[0]["data"]
        print(b["brand"], pages[0]["status"], len(pages), {k: v for k, v in first.items() if not isinstance(v, (list, dict))} if isinstance(first, dict) else "")


if __name__ == "__main__":
    main()
