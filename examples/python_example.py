#!/usr/bin/env python3
"""
Bulk Semrush SEO metrics + AI assistant referral traffic for a list of domains.

Uses the Apify Actor "Semrush SEO & Traffic Scraper":
https://apify.com/eitan02581-dev/semrush-seo-scraper

Setup:
    pip install apify-client
    export APIFY_TOKEN="your-apify-api-token"   # https://console.apify.com/settings/integrations

Usage:
    python python_example.py notion.so figma.com vercel.com
    python python_example.py --file domains.txt --csv seo_metrics.csv
"""
import argparse
import csv
import os
import sys

from apify_client import ApifyClient

ACTOR_ID = "eitan02581-dev/semrush-seo-scraper"
AI_ASSISTANTS = ["ChatGPT", "Claude", "Gemini", "Perplexity"]


def ai_visits(row, platform):
    for entry in row.get("aiTraffic") or []:
        if entry.get("platform") == platform:
            return entry.get("visits") or 0
    return 0


def ai_change_pct(row, platform):
    """Change in an assistant's referrals between the oldest and newest month in the ~6-month history."""
    for entry in (row.get("history") or {}).get("aiTraffic") or []:
        if entry.get("platform") == platform:
            hist = sorted(entry.get("history") or [], key=lambda h: h["month"])
            if len(hist) >= 2 and hist[0]["visits"]:
                return round(100 * (hist[-1]["visits"] - hist[0]["visits"]) / hist[0]["visits"], 1)
    return None


def flatten(row):
    ok = row.get("status") == "ok"
    out = {
        "domain": row.get("domain"),
        "status": row.get("status"),
        "data_month": (row.get("dataMonth") or "")[:7],
        "authority_score": row.get("authorityScore"),
        "monthly_visits": row.get("visits"),
        "visits_change_pct": row.get("visitsChangePercent"),
        "organic_search_traffic": row.get("organicSearchTraffic"),
        "backlinks": row.get("backlinks"),
        "referring_domains": row.get("referringDomains"),
    }
    total = 0
    for p in AI_ASSISTANTS:
        v = ai_visits(row, p) if ok else None
        out[f"{p.lower()}_visits"] = v
        total += v or 0
    out["ai_assistants_visits"] = total if ok else None
    visits = row.get("visits")
    out["ai_share_of_visits_pct"] = round(100 * total / visits, 3) if (ok and visits) else None
    out["chatgpt_6m_change_pct"] = ai_change_pct(row, "ChatGPT") if ok else None
    out["claude_6m_change_pct"] = ai_change_pct(row, "Claude") if ok else None
    return out


def fmt(v):
    return f"{v:,}" if isinstance(v, (int, float)) else "-"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("domains", nargs="*", help="Domains or URLs, e.g. notion.so https://figma.com")
    parser.add_argument("--file", help="Text file with one domain per line")
    parser.add_argument("--csv", help="Write flattened results to this CSV file")
    parser.add_argument("--no-history", action="store_true", help="Skip the 6-month history")
    args = parser.parse_args()

    domains = list(args.domains)
    if args.file:
        with open(args.file, encoding="utf-8") as f:
            domains += [line.strip() for line in f if line.strip() and not line.startswith("#")]
    if not domains:
        parser.error("Provide at least one domain, or --file domains.txt")

    token = os.environ.get("APIFY_TOKEN")
    if not token:
        sys.exit("Set APIFY_TOKEN to your Apify API token.")

    client = ApifyClient(token)
    run = client.actor(ACTOR_ID).call(run_input={"domains": domains, "includeHistory": not args.no_history})
    dataset_id = run["defaultDatasetId"] if isinstance(run, dict) else run.default_dataset_id
    rows = [flatten(r) for r in client.dataset(dataset_id).iterate_items()]

    header = f"{'domain':32} {'AS':>3} {'visits':>14} {'ChatGPT':>10} {'Claude':>10} {'Gemini':>9} {'AI share':>9}"
    print(header)
    print("-" * len(header))
    for r in sorted(rows, key=lambda r: -(r["ai_assistants_visits"] or 0)):
        if r["status"] != "ok":
            print(f"{r['domain']:32} {r['status']}")
            continue
        share = f"{r['ai_share_of_visits_pct']:.2f}%" if r["ai_share_of_visits_pct"] is not None else "-"
        print(f"{r['domain']:32} {fmt(r['authority_score']):>3} {fmt(r['monthly_visits']):>14} "
              f"{fmt(r['chatgpt_visits']):>10} {fmt(r['claude_visits']):>10} {fmt(r['gemini_visits']):>9} {share:>9}")

    if args.csv and rows:
        with open(args.csv, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)
        print(f"\nWrote {len(rows)} rows to {args.csv}")


if __name__ == "__main__":
    main()
