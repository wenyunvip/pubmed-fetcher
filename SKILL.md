---
name: pubmed-fetcher
description: >
  Fetch PubMed papers and abstracts without API keys.
  Search by keywords, fetch abstracts, get paper details.
  Date filtering and Markdown export supported.
  Zero dependencies, zero configuration.
---

# PubMed Fetcher 🧬

Fetch papers from PubMed/NCBI without authentication. Uses NCBI E-utilities API.

## What It Can Fetch

| Content Type | Support |
|-------------|---------|
| Paper metadata | ✅ Title, authors, journal, date |
| Abstracts | ✅ Full abstract text |
| Search results | ✅ Query by keywords |
| Date filtering | ✅ Filter by publication date |
| Paper details | ✅ DOI, PMID, PMCID |
| Markdown export | ✅ Export to `.md` files |

## Usage

### CLI

```bash
# Search papers
python3 scripts/fetch_pubmed.py --search "Mendelian randomization diabetes" --max 10

# Fetch by PMID
python3 scripts/fetch_pubmed.py --pmid 38012345

# Date filtering (YYYY/MM/DD, YYYY/MM, or YYYY)
python3 scripts/fetch_pubmed.py --search "COVID-19" --from-date 2024/01/01 --max 20

# Export to Markdown file
python3 scripts/fetch_pubmed.py --search "cardiovascular disease" --max 5 --markdown output.md

# Pretty JSON
python3 scripts/fetch_pubmed.py --search "diabetes" --max 5 --pretty

# Text only (human readable)
python3 scripts/fetch_pubmed.py --pmid 38012345 --text-only

# Markdown to stdout
python3 scripts/fetch_pubmed.py --search "MR analysis" --stdout-md
```

### From Agent Code

```python
from scripts.fetch_pubmed import search_pubmed, fetch_paper

# Search papers
results = search_pubmed("Mendelian randomization", max_results=10)
for paper in results["papers"]:
    print(f"{paper['title']} ({paper['year']})")

# Search with date filter
results = search_pubmed(
    "diabetes",
    max_results=20,
    from_date="2024/01/01",
    to_date="2024/12/31"
)

# Fetch single paper
details = fetch_paper("38012345")
print(details["abstract"])
print(details["authors"])
```

## Date Filtering

Use `--from-date` and `--to-date` to filter by publication date:

```bash
# Papers from 2024 onwards
--from-date 2024

# Papers from Jan 2024 to Jun 2024
--from-date 2024/01 --to-date 2024/06

# Papers from specific date range
--from-date 2024/01/01 --to-date 2024/03/31
```

Supported formats:
- `YYYY` - Year only
- `YYYY/MM` - Year and month
- `YYYY/MM/DD` - Full date

## Output Formats

### JSON
```json
{
  "query": "Mendelian randomization diabetes",
  "date_filter": "(2024/01/01[PDAT] : 2024/12/31[PDAT])",
  "from_date": "2024/01/01",
  "to_date": "2024/12/31",
  "count": 2,
  "papers": [
    {
      "pmid": "38012345",
      "title": "Causal relationships between...",
      "abstract": "Full abstract text...",
      "authors": ["Smith J", "Doe A"],
      "journal": "Diabetes Care",
      "year": 2024,
      "pubdate": "2024 Jan 15",
      "doi": "10.2337/dc24-1234",
      "pmcid": "PMC1234567",
      "url": "https://pubmed.ncbi.nlm.nih.gov/38012345/"
    }
  ]
}
```

### Markdown
```markdown
# PubMed Search Results

**Query:** Mendelian randomization diabetes
**Date Filter:** (2024/01/01[PDAT] : 2024/12/31[PDAT])
**Total Results:** 2

---

## 1. Causal relationships between...

**Authors:** Smith J, Doe A
**Journal:** Diabetes Care
**Year:** 2024
**DOI:** [10.2337/dc24-1234](https://doi.org/10.2337/dc24-1234)
**PMID:** [38012345](https://pubmed.ncbi.nlm.nih.gov/38012345/)

### Abstract
Full abstract text...
```

## Requirements

- Python 3.7+
- No external packages (stdlib only)
- No API keys
- No login required

## How It Works

Uses [NCBI E-utilities](https://www.ncbi.nlm.nih.gov/books/NBK25501/) public API (`eutils.ncbi.nlm.nih.gov`) to search and fetch PubMed data.

## Limitations

- Rate limited (max 3 requests/second without API key)
- Cannot fetch full text (only abstracts)
- Depends on NCBI service availability

## File Structure

```
skills/pubmed-fetcher/
├── SKILL.md              (this file)
└── scripts/
    └── fetch_pubmed.py   (single file, zero deps)
```

## License

MIT
