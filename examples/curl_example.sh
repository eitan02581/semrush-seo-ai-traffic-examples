#!/usr/bin/env bash
# Run the Semrush SEO & Traffic Scraper synchronously and print dataset items as JSON.
# https://apify.com/eitan02581-dev/semrush-seo-scraper
# Requires: APIFY_TOKEN environment variable.
set -euo pipefail
: "${APIFY_TOKEN:?Set APIFY_TOKEN}"
curl -sS -X POST \
  "https://api.apify.com/v2/acts/eitan02581-dev~semrush-seo-scraper/run-sync-get-dataset-items?timeout=300" \
  -H "Authorization: Bearer ${APIFY_TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{"domains": ["notion.so", "figma.com", "vercel.com"], "includeHistory": true}'
