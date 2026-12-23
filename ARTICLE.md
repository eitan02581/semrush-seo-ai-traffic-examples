---
title: "How to Track ChatGPT, Claude & Perplexity Referral Traffic for Any Competitor Domain (with real data from 59 sites)"
published: false
description: "A practical guide to measuring AI assistant referral traffic per domain with Python, the Apify API and n8n, plus what 59 major websites show about ChatGPT vs Claude referrals between June and November 2026."
tags: seo, ai, webscraping, automation
cover_image:
canonical_url:
---

*Disclosure: I build and publish the Apify Actor used in this tutorial. All numbers below come from a real run of that Actor on 23 December 2026 and are included as a downloadable dataset so you can check them.*

AI assistants are now a referral channel. When ChatGPT, Claude, Gemini or Perplexity link to a website in an answer, some users click through, and those visits show up as referrals from `chatgpt.com`, `claude.ai`, `gemini.google.com` and `perplexity.ai`. If you do SEO, competitive research or growth work, you probably want to answer questions like:

- How much traffic does a competitor get from AI assistants?
- Is that traffic coming from ChatGPT, or is Claude catching up in my niche?
- Which kinds of sites benefit most from AI referrals?

This guide shows how to pull those numbers **in bulk for any list of domains**, with Python, a single HTTP call, or a no-code n8n workflow. Then it walks through what the data looks like for 59 well-known websites.

## What "AI referral traffic" means here

Semrush publishes a public overview page for most domains (`https://www.semrush.com/website/<domain>/overview/`). Among other things, it lists estimated visits referred by AI platforms, plus about six months of history per platform.

Two caveats before you use the numbers:

1. **These are estimates, not analytics.** They are modeled by Semrush, not measured in the site's own analytics. Treat them as directional and comparable across domains, not as exact counts.
2. **Semrush's "AI traffic" list includes more than assistants.** For some domains the list also contains AI tools and directories such as `muse.ai`, `jobright.ai` or `higgsfield.ai`. In this analysis I count only the four general assistants: **ChatGPT, Claude, Gemini and Perplexity**. Assistant vendors' own sites (openai.com, anthropic.com) are excluded from trend totals because much of their AI referral traffic is internal navigation.

## Option 1: One HTTP request for a whole domain list

