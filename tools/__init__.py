"""Research Tools.

This package contains tools for web research:

- SearchEngine: Tavily-based web search with parallel query support
- SearchCache: File-based caching system for search results
- WebScraper: Advanced web scraping for deeper content extraction

Usage:
    from tools import search_engine, search_cache, web_scraper
    
    # Search with caching
    cached_results = search_cache.get(query)
    if not cached_results:
        results = await search_engine.search(query)
        search_cache.set(query, results)
    
    # Scrape additional content
    scraped = await web_scraper.scrape_url(url)
"""

from .search import search_engine
from .cache import search_cache
from .scraper import web_scraper

__all__ = [
    "search_engine",
    "search_cache",
    "web_scraper",
]

__version__ = "1.0.0"