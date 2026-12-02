"""New US business registrations from 9 state and city open data portals: the newest filings.

    python recipes/business_registrations.py                  every portal
    python recipes/business_registrations.py texas            one state
    python recipes/business_registrations.py pennsylvania
"""

import sys

import _path  # noqa: F401
from specstream_lists import headline, sample, search, table

page = "/data/business-registrations" + (f"/{sys.argv[1].strip('/')}" if len(sys.argv) > 1 else "")
headline(page)

table(sample(page), ["Registered", "Place", "Business name", "Entity type", "Entity number", "City", "State", "ZIP"],
      [10, 12, 34, 6, 12, 16, 5, 10],
      ["Registered", "Place", "Business name", "Type", "Entity no.", "City", "State", "ZIP"])

print("\nLists by state and period:")
for found in search("business registrations", limit=10):
    print(f"  {found['rows']:>8,}  {found['page']}")
