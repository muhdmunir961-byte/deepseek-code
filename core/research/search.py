#!/usr/bin/env python3
"""search.py — arXiv API query URL builder."""

from urllib.parse import quote_plus


def build_arxiv_query_url(query: str, max_results: int = 10) -> str:
    return f"https://export.arxiv.org/api/query?search_query=all:{quote_plus(query)}&max_results={int(max_results)}"
