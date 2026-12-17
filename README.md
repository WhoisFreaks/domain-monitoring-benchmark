# Lookalike Domain Benchmark

An open, rerunnable test of lookalike domain monitoring: which services report the lookalike domains of a brand, both the new ones registered this week and the ones that already exist.

**Who runs it:** WhoisFreaks, which is also one of the services tested. The brand list, the match rule, the scripts and the scored domain lists are public so anyone can check the setup, change the rule and rerun it.

It is the data behind the WhoisFreaks blog posts "Best Domain Monitoring Services in 2026" (Tests A and B) and "Best Brand Protection Software in 2026" (Test C). The full method is in [METHOD.md](METHOD.md).

## Two tests

| Test | Question | Window | Tools |
|---|---|---|---|
| A: new lookalikes | Which services report the lookalikes registered in one week? | Created 3 to 10 December 2026 | WhoisFreaks Brand Protection (25 brands), WhoisXML API Brand Alert (5 brands) |
| C: lookalikes set up to be used | Of the registered lookalikes from Test B, how many have mail servers, a live site, a trusted certificate, or point to the brand? | Checked 16 December 2026 | Public DNS and HTTP, no vendor tools |
| B: existing lookalikes | Which tools find the lookalikes that are already registered, however old? | Checked 11 December 2026, Brand Protection added 15 December | WhoisFreaks Brand Protection, WhoisFreaks Domain Typosquats API, haveibeensquatted, dnstwist (25 brands each) |

The 25 brands were drawn with a fixed seed from the top 1,000 of Tranco list 648YX (`data/brands.csv`). A reported domain counts only when it passes the match rule (TLD swap, typo or homoglyph, or combo; see METHOD.md) and the registry confirms it: the creation date for Test A, registration for Test B.

## Results

### Test A: new lookalikes, 3 to 10 December 2026

| Tool | Brands | Reported | Valid | Truth set | Found | Precision |
|---|---|---|---|---|---|---|
| WhoisFreaks Brand Protection | 25 | 258 | 107 | 107 | 100% | 41% |
| WhoisXML API Brand Alert | 5 | 175 | 3 | 5 | 60% | 2% |
| WhoisFreaks Brand Protection, same 5 brands | 5 | 153 | 5 | 5 | 100% | 3% |

- On 20 of the 25 brands only WhoisFreaks ran, so the truth set there is what it found. The comparison is the last two rows.
- Of the reported rows that did not count, 148 of WhoisFreaks' 151 and 170 of WhoisXML API's 172 were t-online names that contain the letters but fail the match rule (for example `1xbet-online.net`). Two WhoisXML API domains were created on 2 December, before the window.
- The 107 valid domains by type: 83 combo, 20 typo or homoglyph, 4 TLD swap.

Files: `data/test-a/summary.csv`, `data/test-a/scored.csv`.

### Test B: existing lookalikes, 11 and 15 December 2026

Truth set: 15,999 registered lookalikes (3,968 typo or homoglyph, 2,593 TLD swap, 9,438 combo), out of 20,598 candidates. 369 hosted subdomains were left out.

| Tool | Reported, rule match | Found | Share | Only this tool | Typo or homoglyph | TLD swap | Combo |
|---|---|---|---|---|---|---|---|
| WhoisFreaks Brand Protection | 16,179 | 14,420 | 90% | 9,533 | 2,899 | 2,276 | 9,245 |
| WhoisFreaks Domain Typosquats API | 7,841 | 4,726 | 30% | 855 | 2,317 | 2,403 | 6 |
| haveibeensquatted | 4,502 | 4,417 | 28% | 406 | 957 | 2,334 | 1,126 |
| dnstwist 20250130 | 991 | 983 | 6% | 20 | 979 | 0 | 4 |

- 473 domains were found by all four tools.
- Brand Protection was added on 15 December. The first run (11 December, three tools) had a truth set of 6,466; Brand Protection found 4,887 (76%) of those, the Typosquats API 4,726 (73%). The other tools' counts did not change; their shares fell because the truth set grew, mostly with combos only Brand Protection reported.
- Brand Protection ran 4 days later, so 33 of its domains, created 11 to 15 December, could not have been found by the others. For t-online and huawei its contains list stops at 10,000 names (`list_is_minimum` in its file), so those counts are a minimum.

