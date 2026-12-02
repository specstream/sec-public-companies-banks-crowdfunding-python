"""Find any SpecStream list by words, then save its 10 newest rows as CSV with every value kept as text.

    python recipes/find_lists.py "bank failures georgia"
    python recipes/find_lists.py "crowdfunding debt" --csv newest.csv
"""

import sys

import _path  # noqa: F401
from specstream_lists import sample, search, write_csv

args = [a for a in sys.argv[1:] if a != "--csv"]
out = args.pop() if "--csv" in sys.argv[1:] and len(args) > 1 else ""
found = search(" ".join(args) or "public companies SEC", limit=10)
for item in found:
    print(f"{item['rows']:>9,} rows  ${item['price_usd']:>9,.2f}  {item['page']}  {item['title']}")
if out and found:
    newest = sample(found[0]["page"])
    write_csv(newest, out)
    print(f"\n{len(newest)} newest rows of {found[0]['page']} saved to {out}")
