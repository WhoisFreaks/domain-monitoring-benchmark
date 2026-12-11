#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
out=data/test-b/dnstwist
mkdir -p "$out"
while read -r domain; do
  [ -z "$domain" ] && continue
  .venv/bin/dnstwist --registered --format csv --threads 48 "$domain" > "$out/$domain.csv" 2> "$out/$domain.err" || echo "failed $domain" >> "$out/failed.txt"
  echo "$domain $(($(wc -l < "$out/$domain.csv") - 1))"
done < data/test-b/domains.txt
