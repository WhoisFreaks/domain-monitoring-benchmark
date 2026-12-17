# Method

This repository holds the data and scripts behind the WhoisFreaks blog posts "Best domain monitoring services in 2026" (Tests A and B) and "Best brand protection software in 2026" (Test C). Every number in the posts comes from the files here.

## Brands

- Source list: Tranco list 648YX, top 1,000 domains.
- Kept: domains whose first label is longer than 4 characters, is not an English dictionary word, and whose homepage returns HTTP 200 HTML on its own domain without a cross-domain redirect. That left 207 of 640 unique labels.
- Drawn: 25 brands with `random.seed(20261210)`. Script: `scripts/select_brands.py`. Result: `data/brands.csv`.

## Match rule

A domain counts as a lookalike of a brand when one of these holds. Script: `scripts/match_rule.py`, tests in `scripts/test_match_rule.py`.

- TLD swap: the first label equals the brand, on any other suffix.
- Typo or homoglyph: the first label is one edit away from the brand (insert, delete, replace, or swap two neighbours), or it reads as the brand once common look-alike characters are mapped (for example `0` to `o`, `rn` to `m`, Cyrillic `a` to Latin `a`).
- Combo: the domain contains the brand and the brand stands apart from the letters around it. For a single-word brand one side is enough (`criteo-login.com`). For a brand with punctuation such as `t-online`, both sides must be a break, so `bet-online.com` does not count.

The owner's own domain never counts.

## Test A: new lookalikes in a 7-day window

- Window: domains created from 2026-12-03 to 2026-12-10 (UTC).
- WhoisFreaks: Prospect report in WhoisFreaks Brand Protection, 7 days, "Download all domains". File: `data/test-a/whoisfreaks/matches-7d.csv`.
- WhoisXML API: Brand Alert API v2, `sinceDate=2026-12-03`, `withTypos=false`, one search term per brand, actions `added` and `discovered` kept. Run on 5 of the 25 brands: t-online, hcaptcha, criteo, datadoghq, launchdarkly. The domains it reported are in `data/test-a/whoisxml/domains.txt` and `data/test-a/scored.csv`; its raw API responses are not published (see README).
- Truth set: every domain either tool reported that passes the match rule and whose creation date, read from the registry, falls inside the window. Creation dates come from RDAP (`scripts/rdap_check.py`, IANA bootstrap). For TLDs without RDAP, port-43 WHOIS (`scripts/whois_dates.py`). DENIC (.de) WHOIS shows no creation date, so .de domains without RDAP stay "unknown" and do not count for any tool.
- Recall can only be compared on the 5 brands both tools covered. On the other 20, only WhoisFreaks contributes to the truth set.

## Test B: lookalikes that already exist

- WhoisFreaks Brand Protection (added 2026-12-15): Prospect report, All time, "Download all domains". It matches every domain in the WhoisFreaks database, not one week's new registrations, with the same exact, contains and typo matching used for customer brands. Domains marked dropped, or whose expiry date is more than 90 days in the past, are left out. For t-online and huawei the contains list stops at 10,000 names (`list_is_minimum`). File: `data/test-b/brand-protection/matches-all.csv`.
- WhoisFreaks Domain Typosquats API: v3.0, one keyword per brand, every result page fetched (100 domains a page), domains marked `isDropped` removed. Files: `data/test-b/whoisfreaks/`.
- haveibeensquatted: the web lookup tool, one domain per brand, CSV export. The exports are not published (its terms do not allow republishing site content); which domains it reported is in the `haveibeensquatted` column of `data/test-b/candidates.csv`.
- dnstwist 20250130: `dnstwist --registered --format csv --threads 48`, one domain per brand, default settings. Without the `--tld` option it does not try other extensions, so it finds no TLD swaps. Files: `data/test-b/dnstwist/`.
- Hosted subdomains removed: names under a suffix in the private section of the Public Suffix List (for example `t-online.duckdns.org` or `t-online.pages.dev`) are subdomains of a hosting service, not registered domains. They are left out for every tool (369 names). Script: `scripts/suffixes.py`, list: `data/public_suffix_list.dat`.
- Truth set: every domain any tool reported that passes the match rule and is registered. Registered means RDAP returns the domain, or, for TLDs without RDAP, the domain has NS records. Checked on 2026-12-11, and on 2026-12-15 for domains only Brand Protection reported, with `scripts/rdap_check.py`; results in `data/test-b/rdap.csv`.
- Scoring: `scripts/build_test_b.py` builds `data/test-b/candidates.csv` (one row per domain, which tools reported it, its match type); `scripts/score_test_b.py` writes `data/test-b/summary.csv`.

## Test C: lookalikes set up to be used

- Domains: every domain in the Test B truth set (registered, passes the match rule, not a hosted subdomain): 15,999. List: `data/test-c/domains.txt`.
- Checked on 2026-12-16 with `scripts/test_c_exposure.py`, resolvers 1.1.1.1 and 8.8.8.8.
- Mail servers: at least one MX record that is not the null MX (`.`). SPF: a `v=spf1` TXT record other than `v=spf1 -all`.
- Live site: the homepage over HTTPS, then HTTP, answers 2xx on the same domain (or a subdomain of it), is not parked and does not redirect elsewhere. Only the first 64 KB are read; no forms, no sign-in.
- Valid TLS: a TLS handshake on port 443 with certificate and hostname verification succeeds.
- Parked: a name server of a known parking service, or parking text on the homepage. This is a minimum.
- Redirects to the brand: the final host after redirects is the brand's own domain or a subdomain of it.
- Scoring: `scripts/score_test_c.py` writes `data/test-c/summary.csv`.

## Limits

- One 7-day window, one run per tool, 25 brands.
- In Test B, Brand Protection ran 4 days after the other tools, so domains created from 11 to 15 December (33 in the truth set) count only for it.
- WhoisXML covered 5 brands only, with its typo option off.
- The truth set is the union of what the tools found. A lookalike none of them found is not counted.
- The match rule is ours. It is published here so anyone can change it and rerun the scoring.
