#!/usr/bin/env python3
"""
PubMed paper fetcher - Zero dependencies, zero configuration.
Uses NCBI E-utilities API to search and fetch papers.

Features:
- Search by keywords
- Fetch by PMID
- Date filtering (from/to date)
- Export to Markdown
- JSON/Text output
"""

import argparse
import json
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
from typing import List, Dict, Optional, Any
from datetime import datetime


NCBI_BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
TOOL_NAME = "pubmed-fetcher"
EMAIL = "user@example.com"  # Replace with your email for NCBI tracking


def fetch_json(url: str) -> Dict[str, Any]:
    """Fetch JSON from URL using stdlib only."""
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": f"{TOOL_NAME} (mailto:{EMAIL})",
            "Accept": "application/json"
        }
    )
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.loads(response.read().decode('utf-8'))


def fetch_xml(url: str) -> ET.Element:
    """Fetch XML from URL and parse it."""
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": f"{TOOL_NAME} (mailto:{EMAIL})",
            "Accept": "application/xml"
        }
    )
    with urllib.request.urlopen(req, timeout=30) as response:
        return ET.fromstring(response.read())


def build_date_filter(from_date: Optional[str] = None, to_date: Optional[str] = None) -> str:
    """Build PubMed date filter query string."""
    filters = []
    
    if from_date:
        # Validate format
        try:
            datetime.strptime(from_date, "%Y/%m/%d")
            filters.append(f"{from_date}[PDAT]")
        except ValueError:
            try:
                datetime.strptime(from_date, "%Y/%m")
                filters.append(f"{from_date}[PDAT]")
            except ValueError:
                try:
                    datetime.strptime(from_date, "%Y")
                    filters.append(f"{from_date}[PDAT]")
                except ValueError:
                    raise ValueError(f"Invalid date format: {from_date}. Use YYYY/MM/DD, YYYY/MM, or YYYY")
    
    if to_date:
        try:
            datetime.strptime(to_date, "%Y/%m/%d")
            filters.append(f"{to_date}[PDAT]")
        except ValueError:
            try:
                datetime.strptime(to_date, "%Y/%m")
                filters.append(f"{to_date}[PDAT]")
            except ValueError:
                try:
                    datetime.strptime(to_date, "%Y")
                    filters.append(f"{to_date}[PDAT]")
                except ValueError:
                    raise ValueError(f"Invalid date format: {to_date}. Use YYYY/MM/DD, YYYY/MM, or YYYY")
    
    if len(filters) == 2:
        return f"({filters[0]} : {filters[1]})"
    elif len(filters) == 1:
        return filters[0]
    return ""


def search_pubmed(
    query: str, 
    max_results: int = 10,
    from_date: Optional[str] = None,
    to_date: Optional[str] = None
) -> Dict[str, Any]:
    """Search PubMed by keywords with optional date filter."""
    # Build query with date filter
    full_query = query
    date_filter = build_date_filter(from_date, to_date)
    if date_filter:
        full_query = f"({query}) AND {date_filter}"
    
    # Step 1: ESearch to get PMIDs
    search_url = (
        f"{NCBI_BASE}/esearch.fcgi"
        f"?db=pubmed"
        f"&term={urllib.parse.quote(full_query)}"
        f"&retmax={max_results}"
        f"&sort=date"
        f"&retmode=json"
    )
    
    search_data = fetch_json(search_url)
    idlist = search_data.get("esearchresult", {}).get("idlist", [])
    
    if not idlist:
        return {
            "query": query,
            "date_filter": date_filter if date_filter else None,
            "count": 0,
            "papers": []
        }
    
    # Step 2: EFetch to get details
    papers = fetch_papers_batch(idlist)
    
    return {
        "query": query,
        "date_filter": date_filter if date_filter else None,
        "from_date": from_date,
        "to_date": to_date,
        "count": len(papers),
        "papers": papers
    }


