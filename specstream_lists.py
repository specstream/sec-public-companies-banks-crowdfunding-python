"""Read SpecStream's public data lists with the Python standard library only.

    describe("/data/bank-failures")        no key: title, rows, columns, price, last update
    sample("/data/bank-failures")          no key: the 10 newest rows, every value as text
    search("bank failures texas")          no key: the lists whose names match, largest first
    rows("/data/bank-failures", max_cents=0)            with a key: prices what waits, spends nothing
    rows("/data/bank-failures", since="2026-01-01", max_cents=500)   with a key: rows up to $5

Every value comes back as text, so a CIK like 0002164993, a ZIP like 02139 or an entity number
like 0806759541 keeps its leading zeros. A value the source left empty is "".
"""

from __future__ import annotations

import csv
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

API = os.environ.get("SPECSTREAM_API_BASE", "https://api.specstream.ai").rstrip("/")
USER_AGENT = "specstream-lists-python/1.0"


class SpecStreamError(Exception):
    def __init__(self, status: int, message: str):
        super().__init__(f"HTTP {status}: {message}")
        self.status = status


def _call(path: str, params: dict, key: str | None = None) -> dict:
    query = urllib.parse.urlencode({k: v for k, v in params.items() if v not in (None, "")})
    headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    if key:
        headers["Authorization"] = f"Bearer {key}"
    request = urllib.request.Request(f"{API}{path}?{query}", headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=60) as answer:
            return json.loads(answer.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        body = error.read().decode("utf-8", "replace")
        try:
            detail = json.loads(body)
            message = (detail.get("error") or {}).get("message") or detail.get("detail") or body
        except ValueError:
            message = body[:300]
        if error.code == 401:
            message = "set SPECSTREAM_API_KEY: create a key under Agents & API at https://specstream.ai/workspace"
        raise SpecStreamError(error.code, str(message)) from None


def _text(value) -> str:
    return "" if value is None else str(value)


def describe(page: str) -> dict:
    """Title, row count, columns, price of the whole list in cents and the day it was updated."""
    return _call("/v1/data/lists", {"page": page})


def sample(page: str) -> list[dict[str, str]]:
    """The 10 newest rows, free and with no key. Internal fields (_id, _date) are dropped."""
    reply = _call("/v1/data/lists/sample", {"page": page})
    columns = reply.get("columns") or []
    return [{column: _text(row.get(column)) for column in columns} for row in reply.get("rows") or []]


def search(words: str, limit: int = 10) -> list[dict]:
    """Lists whose names match the words: page, title, rows and price of the whole list."""
    return _call("/v1/data/lists/search", {"q": words, "limit": limit}).get("lists") or []


def rows(page: str, max_cents: int, since: str = "", limit: int = 100) -> list[dict[str, str]] | dict:
    """Rows dated on or after `since`, following the cursor until max_cents is spent.

    With max_cents=0 the call spends nothing and returns what the rows waiting would cost.
    A row you already had from the same list comes again free.
    """
    key = os.environ.get("SPECSTREAM_API_KEY", "")
    if not key:
        raise SpecStreamError(401, "set SPECSTREAM_API_KEY: create a key under Agents & API at https://specstream.ai/workspace")
    params = {"page": page, "since": since, "limit": limit, "max_cents": max_cents}
    if max_cents == 0:
        return _call("/v1/data/lists/rows", params, key)
    found: list[dict[str, str]] = []
    spent, cursor = 0, ""
    while spent < max_cents:
        try:
            reply = _call("/v1/data/lists/rows", {**params, "max_cents": max_cents - spent, "cursor": cursor}, key)
        except SpecStreamError as error:
            if error.status == 402 and found:  # the next page costs more than what is left
                break
            raise
        columns = reply.get("columns") or []
        for row in reply.get("rows") or []:
            if isinstance(row, dict):
                found.append({k: _text(v) for k, v in row.items() if not k.startswith("_")})
            else:
                found.append({c: _text(v) for c, v in zip(columns, row)})
        spent += reply.get("price_cents") or 0
        cursor = reply.get("next_cursor") or ""
        if not cursor:
            break
    return found


def write_csv(records: list[dict[str, str]], path: str) -> None:
    """Write rows to a CSV file, every value quoted as text."""
    if not records:
        return
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(records[0]), quoting=csv.QUOTE_ALL)
        writer.writeheader()
        writer.writerows(records)


def money(value: str) -> str:
    """'-25597303' reads as '-$25.6M'; an empty value stays empty."""
    try:
        number = float(value)
    except (TypeError, ValueError):
        return ""
    sign, number = ("-" if number < 0 else ""), abs(number)
    for size, unit in ((1e9, "B"), (1e6, "M"), (1e3, "K")):
        if number >= size:
            return f"{sign}${number / size:.1f}{unit}"
    return f"{sign}${number:,.0f}"


def headline(page: str) -> dict:
    """Print the list's live count and return its description."""
    info = describe(page)
    print(f"{info['title']}: {info['rows']:,} rows, updated {info.get('updated') or 'n/a'}")
    print(f"Whole list ${info['price_cents'] / 100:,.2f} as {', '.join(info.get('formats') or ['csv'])}. "
          f"Page: https://specstream.ai{info['page']}\n")
    return info


def table(records: list[dict[str, str]], columns: list[str], widths: list[int], labels: list[str] | None = None) -> None:
    print("  ".join(c[:w].ljust(w) for c, w in zip(labels or columns, widths)))
    for record in records:
        print("  ".join((record.get(c) or "")[:w].ljust(w) for c, w in zip(columns, widths)))


if __name__ == "__main__":
    for found in search(" ".join(sys.argv[1:]) or "bank failures"):
        print(f"{found['rows']:>9,}  {found['page']}")
