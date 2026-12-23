# Semrush SEO & AI Traffic Examples

[![Apify Actor](https://img.shields.io/badge/Apify-Semrush%20SEO%20%26%20Traffic%20Scraper-blue)](https://apify.com/eitan02581-dev/semrush-seo-scraper)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Code examples, an n8n workflow and an open sample dataset for getting **Semrush domain SEO metrics** and **AI assistant referral traffic** (ChatGPT, Claude, Gemini, Perplexity) for any list of websites, **without a Semrush account or API key**.

Built around the Apify Actor [**Semrush SEO & Traffic Scraper**](https://apify.com/eitan02581-dev/semrush-seo-scraper).

![AI assistant referrals to 54 major websites, June to November 2026](assets/ai-referrals-trend-jun-nov-2026.png)

## What you get per domain

One JSON record per domain with:

- Authority Score, global rank, country rank, category
- Monthly visits and month-over-month change, desktop vs mobile split
- Pages per visit, average visit duration, bounce rate
- Organic and paid search traffic
- Backlinks, referring domains, Google penalty risk
- Top visitor countries, top organic keywords (position, volume, CPC, intent), competitors
- Traffic sources and next destinations
- **AI traffic** from ChatGPT, Claude, Gemini, Perplexity and other AI platforms
- About 6 months of history for visits, search traffic, backlinks, referring domains and AI traffic

## Quick start

### curl

```bash
export APIFY_TOKEN="your-apify-api-token"

curl -sS -X POST \
  "https://api.apify.com/v2/acts/eitan02581-dev~semrush-seo-scraper/run-sync-get-dataset-items?timeout=300" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"domains": ["notion.so", "figma.com", "vercel.com"], "includeHistory": true}'
```

See [`examples/curl_example.sh`](examples/curl_example.sh).

### Python

```bash
pip install apify-client
export APIFY_TOKEN="your-apify-api-token"
python examples/python_example.py notion.so figma.com vercel.com --csv seo_metrics.csv
```

Real output:

```
domain                            AS         visits    ChatGPT     Claude    Gemini  AI share
figma.com                         84    104,372,249    293,664    669,435    27,132     0.95%
vercel.com                        67     44,792,801    220,925    219,715    88,744     1.21%
notion.so                         55     17,064,164     72,152      3,828     8,583     0.51%
blogspot.com                     not_found
```

See [`examples/python_example.py`](examples/python_example.py).

### Node.js

```bash
npm install apify-client
export APIFY_TOKEN="your-apify-api-token"
node examples/node_example.js notion.so figma.com vercel.com
```

See [`examples/node_example.js`](examples/node_example.js).

### n8n + Google Sheets (no code)

Import [`n8n/n8n-semrush-workflow.json`](n8n/n8n-semrush-workflow.json) into n8n (**Workflows → Import from file**).

1. Put domains in a Google Sheet tab named `Domains` (header `domain`). See [`n8n/sample_domains.csv`](n8n/sample_domains.csv).
2. Create an empty tab named `SEO Metrics`.
3. On the HTTP Request node, add a **Header Auth** credential: Name `Authorization`, Value `Bearer <YOUR_APIFY_TOKEN>`.
4. Paste your spreadsheet ID into both Google Sheets nodes and connect Google Sheets.
5. Click **Test workflow**. Results are written to `SEO Metrics`, updated by `domain` on re-runs. A monthly schedule trigger is included.

### MCP / AI agents

Use the hosted Apify MCP server with this Actor pinned as a tool:

```
https://mcp.apify.com?tools=eitan02581-dev/semrush-seo-scraper
```

Claude Desktop / Cursor config:

```json
{
  "mcpServers": {
    "semrush-seo": {
      "url": "https://mcp.apify.com?tools=eitan02581-dev/semrush-seo-scraper"
    }
  }
}
```

Then ask: *"Compare Authority Score, monthly visits and ChatGPT vs Claude referral traffic for notion.so, coda.io and airtable.com."*

## Sample dataset: AI referral traffic for 59 major websites

Collected on 23 December 2026 (Semrush data month: November 2026). 56 of 59 domains returned data.

- [`data/ai_traffic_59_domains.csv`](data/ai_traffic_59_domains.csv): flat table with visits, ChatGPT / Claude / Gemini / Perplexity referrals, AI share of visits, and June vs November values.
- [`data/sample_59_domains_full.json`](data/sample_59_domains_full.json): full Actor output for every domain.

![Largest share of visits from AI assistants](assets/ai-share-of-visits-top15.png)

Highlights from the sample (third-party domains, excluding openai.com and anthropic.com):

- Estimated ChatGPT referrals fell **22.6%** from June to November 2026, while Claude referrals rose **75.5%**.
- Developer and SaaS sites get about **0.57%** of visits from AI assistants, vs about **0.04%** for social platforms.
- Figma, Slack, HubSpot, Mailchimp and Semrush receive more referrals from Claude than from ChatGPT.

All figures are Semrush estimates, not site analytics. Full write-up: [How to track ChatGPT, Claude & Perplexity referral traffic for any competitor domain](ARTICLE.md).

## Input reference

| Field | Type | Default | Description |
| --- | --- | --- | --- |
| `domains` | array of strings | required | Domains or URLs. `www.` and paths are stripped, duplicates removed. |
| `includeHistory` | boolean | `true` | Add ~6 months of monthly history. |
| `includeCompetitorDetails` | boolean | `false` | Add detailed competitor metrics (one extra request per domain). |
| `includeNotFound` | boolean | `true` | Include rows for domains without data. |
| `maxConcurrency` | integer | `5` | Parallel requests (1–20). |

## Pricing

Pay per result on Apify: **$0.005 per domain with data** ($5 / 1,000 domains), plus a small per-run start fee. Domains without data are not charged. Apify's free plan includes monthly usage credit you can use to try it.

## FAQ

**Do I need a Semrush subscription?** No. The Actor reads Semrush's public website overview pages.

**Is this a full Semrush API replacement?** It returns the public overview data: headline metrics, top countries, top keywords and top competitors. Full keyword and backlink lists require a Semrush account.

**Why is my subdomain "not_found"?** Semrush publishes data per registrable domain. Use `wikipedia.org` instead of `en.wikipedia.org`.

**Is this affiliated with Semrush?** No. It is an independent tool, not affiliated with or endorsed by Semrush.

## License

Example code and dataset packaging: MIT. Data originates from Semrush's public pages and is provided for analysis; use it in line with applicable terms and laws.