def fetch_papers_batch(pmids: List[str]) -> List[Dict[str, Any]]:
    """Fetch details for multiple papers."""
    if not pmids:
        return []
    
    ids = ",".join(pmids)
    
    # Fetch summary data
    summary_url = (
        f"{NCBI_BASE}/esummary.fcgi"
        f"?db=pubmed"
        f"&id={ids}"
        f"&retmode=json"
    )
    
    summary_data = fetch_json(summary_url)
    result = summary_data.get("result", {})
    
    papers = []
    for pmid in pmids:
        if pmid in result and pmid != "uids":
            papers.append(parse_paper_summary(pmid, result[pmid]))
    
    return papers


def fetch_paper(pmid: str) -> Optional[Dict[str, Any]]:
    """Fetch single paper by PMID."""
    results = fetch_papers_batch([pmid])
    return results[0] if results else None


def parse_paper_summary(pmid: str, data: Dict[str, Any]) -> Dict[str, Any]:
    """Parse paper data from ESummary result."""
    # Extract authors
    authors = []
    for author in data.get("authors", []):
        name = author.get("name", "")
        if name:
            authors.append(name)
    
    # Get abstract via EFetch
    abstract = fetch_abstract(pmid)
    
    # Parse article identifiers
    articleids = data.get("articleids", [])
    doi = None
    pmcid = None
    for aid in articleids:
        if aid.get("idtype") == "doi":
            doi = aid.get("value")
        elif aid.get("idtype") == "pmcid":
            pmcid = aid.get("value")
    
    # Parse publication date
    pubdate = data.get("pubdate", "")
    year = None
    if pubdate:
        year_match = pubdate.split()[0]
        if year_match.isdigit():
            year = int(year_match)
    
    return {
        "pmid": pmid,
        "title": data.get("title", "").rstrip("."),
        "abstract": abstract,
        "authors": authors,
        "journal": data.get("fulljournalname", data.get("source", "")),
        "year": year,
        "pubdate": pubdate,
        "doi": doi,
        "pmcid": pmcid,
        "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"
    }


def fetch_abstract(pmid: str) -> str:
    """Fetch abstract text for a paper."""
    try:
        fetch_url = (
            f"{NCBI_BASE}/efetch.fcgi"
            f"?db=pubmed"
            f"&id={pmid}"
            f"&retmode=xml"
        )
        
        root = fetch_xml(fetch_url)
        
        # Navigate XML to find abstract
        for article in root.findall(".//PubmedArticle"):
            for abstract in article.findall(".//Abstract"):
                texts = []
                for text in abstract.findall("AbstractText"):
                    label = text.get("Label", "")
                    content = (text.text or "").strip()
                    if content:
                        if label:
                            texts.append(f"{label}: {content}")
                        else:
                            texts.append(content)
                return " ".join(texts)
        
        return ""
    except Exception:
        return ""


def format_paper_text(paper: Dict[str, Any]) -> str:
    """Format paper for human-readable output."""
    lines = []
    lines.append(f"📄 {paper['title']}")
    lines.append("")
    
    if paper.get('authors'):
        authors_str = ", ".join(paper['authors'][:5])
        if len(paper['authors']) > 5:
            authors_str += f" et al. ({len(paper['authors'])} authors)"
        lines.append(f"👥 {authors_str}")
    
    if paper.get('journal'):
        lines.append(f"📚 {paper['journal']}")
    
    if paper.get('year'):
        lines.append(f"📅 {paper['year']}")
    
    if paper.get('doi'):
        lines.append(f"🔗 DOI: {paper['doi']}")
    
    lines.append(f"🆔 PMID: {paper['pmid']}")
    
    if paper.get('pmcid'):
        lines.append(f"📋 PMCID: {paper['pmcid']}")
    
    if paper.get('abstract'):
        lines.append("")
        lines.append("📝 Abstract:")
        lines.append(paper['abstract'])
    
    lines.append("")
    lines.append(f"URL: {paper['url']}")
    
    return "\n".join(lines)