The [Semrush SEO & Traffic Scraper](https://apify.com/eitan02581-dev/semrush-seo-scraper) Actor on Apify takes a list of domains and returns one JSON record per domain: Authority Score, visits, engagement, organic and paid traffic, backlinks, top countries, top keywords, competitors, and the AI traffic breakdown with history. It reads Semrush's public pages, so you don't need a Semrush account or API key.

The synchronous endpoint runs the Actor and returns the dataset items in the same response:

```bash
curl -sS -X POST \
  "https://api.apify.com/v2/acts/eitan02581-dev~semrush-seo-scraper/run-sync-get-dataset-items?timeout=300" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"domains": ["notion.so", "figma.com", "vercel.com"], "includeHistory": true}'
```

The AI part of each record looks like this (real output for `figma.com`, shortened):

```json
{
  "domain": "figma.com",
  "status": "ok",
  "dataMonth": "2026-11-15",
  "visits": 104372249,
  "authorityScore": 84,
  "aiTraffic": [
    { "platform": "Claude",  "platformDomain": "claude.ai",          "visits": 669435, "shareOfVisitsPercent": 0.99 },
    { "platform": "ChatGPT", "platformDomain": "chatgpt.com",        "visits": 293664, "shareOfVisitsPercent": 0.44 },
    { "platform": "l.meta.ai", "platformDomain": "l.meta.ai",        "visits": 40108,  "shareOfVisitsPercent": 0.06 },
    { "platform": "Gemini",  "platformDomain": "gemini.google.com",  "visits": 27132,  "shareOfVisitsPercent": 0.04 }
  ],
  "history": {
    "aiTraffic": [
      { "platform": "Claude", "history": [
        { "month": "2026-11-01", "visits": 669435 },
        { "month": "2026-10-01", "visits": 610666 },
        { "month": "2026-09-01", "visits": 631305 },
        { "month": "2026-08-01", "visits": 202019 },
        { "month": "2026-07-01", "visits": 198850 },
        { "month": "2026-06-01", "visits": 203582 }
      ]}
    ]
  }
}
```

Each row has a `status` field (`ok`, `not_found`, `failed`, `invalid_input`). Domains Semrush doesn't cover are not charged, and you only pay for rows with data.

## Option 2: Python

```python
from apify_client import ApifyClient

client = ApifyClient("<APIFY_TOKEN>")
domains = ["notion.so", "figma.com", "vercel.com", "github.com", "stripe.com"]

run = client.actor("eitan02581-dev/semrush-seo-scraper").call(
    run_input={"domains": domains, "includeHistory": True}
)
rows = list(client.dataset(run.defaultDatasetId).iterate_items())

ASSISTANTS = ["ChatGPT", "Claude", "Gemini", "Perplexity"]

def ai(row, platform):
    return next((a["visits"] for a in row.get("aiTraffic") or [] if a["platform"] == platform), 0)

print(f"{'domain':16} {'visits':>14} {'ChatGPT':>10} {'Claude':>10} {'Gemini':>9} {'AI share':>9}")
for r in rows:
    if r["status"] != "ok":
        print(f"{r['domain']:16} {r['status']}")
        continue
    total = sum(ai(r, p) for p in ASSISTANTS)
    share = 100 * total / r["visits"] if r.get("visits") else 0
    print(f"{r['domain']:16} {r['visits']:>14,} {ai(r,'ChatGPT'):>10,} {ai(r,'Claude'):>10,} "
          f"{ai(r,'Gemini'):>9,} {share:>8.2f}%")
```

Output from a real run:

```
domain                   visits    ChatGPT     Claude    Gemini  AI share
figma.com           104,372,249    293,664    669,435    27,132     0.95%
vercel.com           44,792,801    220,925    219,715    88,744     1.21%
notion.so            17,064,164     72,152      3,828     8,583     0.51%
```

To see the trend, read the history block:

```python
def history(row, platform):
    for h in (row.get("history") or {}).get("aiTraffic") or []:
        if h["platform"] == platform:
            return sorted(h["history"], key=lambda x: x["month"])
    return []

for r in rows:
    h = history(r, "Claude")
    if len(h) >= 2:
        first, last = h[0], h[-1]
        change = 100 * (last["visits"] - first["visits"]) / first["visits"] if first["visits"] else None
        print(r["domain"], "Claude", first["month"][:7], first["visits"], "->", last["month"][:7], last["visits"],
              f"({change:+.0f}%)" if change is not None else "")
```

A complete script that also writes a CSV is in the examples repo: [`examples/python_example.py`](https://github.com/eitan02581/semrush-seo-ai-traffic-examples).

## Option 3: No-code with n8n and Google Sheets

If your domain list lives in a spreadsheet, an n8n workflow can do the whole loop:

1. Read domains from a **Domains** tab in Google Sheets.
2. Normalize URLs to hosts, remove duplicates, and send all domains in **one** Actor run.
3. Flatten the nested results into columns: Authority Score, visits, backlinks, referring domains, ChatGPT / Claude / Gemini / Perplexity visits, AI share of visits, and 6-month change for ChatGPT and Claude referrals.
4. Write the rows to an **SEO Metrics** tab, updating existing rows by `domain` so a monthly schedule refreshes rather than duplicates.

The workflow uses the standard HTTP Request node with a Header Auth credential (`Authorization: Bearer <APIFY_TOKEN>`), so there is no community node to install. The importable JSON is here: [n8n workflow JSON](https://github.com/eitan02581/semrush-seo-ai-traffic-examples/blob/main/n8n/n8n-semrush-workflow.json).

The same pattern works in Make with the Apify app's *Run an Actor and get dataset items* module.

## What 59 major websites show (November 2026 data)

I ran the Actor on 59 domains: big platforms, developer and SaaS tools, retailers, news sites and SEO tools. 56 returned data; 3 had no public Semrush page (including `blogspot.com` and two deliberately invalid test domains). The data month is November 2026.

![AI assistant referrals to 54 major websites, June to November 2026](https://raw.githubusercontent.com/eitan02581/semrush-seo-ai-traffic-examples/main/assets/ai-referrals-trend-jun-nov-2026.png)

### Finding 1: Claude referrals grew while ChatGPT referrals fell

Across the 54 third-party domains (excluding openai.com and anthropic.com), estimated monthly referrals changed like this between June and November 2026:

| Assistant | June 2026 | November 2026 | Change | Domains up | Domains down |
| --- | ---: | ---: | ---: | ---: | ---: |
| ChatGPT | 131.0M | 101.4M | **-22.6%** | 6 | 48 |
| Claude | 41.1M | 72.2M | **+75.5%** | 35 | 15 |
| Gemini | 18.9M | 15.9M | -15.6% | 11 | 40 |
| Perplexity | 1.9M | 0.8M | -57.4% | 5 | 26 |

Both ChatGPT and Claude peaked in September and dropped in October, so part of the movement may be a change in how referrals are measured or passed. But the direction after that differs: ChatGPT stayed near its October level in November, while Claude rebounded. By November, Claude accounted for about **42%** of combined ChatGPT + Claude referrals to these third-party sites.

Some individual moves are large:

| Domain | ChatGPT Jun | ChatGPT Nov | Claude Jun | Claude Nov | Claude change |
| --- | ---: | ---: | ---: | ---: | ---: |
| apple.com | 4,634,941 | 4,429,010 | 66,843 | 2,096,128 | +3,036% |
| vercel.com | 242,419 | 220,925 | 64,699 | 219,715 | +240% |
| cloudflare.com | 409,942 | 284,514 | 67,781 | 236,034 | +248% |
| figma.com | 310,673 | 293,664 | 203,582 | 669,435 | +229% |
| slack.com | 73,030 | 145,800 | 80,818 | 209,188 | +159% |
| canva.com | 3,070,905 | 2,910,599 | 754,449 | 1,673,942 | +122% |
| github.com | 4,153,893 | 4,142,349 | 1,756,976 | 2,799,303 | +59% |
| google.com | 77,148,884 | 64,731,224 | 34,015,887 | 59,430,886 | +75% |

**How this compares with other research.** SE Ranking's study published on 22 December 2026, based on Google Analytics data from 101,574 websites, reports that AI platforms reached 1.18% of all website visits in November 2026 and that ChatGPT accounted for 95.66% of AI referrals ([SE Ranking](https://seranking.com/blog/ai-traffic-research-study/)). My sample is different: 54 large, well-known third-party domains, measured with Semrush estimates, and on these domains Claude's share of assistant referrals is much higher. Large tech and SaaS sites are exactly where Claude usage is likely to be concentrated, so both pictures can be true. It is a good reason to look at your own niche rather than global averages.

### Finding 2: A few sites now get more referrals from Claude than from ChatGPT

For most domains ChatGPT is still the largest assistant referrer. The exceptions in this sample are mostly B2B and productivity tools:

| Domain | Claude visits | ChatGPT visits | Claude / ChatGPT |
| --- | ---: | ---: | ---: |
| figma.com | 669,435 | 293,664 | 2.28 |
| mailchimp.com | 16,021 | 10,423 | 1.54 |
| slack.com | 209,188 | 145,800 | 1.43 |
| hubspot.com | 85,976 | 74,465 | 1.15 |
| semrush.com | 34,776 | 31,767 | 1.09 |

vercel.com is essentially tied (219,715 from Claude vs 220,925 from ChatGPT).

### Finding 3: Developer and SaaS sites get a much larger share of visits from AI assistants

Absolute numbers favor giant platforms, so the more useful comparison is AI referrals as a **share of monthly visits**.

![Largest share of visits from AI assistants](https://raw.githubusercontent.com/eitan02581/semrush-seo-ai-traffic-examples/main/assets/ai-share-of-visits-top15.png)

| # | Domain | AI share of visits | AI assistants total | Monthly visits | Claude vs ChatGPT |
| --- | --- | ---: | ---: | ---: | --- |
| 1 | vercel.com | 1.21% | 541,276 | 44,792,801 | ChatGPT leads |
| 2 | figma.com | 0.95% | 990,231 | 104,372,249 | Claude leads |
| 3 | github.com | 0.79% | 8,442,274 | 1,073,347,273 | ChatGPT leads |
| 4 | stripe.com | 0.70% | 876,905 | 124,726,443 | ChatGPT leads |
| 5 | canva.com | 0.69% | 5,478,873 | 788,433,487 | ChatGPT leads |
| 6 | wix.com | 0.68% | 145,561 | 21,272,534 | ChatGPT leads |
| 7 | apple.com | 0.68% | 6,888,083 | 1,013,058,276 | ChatGPT leads |
| 8 | cloudflare.com | 0.60% | 619,983 | 103,146,650 | ChatGPT leads |
| 9 | notion.so | 0.51% | 86,958 | 17,064,164 | ChatGPT leads |
| 10 | ahrefs.com | 0.48% | 91,368 | 19,090,300 | ChatGPT leads |
| 11 | wordpress.com | 0.40% | 333,921 | 84,340,091 | ChatGPT leads |
| 12 | digitalocean.com | 0.39% | 26,334 | 6,684,315 | ChatGPT leads |

Grouped by type of site:

| Group | Domains | AI share of visits | Claude / ChatGPT referrals |
| --- | ---: | ---: | ---: |
| Developer / SaaS tools | 19 | **0.57%** | 0.66 |
| SEO tools | 4 | 0.27% | 0.78 |
| Retail / travel | 9 | 0.09% | 0.14 |
| News / media | 8 | 0.06% | 0.18 |
| Social / video / music | 9 | 0.04% | 0.20 |

In this sample, developer and SaaS sites get roughly ten times the AI referral share of social platforms, and Claude is much stronger relative to ChatGPT on tools than on media, retail or social sites. That fits the intuition that people ask assistants for help with software and then click through to docs, pricing or product pages.

### Top 20 by total AI assistant referrals

| # | Domain | Monthly visits | ChatGPT | Claude | Gemini | Perplexity | AI assistants total |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | google.com | 63,839,316,939 | 64,731,224 | 59,430,886 | 0 | 0 | 124,162,110 |
| 2 | youtube.com | 49,786,303,205 | 8,964,111 | 1,793,911 | 7,784,679 | 0 | 18,542,701 |
| 3 | github.com | 1,073,347,273 | 4,142,349 | 2,799,303 | 1,500,622 | 0 | 8,442,274 |
| 4 | apple.com | 1,013,058,276 | 4,429,010 | 2,096,128 | 184,482 | 178,463 | 6,888,083 |
| 5 | canva.com | 788,433,487 | 2,910,599 | 1,673,942 | 894,332 | 0 | 5,478,873 |
| 6 | facebook.com | 7,316,769,080 | 2,109,061 | 527,421 | 932,226 | 98,007 | 3,666,715 |
| 7 | microsoft.com | 1,164,777,241 | 2,022,527 | 174,025 | 460,687 | 98,875 | 2,756,114 |
| 8 | instagram.com | 5,098,323,078 | 1,583,208 | 378,199 | 598,127 | 0 | 2,559,534 |
| 9 | linkedin.com | 1,150,421,895 | 1,412,271 | 406,307 | 225,027 | 0 | 2,043,605 |
| 10 | reddit.com | 3,297,559,312 | 977,755 | 91,647 | 753,398 | 146,142 | 1,968,942 |
| 11 | x.com | 3,499,552,373 | 812,875 | 0 | 365,224 | 0 | 1,178,099 |
| 12 | amazon.com | 1,679,973,603 | 733,550 | 190,404 | 201,578 | 0 | 1,125,532 |
| 13 | tiktok.com | 2,309,432,648 | 645,849 | 142,920 | 245,987 | 0 | 1,034,756 |
| 14 | figma.com | 104,372,249 | 293,664 | 669,435 | 27,132 | 0 | 990,231 |
| 15 | wikipedia.org | 2,800,549,374 | 276,547 | 77,774 | 446,848 | 105,854 | 907,023 |
| 16 | stripe.com | 124,726,443 | 718,211 | 158,694 | 0 | 0 | 876,905 |
| 17 | netflix.com | 1,490,107,948 | 456,990 | 75,381 | 106,113 | 19,331 | 657,815 |
| 18 | cloudflare.com | 103,146,650 | 284,514 | 236,034 | 99,435 | 0 | 619,983 |
| 19 | spotify.com | 1,067,981,794 | 404,393 | 85,201 | 102,415 | 0 | 592,009 |
| 20 | vercel.com | 44,792,801 | 220,925 | 219,715 | 88,744 | 11,892 | 541,276 |

A zero in this table means Semrush did not list that assistant among the domain's top AI sources, not necessarily that the value is exactly zero.

## How to use this for competitor tracking

A simple monthly routine:

1. Keep a list of your domain plus 10–50 competitors.
2. Run the Actor once a month (Semrush updates these pages monthly) and store the flat rows.
3. Track three metrics per domain: **AI assistants visits**, **AI share of visits**, and **Claude / ChatGPT ratio**.
4. Flag competitors whose AI share grows faster than yours, and check which assistant drives the change.

Because the output also includes Authority Score, backlinks, referring domains and organic traffic, you can compare AI visibility with classic SEO strength in the same table.

## Limitations

- Estimates from Semrush's public pages, updated monthly. `dataMonth` tells you which month a row describes.
- Only the top AI sources per domain are listed, so smaller assistants can be missing.
- Public pages cover registrable domains. Subdomains such as `en.wikipedia.org` usually return `not_found`.
- Referral clicks are only part of AI visibility. Assistants also influence users who never click.

## Get the data and run it yourself

- Dataset (CSV + full JSON for all 59 domains): [github.com/eitan02581/semrush-seo-ai-traffic-examples](https://github.com/eitan02581/semrush-seo-ai-traffic-examples)
- Actor: [apify.com/eitan02581-dev/semrush-seo-scraper](https://apify.com/eitan02581-dev/semrush-seo-scraper)

If you try this on your own niche, I'd be interested to hear whether you see the same Claude-vs-ChatGPT pattern.
