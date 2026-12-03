# equity-pead-and-cycle-analyzer

A [Claude Skill](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview) that runs a standardized research screen on NSE/BSE-listed Indian companies:

1. **Peak & trough catalyst mapping.** It finds major price tops and bottoms with a zig-zag filter on ~10 years of monthly prices. Each one gets a documented cause and a confidence label (earnings surprise, margin shift, order win, capex cycle, commodity shock, regulation, macro). It also looks for cyclical "rhymes" with the current setup.
2. **Earnings Surprise & Quality Score (0–50).** Five anchored pillars score the latest quarter against YoY and QoQ: revenue acceleration, margin trajectory, profit growth and quality, cash-flow backing, and guidance and visibility. A score of **30+** flags a high-priority PEAD (post-earnings announcement drift) candidate. It also checks the price reaction since the result date.
3. **A self-contained HTML dashboard.** It has a KPI strip, a log-scale price chart with green peak and red trough markers and catalyst cards, a colour-coded quarterly table, CFO/EBITDA conversion, pillar score bars, a risk and catalyst watch-list, and a **source verification checklist** to tick off against the official BSE/NSE results PDF.

> **Research screening only.** The skill never gives buy/sell/hold calls. Always verify figures against the exchange filing.

## Example

`assets/dashboard-template.html` is a complete worked example on **HFCL Ltd** (Q2 FY27, data as of 27 Nov 2026). Open it in a browser to see the output.

## Install

**Claude Code** (personal skill):
```bash
git clone https://github.com/vatkararvind/equity-pead-and-cycle-analyzer ~/.claude/skills/equity-pead-and-cycle-analyzer
```

**Claude.ai / Claude desktop:** download the repo as a ZIP and upload it under *Settings → Capabilities → Skills*.

Then just ask: *"analyse HFCL"*, *"PEAD check on Kwality Pharma's Q2"*, *"why did this stock crash in 2025?"*

## Contents

| Path | Purpose |
|---|---|
| `SKILL.md` | Workflow, guardrails, output spec (what Claude reads) |
| `references/scoring-rubric.md` | Anchored 0–10 rules for each scoring pillar |
| `references/data-collection.md` | Browser JS snippets for Screener.in and the NSE results APIs |
| `scripts/find_swings.py` | Zig-zag peak/trough detector (`period,low,high,close` CSV in, JSON out) |
| `scripts/send_telegram.py` | Optional: sends alerts to your own Telegram bot. It reads the token from `~/.claude/channels/telegram/.env` and never takes it on the command line |
| `assets/dashboard-template.html` | Dashboard. Claude replaces only the JSON data block |

## Requirements

- Python 3.8+ (standard library only) for the scripts
- A browser tool for Claude (Screener and NSE pages need JavaScript and cookies)

## Data sources

Screener.in, NSE India (Integrated Filing – Financials), BSE India, and company investor presentations. This project is not affiliated with any of them. Respect each site's terms of use.

## License

MIT (see [LICENSE](LICENSE)). The research output is not investment advice.