def export_to_markdown(data: Dict[str, Any], output_file: Optional[str] = None) -> str:
    """Export search results to Markdown format."""
    lines = []
    
    # Header
    lines.append("# PubMed Search Results")
    lines.append("")
    lines.append(f"**Query:** {data.get('query', 'N/A')}")
    
    if data.get('date_filter'):
        lines.append(f"**Date Filter:** {data['date_filter']}")
    
    if data.get('from_date'):
        lines.append(f"**From:** {data['from_date']}")
    if data.get('to_date'):
        lines.append(f"**To:** {data['to_date']}")
    
    lines.append(f"**Total Results:** {data.get('count', 0)}")
    lines.append(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append("")
    lines.append("---")
    lines.append("")
    
    # Papers
    for i, paper in enumerate(data.get('papers', []), 1):
        lines.append(f"## {i}. {paper.get('title', 'Untitled')}")
        lines.append("")
        
        if paper.get('authors'):
            authors_str = ", ".join(paper['authors'])
            lines.append(f"**Authors:** {authors_str}")
        
        if paper.get('journal'):
            lines.append(f"**Journal:** {paper['journal']}")
        
        if paper.get('year'):
            lines.append(f"**Year:** {paper['year']}")
        
        if paper.get('doi'):
            lines.append(f"**DOI:** [{paper['doi']}](https://doi.org/{paper['doi']})")
        
        lines.append(f"**PMID:** [{paper['pmid']}]({paper['url']})")
        
        if paper.get('pmcid'):
            lines.append(f"**PMCID:** {paper['pmcid']}")
        
        if paper.get('abstract'):
            lines.append("")
            lines.append("### Abstract")
            lines.append("")
            lines.append(paper['abstract'])
        
        lines.append("")
        lines.append("---")
        lines.append("")
    
    markdown_content = "\n".join(lines)
    
    if output_file:
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(markdown_content)
        return f"Markdown exported to: {output_file}"
    
    return markdown_content


def main():
    parser = argparse.ArgumentParser(
        description="Fetch PubMed papers without API keys"
    )
    parser.add_argument(
        "--search", "-s",
        help="Search query (e.g., 'Mendelian randomization diabetes')"
    )
    parser.add_argument(
        "--pmid", "-p",
        help="Fetch single paper by PMID"
    )
    parser.add_argument(
        "--max", "-m",
        type=int,
        default=10,
        help="Maximum results for search (default: 10)"
    )
    parser.add_argument(
        "--from-date",
        help="Start date filter (YYYY/MM/DD, YYYY/MM, or YYYY)"
    )
    parser.add_argument(
        "--to-date",
        help="End date filter (YYYY/MM/DD, YYYY/MM, or YYYY)"
    )
    parser.add_argument(
        "--pretty",
        action="store_true",
        help="Pretty-print JSON output"
    )
    parser.add_argument(
        "--text-only",
        action="store_true",
        help="Human-readable text output"
    )
    parser.add_argument(
        "--markdown", "-md",
        metavar="FILE",
        help="Export results to Markdown file"
    )
    parser.add_argument(
        "--stdout-md",
        action="store_true",
        help="Output Markdown to stdout (no file)"
    )
    
    args = parser.parse_args()
    
    if args.pmid:
        result = fetch_paper(args.pmid)
        if not result:
            print(f"Paper not found: {args.pmid}")
            return 1
        
        if args.text_only:
            print(format_paper_text(result))
        elif args.markdown:
            wrapper = {
                "query": f"PMID:{args.pmid}",
                "count": 1,
                "papers": [result]
            }
            print(export_to_markdown(wrapper, args.markdown))
        elif args.stdout_md:
            wrapper = {
                "query": f"PMID:{args.pmid}",
                "count": 1,
                "papers": [result]
            }
            print(export_to_markdown(wrapper))
        else:
            print(json.dumps(result, indent=2 if args.pretty else None, ensure_ascii=False))
    
    elif args.search:
        result = search_pubmed(
            args.search, 
            max_results=args.max,
            from_date=args.from_date,
            to_date=args.to_date
        )
        
        if args.markdown:
            print(export_to_markdown(result, args.markdown))
        elif args.stdout_md:
            print(export_to_markdown(result))
        elif args.text_only:
            print(f"🔍 Search: {result['query']}")
            if result.get('date_filter'):
                print(f"📅 Date Filter: {result['date_filter']}")
            print(f"📊 Found: {result['count']} papers\n")
            for i, paper in enumerate(result['papers'], 1):
                print(f"--- Paper {i} ---")
                print(format_paper_text(paper))
                print()
        else:
            print(json.dumps(result, indent=2 if args.pretty else None, ensure_ascii=False))
    
    else:
        parser.print_help()
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())
