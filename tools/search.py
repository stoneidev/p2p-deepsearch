"""Search tools for web research."""

import asyncio
from typing import List, Dict, Any
from tavily import TavilyClient
from config.settings import settings
from .cache import search_cache


class SearchEngine:
    """Wrapper for search functionality with caching."""
    
    def __init__(self):
        """Initialize search client."""
        self.client = TavilyClient(api_key=settings.tavily_api_key)
        self.cache_stats = {"hits": 0, "misses": 0}
        
    async def search(
        self,
        query: str,
        max_results: int = None,
        search_depth: str = None,
    ) -> List[Dict[str, Any]]:
        """Perform web search with caching.
        
        Args:
            query: Search query
            max_results: Maximum number of results
            search_depth: Search depth (basic/advanced)
            
        Returns:
            List of search results
        """
        max_results = max_results or settings.max_search_results
        search_depth = search_depth or settings.research_depth
        
        # Check cache first if enabled
        if settings.cache_enabled:
            cached_results = search_cache.get(query)
            if cached_results is not None:
                self.cache_stats["hits"] += 1
                print(f"🎯 Cache hit for query: {query[:50]}...")
                return cached_results
            else:
                self.cache_stats["misses"] += 1
        
        # Map research_depth to Tavily API values
        depth_mapping = {
            "shallow": "basic",
            "medium": "basic", 
            "deep": "advanced"
        }
        search_depth = depth_mapping.get(search_depth, "advanced")
        
        try:
            print(f"🔍 Searching: {query[:50]}...")
            # Run search in executor to avoid blocking
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None,
                lambda: self.client.search(
                    query=query,
                    max_results=max_results,
                    search_depth=search_depth,
                    include_raw_content=True,
                )
            )
            
            formatted_results = self._format_results(result.get("results", []))
            
            # Cache results if enabled
            if settings.cache_enabled:
                search_cache.set(query, formatted_results)
                print(f"💾 Cached results for query: {query[:50]}...")
            
            return formatted_results
            
        except Exception as e:
            print(f"Search error: {e}")
            return []
    
    async def search_multiple(
        self,
        queries: List[str],
        max_results: int = None,
    ) -> List[Dict[str, Any]]:
        """Perform multiple searches concurrently with caching.
        
        Args:
            queries: List of search queries
            max_results: Maximum results per query
            
        Returns:
            Combined list of search results
        """
        print(f"🔍 Performing {len(queries)} searches concurrently...")
        
        # Check cache for each query first
        cached_queries = []
        uncached_queries = []
        
        if settings.cache_enabled:
            for query in queries:
                cached_results = search_cache.get(query)
                if cached_results is not None:
                    cached_queries.append((query, cached_results))
                else:
                    uncached_queries.append(query)
        else:
            uncached_queries = queries
        
        # Process cached results
        all_results = []
        seen_urls = set()
        
        for query, cached_results in cached_queries:
            print(f"🎯 Cache hit for: {query[:50]}...")
            for result in cached_results:
                url = result.get("url", "")
                if url and url not in seen_urls:
                    all_results.append(result)
                    seen_urls.add(url)
        
        # Process uncached queries concurrently
        if uncached_queries:
            tasks = [
                self.search(query, max_results)
                for query in uncached_queries
            ]
            
            results = await asyncio.gather(*tasks)
            
            # Flatten and deduplicate results
            for result_list in results:
                for result in result_list:
                    url = result.get("url", "")
                    if url and url not in seen_urls:
                        all_results.append(result)
                        seen_urls.add(url)
        
        print(f"✅ Found {len(all_results)} unique results from {len(queries)} queries")
        return all_results
    
    def _format_results(self, results: List[Dict]) -> List[Dict[str, Any]]:
        """Format search results.
        
        Args:
            results: Raw search results
            
        Returns:
            Formatted results
        """
        formatted = []
        
        for result in results:
            formatted.append({
                "title": result.get("title", ""),
                "url": result.get("url", ""),
                "content": result.get("content", ""),
                "raw_content": result.get("raw_content", ""),
                "score": result.get("score", 0.0),
            })
        
        return formatted
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics.
        
        Returns:
            Dictionary with cache hit/miss statistics
        """
        total = self.cache_stats["hits"] + self.cache_stats["misses"]
        hit_rate = (self.cache_stats["hits"] / total * 100) if total > 0 else 0
        
        return {
            "hits": self.cache_stats["hits"],
            "misses": self.cache_stats["misses"],
            "total": total,
            "hit_rate": round(hit_rate, 2)
        }
    
    def clear_cache(self):
        """Clear search cache."""
        if settings.cache_enabled:
            search_cache.clear()
            print("🗑️  Search cache cleared")
    
    def clear_expired_cache(self):
        """Clear expired cache entries."""
        if settings.cache_enabled:
            search_cache.clear_expired()
            print("🧹 Expired cache entries cleared")


# Global search engine instance
search_engine = SearchEngine()