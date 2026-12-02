"""US bank failures and FDIC assistance since 1934: the newest failures and the lists by state and year.

    python recipes/bank_failures.py                 every failure
    python recipes/bank_failures.py state/texas     one state
    python recipes/bank_failures.py year/1980s      one decade (or year/1989)
"""

import sys

import _path  # noqa: F401
from specstream_lists import headline, money, sample, search, table

page = "/data/bank-failures" + (f"/{sys.argv[1].strip('/')}" if len(sys.argv) > 1 else "")
headline(page)

latest = sample(page)
for row in latest:
    row["Assets"] = money(row.get("Assets", ""))
    row["Deposits"] = money(row.get("Deposits", ""))
table(latest, ["Failed", "Bank name", "City", "State", "FDIC certificate", "Assets", "Deposits", "Acquirer"],
      [10, 32, 16, 12, 8, 9, 9, 28],
      ["Failed", "Bank name", "City", "State", "FDIC", "Assets", "Deposits", "Acquirer"])

print("\nThe largest lists by state and year:")
for found in search("bank failures", limit=10):
    print(f"  {found['rows']:>6,}  {found['page']}")
