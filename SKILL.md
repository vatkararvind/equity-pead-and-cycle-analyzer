---
name: equity-pead-and-cycle-analyzer
description: Standardized Indian equity research workflow for NSE/BSE-listed companies. It maps historical price peaks and troughs to their catalysts, scores the latest quarter on a 0–50 Earnings Surprise & Quality (PEAD) scale, and renders a self-contained HTML dashboard with a BSE/NSE filing verification checklist. Use this skill whenever the user asks for an equity research brief, stock analysis, post-earnings or PEAD review, quarterly results review (YoY/QoQ), earnings quality check, or historical price swing / peak-and-trough / cycle breakdown for any Indian listed stock. That includes casual asks like "analyse HFCL", "how were Kwality Pharma's Q2 numbers", "why did this stock crash in 2025", "is this a PEAD candidate" or "screen these NSE results", even if the user never says "skill", "PEAD" or "dashboard". Screening only; never gives buy/sell calls.
---

# Equity PEAD & Cycle Analyzer

A repeatable research screen for NSE/BSE-listed companies. It answers three questions:

1. **Cycle:** where were the big tops and bottoms, and *what actually caused each one*?
2. **Earnings:** how strong and how real is the latest quarter (0–50 score), and is the price drifting with or against it?
3. **Verification:** which exact numbers must be checked in the exchange filing before anyone acts?

The default deliverable is a single-file HTML dashboard built from `assets/dashboard-template.html`. A short chat summary follows it. Word/PDF versions come only on request and only after the HTML.

## Guardrails (why they matter)

- **No recommendations.** Don't say buy, sell, hold, target price, "accumulate" or anything similar. The user uses this as a screen and makes their own decisions. Present evidence, scores and risks, and say "high-priority PEAD candidate", not "buy".
- **Never invent numbers or catalysts.** Each figure must come from a source you actually read in this session. If a catalyst for a swing can't be found, write "Cause not established" with confidence `Low`. A wrong story is worse than an honest gap, because the user will trade on narratives.
- **Label confidence** on every catalyst: `High` (a dated filing or contemporaneous news ties the move to the event), `Medium` (consistent with the financials and sector history but not tied to one dated announcement) or `Low` (speculative).
- **State the as-of date and data basis** (consolidated or standalone, ₹ crore). Indian results often differ materially between the two.

## Workflow

### Step 0: Identify the company and gather data

Resolve the NSE symbol and BSE code. Then collect the following. `references/data-collection.md` has copy-paste browser snippets that pull each item in one call:

| Need | Primary source | Fallback |
|---|---|---|
| Price, mkt cap, P/E, 52-wk range | Screener.in `#top-ratios` | NSE quote page |
| Last 9–13 quarters (Sales, OP, OPM, PAT, EPS) | Screener.in `#quarters` (consolidated URL first) | NSE Integrated Filing – Financials |
| Annual P&L and cash flow (CFO, EBITDA, FCF) | Screener.in `#profit-loss`, `#cash-flow` | Annual report |
| ~10 years of price history | Screener chart API (`/api/company/<id>/chart/?q=Price&days=3650`) | NSE historical data |
| Result date, guidance, order book, commentary | Investor presentation / earnings call / press | Web search (`<company> Q<n> FY<yy> results`) |
| Catalysts for each swing | Web search per swing window; BSE/NSE announcements | — |

Use the built-in browser when Screener or NSE needs JavaScript or cookies. NSE's JSON APIs only work from a page already open on nseindia.com.

### Step 1: Peak and trough catalyst mapping

1. Build monthly `period,low,high,close` rows and run
   `python scripts/find_swings.py prices.csv --threshold 30`.
   Use 25 for low-volatility large caps and 40 for very volatile micro-caps. The script returns alternating swings with % moves. The last swing is marked open.
