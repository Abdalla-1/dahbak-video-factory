# Gold Research Engine — first implementation

## What is now implemented

`scripts/validate_research.py` validates normalized evidence records before they are used to draft a Dahbak video. It uses only Python's standard library and makes no network requests.

Run it with:

```bash
python scripts/validate_research.py path/to/evidence.json
```

Run its offline tests with:

```bash
python -m unittest scripts/test_research_validator.py -v
```

## Record format

Input must be a non-empty JSON array. Every record requires:

- `title`, `url` (HTTPS), `publisher`
- `published_at` and `collected_at` as timezone-aware ISO-8601 timestamps
- `kind` and `confidence` (`high`, `medium`, or `low`)

Price records (`gold_price`, `exchange_rate`, `market_data`) additionally require a positive `value`, `currency`, `unit`, and `observed_at`.

Gold-price records additionally require:
- `karat`: 18, 21, or 24
- `market`: `Egypt` or `Global`
- For Egypt, `price_type`: `buy`, `sell`, or `indicative`

High-confidence records must include `methodology`. This prevents a bare number from being treated as a fully sourced fact.

## Important limits

- Validation checks metadata and consistency, not the truth of a publisher's claim.
- It does not scrape sites, bypass access controls, or make a source authoritative.
- Do not use a scraped page as a live quote unless the page exposes a clear observation/update timestamp.
- For Egyptian retail prices, cross-check independent sources and clearly distinguish indicative prices from dealer/shop quotes and workmanship.
- Record source license/terms and attribution before using copied text, photos, or other media.
- The approved human review remains mandatory before a financial claim enters a published script.

## Next integration stage

Add source adapters only after a specific permitted feed/API is selected and its schema, terms, timestamp semantics, and stability are tested. Prefer official APIs or RSS/Atom feeds and HTTPX. Use Scrapling only for pages that cannot provide the needed data in a documented feed/API. Use Playwright only when essential page data is rendered client-side. Keep each adapter read-only, domain-allowlisted, rate-limited, and unable to submit forms or alter accounts.
