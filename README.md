# Steam Discounts Parser

A small Python CLI that parses current Steam discounts and prints them as a table, JSON, or CSV.

## Usage

```bash
python3 steam_discounts.py --limit 20 --country US --format table
python3 steam_discounts.py --limit 20 --country DE --format json
python3 steam_discounts.py --limit 20 --format csv > discounts.csv
```

The program uses Steam's public search results endpoint, requests only discounted items, and parses the returned HTML from the JSON response. It has no third-party dependencies.

## Tests

```bash
python3 -m unittest discover -s tests
```