2. Curate 5–9 events. Merge swings that are minor wiggles inside a bigger move, and keep the current open drawdown or rally as the final event.
3. For each event, search the window from about 3 months before to 1 month after it. Document:
   - the **trigger** (earnings surprise or miss, margin expansion or compression, order win or loss, capex cycle, raw-material or crude shock, regulation or policy, rates or liquidity, geopolitics, sector theme), and
   - the **evidence** (the quarter's numbers, the dated news).

   Check the cause against the financials. A peak during falling sales is a narrative or multiple top, and the dashboard should say so.
4. Write **cyclical rhymes**: 2–4 observations where the current setup resembles a past cycle, plus *what is different this time*. Useful lenses include:
   - theme tops vs. earnings tops,
   - whether earnings troughs lead price troughs,
   - working-capital stress recurring in up-cycles,
   - commodity input cycles (crude, API prices, copper, polymer).

### Step 2: Quarterly earnings and PEAD quality scorecard

Compare the latest quarter to the **year-ago quarter (YoY)** and the **previous quarter (QoQ)** on Revenue, Operating Profit/EBITDA, OPM %, PAT and operating cash-flow conversion. Score five pillars from 0 to 10 each, using the anchored rubric in `references/scoring-rubric.md`:

1. Revenue acceleration
2. Margin trajectory
3. Profit growth and quality (strip out other income, exceptional items and tax anomalies)
4. Cash-flow backing (CFO/EBITDA, receivable days; quarterly CFO is usually unavailable, so use H1/annual data and say so)
5. Management guidance and visibility (guidance changes, order book cover, commentary tone)

Total out of 50. **30+ = high-priority PEAD candidate**, 20–29 = watch-list, under 20 = low priority. Put a one-line justification with real numbers in every pillar, so the user can audit and disagree.

**Post-earnings reaction check:** record the close on the result date and the current price. If strong earnings meet negative drift (or the reverse), call out the divergence and its likely reason. That gap is the core of a PEAD screen.

**Source Verification Checklist** (mandatory, 6–10 lines): the exact line items to tick off against the official results PDF on nseindia.com / bseindia.com. Always include:

- revenue from operations and PAT (current and comparison quarter),
- other income and exceptional items,
- the H1 or annual cash-flow statement CFO,
- receivables,
- the auditor's limited-review qualifications,
- any figure where sources conflicted.

### Step 3: HTML dashboard (default deliverable)

1. Copy `assets/dashboard-template.html` to `<SYMBOL>_PEAD_Cycle_v<N>.html` in the user's working folder.
2. Replace **only** the JSON inside `<script id="data" type="application/json">`. The rendering code computes the KPI deltas, colours, chart and score total from that data, so leave it alone. The HFCL data already in the template is a complete worked example of every field.
3. Schema reminders:
   - `quarters`: oldest first, at least 5 entries (needed for YoY), ideally 9.
   - `opm` is in percent.
   - `price` rows: `[YYYY-MM, low, high, close]`.
   - `events[].period` must match a `price` period, otherwise the marker is skipped.
   - `events[].type` is `peak` or `trough`.
   - `watchlist[].kind` is `risk`, `catalyst` or `watch`.
   - `score.pillars[].score` is an integer from 0 to 10. The total is computed.
4. Open the file in a browser (a local static server if needed) and check that the chart, markers and table render with no console errors before handing it over.

The dashboard contains:

- a KPI strip: price/mkt cap, 52-wk range, revenue/OPM/PAT with YoY and QoQ, post-result drift, and the score badge;
- a price-divergence alert;
- a log-scale price chart with green peak and red trough markers, hover tooltips and clickable catalyst cards;
- a colour-coded quarterly table plus a CFO/EBITDA table;
- the pillar score bars;
- the rhymes and the risk/catalyst watch-list;
- the BSE/NSE verification checklist, with ticks saved in the browser.

### Step 4: Chat summary

After the file, give 5–8 lines:

- the score and tier,
- the single biggest strength and the biggest red flag,
- the post-result price drift,
- the most relevant rhyme,
- the file link,
- a reminder that this is a screen, not advice, and that the checklist must be cleared against the filing.

## Batch mode (several companies or a results-season scan)

When asked to screen many results (for example from a scheduled NSE filings scan), first run a light pass: Step 2 scoring only, from Screener quarters plus the press release, with no full cycle map. Then produce full dashboards only for companies scoring 30+, or for the ones the user names. Return a ranked table (symbol, result date, score, Rev YoY, PAT YoY, OPM Δ, one-line flag).

## Files

- `assets/dashboard-template.html`: the dashboard. Edit the DATA block only.
- `scripts/find_swings.py`: zig-zag peak/trough detector (CSV in, JSON out).
- `scripts/send_telegram.py`: sends an alert or file to the user's own Telegram bot, using the Telegram plugin's saved token and paired chat. Use it only when the user asked for Telegram alerts.
- `references/scoring-rubric.md`: anchored 0–10 rules for each pillar. Read before scoring.
- `references/data-collection.md`: browser/JS snippets for Screener and the NSE APIs.
