"""v27 Research & Analysis: search, statistics, viz, citations."""
from .search import build_arxiv_query_url
from .analysis import summary_stats, pearson_correlation
from .visualization import trend_label
from .citation import format_citation

__all__ = ["build_arxiv_query_url", "summary_stats", "pearson_correlation", "trend_label", "format_citation"]
