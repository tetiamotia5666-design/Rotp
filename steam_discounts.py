#!/usr/bin/env python3
"""Steam discounts parser.

Fetches current discounted games from Steam search results and prints them as a
human-readable table, CSV, or JSON. Uses only the Python standard library.
"""

from __future__ import annotations

import argparse
import csv
import html
import json
import sys
import urllib.parse
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass
from html.parser import HTMLParser
from typing import Iterable, TextIO

STEAM_SEARCH_URL = "https://store.steampowered.com/search/results/"


@dataclass(frozen=True)
class Discount:
    """A discounted Steam item parsed from the search page."""

    app_id: int | None
    title: str
    discount_percent: int
    original_price: str
    final_price: str
    url: str


class SteamDiscountHTMLParser(HTMLParser):
    """Extract discounted app rows from Steam's search results HTML."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.discounts: list[Discount] = []
        self._current: dict[str, object] | None = None
        self._stack: list[set[str]] = []
        self._capture: str | None = None
        self._text_parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr = dict(attrs)
        classes = set((attr.get("class") or "").split())
        self._stack.append(classes)

        if tag == "a" and "search_result_row" in classes:
            app_id = self._parse_int(attr.get("data-ds-appid") or attr.get("data-ds-bundleid"))
            self._current = {
                "app_id": app_id,
                "title": "",
                "discount_percent": 0,
                "original_price": "",
                "final_price": "",
                "url": attr.get("href") or "",
            }
            return

        if self._current is None:
            return

        if "title" in classes:
            self._start_capture("title")
        elif "discount_pct" in classes:
            self._start_capture("discount_percent")
        elif "discount_original_price" in classes:
            self._start_capture("original_price")
        elif "discount_final_price" in classes:
            self._start_capture("final_price")

    def handle_data(self, data: str) -> None:
        if self._capture is not None:
            self._text_parts.append(data)

    def handle_endtag(self, tag: str) -> None:
        if self._capture is not None:
            value = html.unescape(" ".join("".join(self._text_parts).split()))
            if self._capture == "discount_percent":
                assert self._current is not None
                self._current[self._capture] = self._parse_discount(value)
            else:
                assert self._current is not None
                self._current[self._capture] = value
            self._capture = None
            self._text_parts = []

        classes = self._stack.pop() if self._stack else set()
        if tag == "a" and "search_result_row" in classes and self._current is not None:
            discount = self._build_discount(self._current)
            if discount is not None:
                self.discounts.append(discount)
            self._current = None

    def _start_capture(self, field: str) -> None:
        self._capture = field
        self._text_parts = []

    @staticmethod
    def _parse_int(value: str | None) -> int | None:
        if not value:
            return None
        first = value.split(",", 1)[0]
        return int(first) if first.isdigit() else None

    @staticmethod
    def _parse_discount(value: str) -> int:
        digits = "".join(ch for ch in value if ch.isdigit())
        return int(digits) if digits else 0

    @staticmethod
    def _build_discount(data: dict[str, object]) -> Discount | None:
        title = str(data.get("title") or "").strip()
        discount_percent = int(data.get("discount_percent") or 0)
        if not title or discount_percent <= 0:
            return None
        return Discount(
            app_id=data.get("app_id") if isinstance(data.get("app_id"), int) else None,
            title=title,
            discount_percent=discount_percent,
            original_price=str(data.get("original_price") or "").strip(),
            final_price=str(data.get("final_price") or "").strip(),
            url=str(data.get("url") or "").strip(),
        )


def build_search_url(country: str, language: str, count: int, start: int = 0) -> str:
    """Build a Steam search URL that returns discounted items as JSON."""

    query = urllib.parse.urlencode(
        {
            "query": "",
            "start": start,
            "count": count,
            "dynamic_data": "",
            "sort_by": "_ASC",
            "specials": 1,
            "infinite": 1,
            "cc": country,
            "l": language,
        }
    )
    return f"{STEAM_SEARCH_URL}?{query}"


def fetch_discounts(country: str = "US", language: str = "english", limit: int = 50) -> list[Discount]:
    """Fetch current Steam discounts."""

    url = build_search_url(country=country, language=language, count=limit)
    request = urllib.request.Request(url, headers={"User-Agent": "steam-discounts-parser/1.0"})
    with urllib.request.urlopen(request, timeout=20) as response:
        payload = json.loads(response.read().decode("utf-8"))

    parser = SteamDiscountHTMLParser()
    parser.feed(payload.get("results_html", ""))
    return parser.discounts[:limit]


def write_json(discounts: Iterable[Discount], output: TextIO) -> None:
    json.dump([asdict(discount) for discount in discounts], output, ensure_ascii=False, indent=2)
    output.write("\n")


def write_csv(discounts: Iterable[Discount], output: TextIO) -> None:
    writer = csv.DictWriter(output, fieldnames=["app_id", "title", "discount_percent", "original_price", "final_price", "url"])
    writer.writeheader()
    for discount in discounts:
        writer.writerow(asdict(discount))


def write_table(discounts: Iterable[Discount], output: TextIO) -> None:
    rows = list(discounts)
    if not rows:
        output.write("No discounted games found.\n")
        return

    output.write(f"{'%':>4}  {'Final':>12}  {'Original':>12}  Title\n")
    output.write("-" * 80 + "\n")
    for item in rows:
        output.write(f"{item.discount_percent:>3}%  {item.final_price:>12}  {item.original_price:>12}  {item.title}\n")


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Parse current Steam discounts.")
    parser.add_argument("--country", default="US", help="Steam country code for prices, e.g. US, DE, RU")
    parser.add_argument("--language", default="english", help="Steam interface language")
    parser.add_argument("--limit", type=int, default=50, help="Maximum number of discounts to print")
    parser.add_argument("--format", choices=("table", "json", "csv"), default="table", help="Output format")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    try:
        discounts = fetch_discounts(country=args.country, language=args.language, limit=args.limit)
    except (OSError, urllib.error.URLError, json.JSONDecodeError) as error:
        print(f"Failed to fetch Steam discounts: {error}", file=sys.stderr)
        return 1
    if args.format == "json":
        write_json(discounts, sys.stdout)
    elif args.format == "csv":
        write_csv(discounts, sys.stdout)
    else:
        write_table(discounts, sys.stdout)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
