#!/usr/bin/env bash
set -euo pipefail

API_BASE="${1:-http://localhost:8000}"

printf "\n[1/4] Health check on %s/health\n" "$API_BASE"
curl -fsS "$API_BASE/health" | python -m json.tool

printf "\n[2/4] Ingest a small approved-domain sample\n"
curl -fsS -X POST "$API_BASE/ingest" \
  -H 'Content-Type: application/json' \
  -d '{
    "seed_urls": ["https://www.grinnell.edu"],
    "max_pages": 5,
    "allowed_domains": ["grinnell.edu"]
  }' | python -m json.tool

printf "\n[3/4] Ask a grounded question\n"
curl -fsS -X POST "$API_BASE/chat" \
  -H 'Content-Type: application/json' \
  -d '{"question":"What programs or admissions information are on the website?"}' | python -m json.tool

printf "\n[4/4] Done. Validate that:\n"
printf " - grounded is true when relevant data is found\n"
printf " - sources are from approved domains only\n"
printf " - answer does not include unsupported claims\n\n"
