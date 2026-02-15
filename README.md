# PubMed Fetcher 🧬

Fetch papers from PubMed/NCBI without login or API keys.

An [OpenClaw](https://github.com/openclaw/openclaw) skill. Zero dependencies, zero configuration.

## What It Can Fetch

| Content | Support |
|---------|---------|
| Paper metadata | ✅ Title, authors, journal, date |
| Abstracts | ✅ Full abstract text |
| Search results | ✅ Query by keywords |
| Date filtering | ✅ Filter by publication date |
| Paper details | ✅ DOI, PMID, PMCID |
| Markdown export | ✅ Export to `.md` files |

## Quick Start

```bash
# Search papers
python3 scripts/fetch_pubmed.py --search "Mendelian randomization diabetes" --max 10

# Fetch by PMID
python3 scripts/fetch_pubmed.py --pmid 38012345

# Date filtering
python3 scripts/fetch_pubmed.py --search "COVID-19" --from-date 2024/01/01

# Export to Markdown
python3 scripts/fetch_pubmed.py --search "cardiovascular" --max 5 --markdown output.md

# Pretty JSON
python3 scripts/fetch_pubmed.py --search "diabetes" --max 5 --pretty

# Human readable
python3 scripts/fetch_pubmed.py --pmid 38012345 --text-only
```

## Requirements

- Python 3.7+
- That's it. No packages, no API keys, no login.

## How It Works

Uses [NCBI E-utilities](https://www.ncbi.nlm.nih.gov/books/NBK25501/) public API to search and fetch PubMed data.

## Date Filtering

```bash
# Year only
--from-date 2024

# Year and month
--from-date 2024/01 --to-date 2024/06

# Full date
--from-date 2024/01/01 --to-date 2024/03/31
```

## Limitations

- Rate limited (max 3 requests/second without API key)
- Cannot fetch full text (only abstracts)
- Depends on NCBI service availability

## License

MIT