Files: `data/test-b/summary.csv`, `data/test-b/candidates.csv`, `data/test-b/rdap.csv`.

### Test C: lookalikes set up to be used, 16 December 2026

The 15,999 registered lookalikes of Test B, checked in public DNS and over HTTP.

| Match type | Domains | Mail servers | Own live site | Valid TLS | Redirects to the brand | Parked (at least) |
|---|---|---|---|---|---|---|
| Typo or homoglyph | 3,968 | 39% | 37% | 50% | 3% | 13% |
| Combo | 9,438 | 23% | 29% | 40% | 6% | 3% |
| TLD swap | 2,593 | 23% | 24% | 48% | 34% | 7% |
| All | 15,999 | 27% | 30% | 44% | 10% | 6% |

Files: `data/test-c/exposure.csv` (one row per domain), `data/test-c/summary.csv`.

## What is published

- `data/brands.csv`: the 25 brands, with the Tranco list (`data/tranco-648YX-top1000.csv`) and the homepage check used to draw them.
- Test A: `data/test-a/whoisfreaks/matches-7d.csv` (every domain WhoisFreaks reported), `data/test-a/whoisxml/domains.txt` (every domain WhoisXML API reported), creation dates from RDAP and WHOIS (`rdap.csv`, `rdap-whoisxml.csv`, `whois.csv`), and the scored list `scored.csv`.
- Test B: every domain WhoisFreaks Brand Protection reported (`data/test-b/brand-protection/matches-all.csv`), the raw WhoisFreaks API responses and dnstwist output, `candidates.csv` (every candidate domain, which tools reported it and its match type), and the registration check `rdap.csv`.

**Not published:** the raw WhoisXML API responses and the haveibeensquatted CSV exports. Vendor terms do not allow republishing their data, so only the domain names each tool reported and our own checks of them are here. To rebuild those files, rerun the tools with your own accounts.

## Rerun it

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

Put your own keys in a `.env` file (git-ignored):

```
WHOISFREAKS_API_KEY=...
WHOISXML_API_KEY=...
```

Then, from the repository root:

| Step | Command |
|---|---|
| Match rule tests | `.venv/bin/python scripts/test_match_rule.py` |
| Test A, WhoisXML API | `.venv/bin/python scripts/run_whoisxml.py preview 2026-12-03`, then `... purchase 2026-12-03` |
| Test A, creation dates | `.venv/bin/python scripts/rdap_check.py data/test-a/whoisfreaks/domains.txt data/test-a/rdap.csv`, the same for `data/test-a/whoisxml/domains.txt` into `rdap-whoisxml.csv`, then `scripts/whois_dates.py data/test-a/whois-todo.txt data/test-a/whois.csv` for TLDs without RDAP |
| Test A, score | `.venv/bin/python scripts/score_test_a.py` |
| Test B, WhoisFreaks | `.venv/bin/python scripts/run_typosquats.py` |
| Test B, dnstwist | `scripts/run_dnstwist.sh` |
| Test B, candidates | `.venv/bin/python scripts/build_test_b.py` |
| Test B, registration | `.venv/bin/python scripts/rdap_check.py data/test-b/candidates.txt data/test-b/rdap.csv` |
| Test B, score | `.venv/bin/python scripts/score_test_b.py` |
| Test C, checks | `.venv/bin/python scripts/test_c_exposure.py 64` (resumable) |
| Test C, score | `.venv/bin/python scripts/score_test_c.py` |

The WhoisFreaks Brand Protection lists come from its Prospect report, "Download all domains" (7 days for Test A, All time for Test B), and haveibeensquatted from its web lookup export; neither has a script here. Without those files, `score_test_b.py` still runs on the published `candidates.csv`.

## Limits

- One 7-day window and one run per tool, on 25 brands.
- WhoisXML API ran on 5 brands with its typo option off.
- The truth set is the union of what the tools found; a lookalike none of them found is not counted.
- The match rule is ours. Change it in `scripts/match_rule.py` and rerun the scoring to see how the numbers move.

## License

Code and our own data: MIT, see [LICENSE](LICENSE). `data/public_suffix_list.dat` is the Public Suffix List (Mozilla Public License 2.0). The Tranco list is from [tranco-list.eu](https://tranco-list.eu), list ID 648YX.
