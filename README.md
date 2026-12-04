# SEC public companies, US bank failures, Reg CF crowdfunding and new business registrations in Python

A zero dependency Python kit (standard library only, Python 3.9+) for four public record lists that [SpecStream](https://specstream.ai/data?src=gh-sec-banks), the live web data engine, keeps current from their official sources. Every row carries the source URL it was read from.

| List | Rows on Dec 2, 2026 | Source | Page |
|---|---|---|---|
| Public companies that file annual reports with the SEC | 6,761 | SEC EDGAR 10-K and 20-F filings | [/data/public-companies](https://specstream.ai/data/public-companies) |
| US bank failures and FDIC assistance since 1934 | 4,119 | FDIC | [/data/bank-failures](https://specstream.ai/data/bank-failures) |
| Crowdfunding raises filed with the SEC (Form C) | 9,225 | SEC EDGAR Form C | [/data/crowdfunding](https://specstream.ai/data/crowdfunding) |
| New US business registrations from 9 open data portals | 248,153 | State and city open data | [/data/business-registrations](https://specstream.ai/data/business-registrations) |

Each recipe prints the list's live count first, then its 10 newest rows. No key is needed for either.

## Run

```bash
git clone https://github.com/specstream/sec-public-companies-banks-crowdfunding-python
cd sec-public-companies-banks-crowdfunding-python

python3 recipes/public_companies.py                        # newest 10-K and 20-F filers with revenue and net income
python3 recipes/public_companies.py sector/manufacturing
python3 recipes/bank_failures.py state/texas
python3 recipes/crowdfunding.py portal/wefunder-portal-llc
python3 recipes/business_registrations.py pennsylvania
python3 recipes/find_lists.py "crowdfunding debt" --csv newest.csv
```

```
Crowdfunding raises filed with the SEC (Form C): 9,225 rows, updated 2026-11-18
Whole list $172.25 as csv, xlsx. Page: https://specstream.ai/data/crowdfunding

Filed       Company                       State  Funding portal            Security                Target   Maximum
2026-11-18  Harlin House, LLC             CA     OpenDeal Portal LLC       Revenue Participation   $75.0K   $1.0M
2026-11-18  Curated Beverages USA Inc.    CA     Wefunder Portal LLC       Simple Agreement for F  $50.0K   $1.2M
```

Every list has narrower lists with their own page and price: public companies by sector, city and filer category; bank failures by state, decade and year; crowdfunding by portal, security, state and raise size; registrations by state and period. `find_lists.py` finds them by words.

## In your code

```python
from specstream_lists import describe, sample, search, rows

describe("/data/bank-failures")              # title, rows, columns, price, last update
sample("/data/bank-failures/state/georgia")  # the 10 newest rows, no key
search("bank failures 1980s")                # lists whose names match, largest first
rows("/data/crowdfunding", max_cents=0)      # with a key: prices what waits, spends nothing
rows("/data/crowdfunding", since="2026-11-01", max_cents=500)   # rows up to $5, cursor followed for you
```

Every value comes back as text, so an SEC CIK like `0002164993`, a ZIP like `02139` and a Texas entity number like `0806759541` keep their leading zeros. A value the source left empty, or that the API sends as `null`, comes back as `""`.

`rows` reads `SPECSTREAM_API_KEY` from the environment (copy `.env.example`; create the key under Agents & API at [specstream.ai/workspace](https://specstream.ai/workspace)). It never spends more than `max_cents`, and a row you already had from the same list comes again free. Lists with a date column (filed, failed, registered) answer `since`.

`python3 -m unittest discover tests` runs the client against a local stub with null fields, the cursor and the spending cap, with no network.

## What people build with it

* **Bank and credit analysts:** a watchlist of failures by state and acquirer, with assets, deposits and the FDIC's estimated cost.
* **Startup investors and portals:** every new Form C with its target, maximum, deadline, security and website, the day it is filed.
* **B2B sales:** new LLCs and corporations by state, ZIP and entity type, from the registries themselves.
* **Equity research:** revenue, operating income, net income, assets and equity from each company's latest annual report, with the EDGAR filing as the source.

## Any other list or question

Describe what you need in plain words and SpecStream builds it from the live web, one row per record with a source URL for each value, and can rerun it on a schedule. The same key answers the [Search API](https://specstream.ai/search-api), first on WideSearch and 99 on SimpleQA Verified, at $1 per 1,000 fast searches (937 ms median) and the [Extract API](https://specstream.ai/extract-api) at $0.80 per 1,000 pages.

| | Price |
|---|---|
| Free credit on sign-up | $2, which is 2,000 fast searches, no card |
| A whole list as CSV or Excel | the price on its page |
| [Monthly Pro Pass](https://specstream.ai/v1/billing/credit-plans/checkout?plan=starter) | $49 a month: 5,000 ready list rows a month and $49 of API credit |

* All lists: [specstream.ai/data](https://specstream.ai/data)
* Prices: [specstream.ai/pricing](https://specstream.ai/pricing)

## Related data and plans

* Investors and private funds: [VC and PE investor data](https://specstream.ai/vc-pe-investor-data)
* Open samples with DOIs: [private fund managers from SEC Form ADV](https://zenodo.org/records/24814044) and [SEC Form C crowdfunding companies](https://zenodo.org/records/24814059)
* API reference, quickstarts and the MCP server: [specstream.ai/docs](https://specstream.ai/docs)
* Every request ready to run in Postman: [SpecStream API collection](https://www.postman.com/specstream-9463290/specstream/collection/b1o0cmn/specstream-api)
* Ready datasets searched in plain words: [dataset finder](https://specstream.ai/tools/dataset-finder)
* Current offers: [specstream.ai/deals](https://specstream.ai/deals)
* Monthly plans: Starter $49, Growth $199 and Scale $499, each fee paid back as API credit; Enterprise from $2,500 a month. Every new account starts with $2 of credit, no card: [specstream.ai/pricing](https://specstream.ai/pricing)

## License

MIT. The data keeps the terms of its official source.
