/**
 * Bulk Semrush SEO metrics + AI assistant referral traffic for a list of domains.
 *
 * Uses the Apify Actor "Semrush SEO & Traffic Scraper":
 * https://apify.com/eitan02581-dev/semrush-seo-scraper
 *
 * Setup:
 *   npm install apify-client
 *   export APIFY_TOKEN="your-apify-api-token"   # https://console.apify.com/settings/integrations
 *
 * Usage:
 *   node node_example.js notion.so figma.com vercel.com
 */
import { ApifyClient } from 'apify-client';

const ACTOR_ID = 'eitan02581-dev/semrush-seo-scraper';
const AI_ASSISTANTS = ['ChatGPT', 'Claude', 'Gemini', 'Perplexity'];

const aiVisits = (row, platform) =>
    (row.aiTraffic ?? []).find((a) => a.platform === platform)?.visits ?? 0;

function flatten(row) {
    const ok = row.status === 'ok';
    const out = {
        domain: row.domain,
        status: row.status,
        dataMonth: (row.dataMonth ?? '').slice(0, 7),
        authorityScore: row.authorityScore ?? null,
        monthlyVisits: row.visits ?? null,
        organicSearchTraffic: row.organicSearchTraffic ?? null,
        backlinks: row.backlinks ?? null,
        referringDomains: row.referringDomains ?? null,
    };
    let total = 0;
    for (const p of AI_ASSISTANTS) {
        const v = ok ? aiVisits(row, p) : null;
        out[p.toLowerCase() + 'Visits'] = v;
        total += v ?? 0;
    }
    out.aiAssistantsVisits = ok ? total : null;
    out.aiShareOfVisitsPct = ok && row.visits ? Math.round((100000 * total) / row.visits) / 1000 : null;
    return out;
}

const domains = process.argv.slice(2);
if (!domains.length) {
    console.error('Usage: node node_example.js <domain> [domain ...]');
    process.exit(1);
}
if (!process.env.APIFY_TOKEN) {
    console.error('Set APIFY_TOKEN to your Apify API token.');
    process.exit(1);
}

const client = new ApifyClient({ token: process.env.APIFY_TOKEN });
const run = await client.actor(ACTOR_ID).call({ domains, includeHistory: true });
const { items } = await client.dataset(run.defaultDatasetId).listItems();
const rows = items.map(flatten).sort((a, b) => (b.aiAssistantsVisits ?? 0) - (a.aiAssistantsVisits ?? 0));

console.table(rows.map((r) => ({
    domain: r.domain,
    status: r.status,
    AS: r.authorityScore,
    visits: r.monthlyVisits,
    ChatGPT: r.chatgptVisits,
    Claude: r.claudeVisits,
    Gemini: r.geminiVisits,
    Perplexity: r.perplexityVisits,
    'AI share %': r.aiShareOfVisitsPct,
})));
