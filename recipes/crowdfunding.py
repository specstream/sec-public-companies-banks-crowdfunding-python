"""Reg CF crowdfunding raises filed with the SEC on Form C: the newest offerings with target, maximum and portal.

    python recipes/crowdfunding.py                               every offering
    python recipes/crowdfunding.py portal/wefunder-portal-llc    one funding portal
    python recipes/crowdfunding.py security/safe                 one security type
    python recipes/crowdfunding.py state/california              one state
"""

import sys

import _path  # noqa: F401
from specstream_lists import headline, money, sample, search, table

page = "/data/crowdfunding" + (f"/{sys.argv[1].strip('/')}" if len(sys.argv) > 1 else "")
headline(page)

latest = sample(page)
for row in latest:
    row["Target"] = money(row.get("Target", ""))
    row["Maximum"] = money(row.get("Maximum", ""))
table(latest, ["Filed", "Company", "State", "Funding portal", "Security", "Target", "Maximum", "Deadline", "Website"],
      [10, 28, 5, 24, 22, 7, 8, 10, 30])

print("\nLists by portal, security, state and size:")
for found in search("crowdfunding", limit=10):
    print(f"  {found['rows']:>6,}  {found['page']}")
