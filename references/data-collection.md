# Data collection snippets

Run these with the browser's JavaScript tool on the stated page. They return compact text you can paste into the dashboard's DATA block.

## Screener.in: ratios, quarters, P&L, cash flow
Open `https://www.screener.in/company/<SYMBOL>/consolidated/`. If the company has no subsidiaries, consolidated may be empty; then drop `/consolidated/`.

```js
const g=s=>{const e=document.querySelector(s);return e?e.innerText:''};
const tbl=id=>{const t=document.querySelector(id+' table');if(!t)return'';
  return [...t.rows].map(r=>[...r.cells].map(c=>c.innerText.trim()).join('|')).join('\n')};
({top:g('#top-ratios'),q:tbl('#quarters'),pl:tbl('#profit-loss'),cf:tbl('#cash-flow'),
  pros:g('.pros'),cons:g('.cons'),about:g('.about')})
```

## Screener.in: ~10 years of price, aggregated to monthly low/high/close
Run on the same page:

```js
const id=document.querySelector('[data-company-id]')?.dataset.companyId;
const j=await (await fetch(`/api/company/${id}/chart/?q=Price&days=3650&consolidated=true`)).json();
const m={};j.datasets[0].values.forEach(([d,v])=>{(m[d.slice(0,7)]??=[]).push(+v)});
Object.entries(m).map(([k,a])=>[k,Math.min(...a).toFixed(1),Math.max(...a).toFixed(1),a.at(-1).toFixed(1)].join(',')).join('\n')
```

Save the output as `prices.csv` and run `scripts/find_swings.py`. The series is sampled (about weekly), so intramonth extremes can be understated. Note this in `priceNote`.

## NSE: latest financial results feed
First open any nseindia.com page (for example `/companies-listing/corporate-filings-financial-results`) so the session cookies exist. Then:

```js
// Integrated Filing – Financials (all results for quarters ended Mar-2025 onward)
const r=await (await fetch('/api/integrated-filing-results?index=equities&type=Integrated%20Filing-%20Financials')).json();
r.data.map(x=>[x.symbol,x.cmName,x.qe_Date,x.consolidated,x.audited,x.broadcast_Date,x.ixbrl||x.xbrl].join(' | ')).join('\n')
```

Older format, for results before Mar-2025:
`/api/corporates-financial-results?index=equities&period=Quarterly`

The `ixbrl` link opens a human-readable HTML version of the filed numbers, which is good for the verification checklist. For the official PDF, use the company's announcement on NSE (`/companies-listing/corporate-filings-announcements`, filter by symbol) or BSE (`https://www.bseindia.com/corporates/ann.html`).

## Catalyst search patterns
- `<company> shares <month year> why` (for each swing window)
- `<company> Q<n> FY<yy> results revenue profit order book`
- `<sector> India <year> <crude|API prices|anti-dumping|PLI|tariff>` for macro context
Prefer exchange filings, company presentations, and Business Standard / Economic Times / Moneycontrol / Business Today over aggregator SEO pages.
