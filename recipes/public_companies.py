"""SEC annual reporters: the newest 10-K and 20-F filers with revenue, net income and assets.

    python recipes/public_companies.py                          every filer
    python recipes/public_companies.py sector/manufacturing     one sector
    python recipes/public_companies.py city/ca/san-francisco    one city
    python recipes/public_companies.py filer/large-accelerated-filers
"""

import sys

import _path  # noqa: F401
from specstream_lists import headline, money, sample, search, table

page = "/data/public-companies" + (f"/{sys.argv[1].strip('/')}" if len(sys.argv) > 1 else "")
headline(page)

latest = sample(page)
for row in latest:
    for column in ("Revenue", "Net income", "Total assets"):
        row[column] = money(row.get(column, ""))
table(latest, ["Annual report filed", "Company", "SEC CIK", "Form", "Revenue", "Net income", "Total assets", "Industry"],
      [10, 30, 10, 5, 9, 10, 12, 28],
      ["Filed", "Company", "SEC CIK", "Form", "Revenue", "Net income", "Assets", "Industry"])

print("\nNarrower lists, each with its own page and price:")
for found in search("public companies SEC", limit=8):
    if found["page"].startswith("/data/public-companies/"):
        print(f"  {found['rows']:>6,}  {found['page']}")
