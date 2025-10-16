"""Caching utilities for search results."""

import json
import hashlib
from pathlib import Path
from typing import Optional, Dict, Any
from datetime import datetime, timedelta


class SearchCache:
    """Simple file-based cache for search results."""
    
    def __init__(self, cache_dir: str = ".cache", ttl_hours: int = 24):
        """Initialize cache.
        
        Args:
            cache_dir: Directory for cache files
            ttl_hours: Time-to-live in hours
        """
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)
        self.ttl = timedelta(hours=ttl_hours)
    
    def _get_cache_key(self, query: str) -> str:
        """Generate cache key from query.
        
        Args:
            query: Search query
            
        Returns:
            Cache key (hash)
        """
        return hashlib.md5(query.encode()).hexdigest()
    
    def _get_cache_path(self, key: str) -> Path:
        """Get cache file path.
        
        Args:
            key: Cache key
            
        Returns:
            Path to cache file
        """
        return self.cache_dir / f"{key}.json"
    
    def get(self, query: str) -> Optional[Dict[str, Any]]:
        """Get cached results for query.
        
        Args:
            query: Search query
            
        Returns:
            Cached results or None if not found/expired
        """
        key = self._get_cache_key(query)
        cache_path = self._get_cache_path(key)
        
        if not cache_path.exists():
            return None
        
        try:
            with open(cache_path, 'r') as f:
                cached_data = json.load(f)
            
            # Check expiration
            cached_time = datetime.fromisoformat(cached_data['timestamp'])
            if datetime.now() - cached_time > self.ttl:
                # Expired, delete cache
                cache_path.unlink()
                return None
            
            return cached_data['results']
            
        except Exception as e:
            print(f"Cache read error: {e}")
            return None
    
    def set(self, query: str, results: Dict[str, Any]):
        """Cache search results.
        
        Args:
            query: Search query
            results: Search results to cache
        """
        key = self._get_cache_key(query)
        cache_path = self._get_cache_path(key)
        
        try:
            cache_data = {
                'query': query,
                'timestamp': datetime.now().isoformat(),
                'results': results,
            }
            
            with open(cache_path, 'w') as f:
                json.dump(cache_data, f)
                
        except Exception as e:
            print(f"Cache write error: {e}")
    
    def clear(self):
        """Clear all cached data."""
        for cache_file in self.cache_dir.glob("*.json"):
            cache_file.unlink()
    
    def clear_expired(self):
        """Clear expired cache entries."""
        now = datetime.now()
        
        for cache_file in self.cache_dir.glob("*.json"):
            try:
                with open(cache_file, 'r') as f:
                    cached_data = json.load(f)
                
                cached_time = datetime.fromisoformat(cached_data['timestamp'])
                if now - cached_time > self.ttl:
                    cache_file.unlink()
                    
            except Exception:
                # If error reading, delete the file
                cache_file.unlink()


# Global cache instance - will be initialized with settings
search_cache = None

def initialize_cache():
    """Initialize cache with settings."""
    global search_cache
    from config.settings import settings
    search_cache = SearchCache(
        cache_dir=settings.cache_dir,
        ttl_hours=settings.cache_ttl_hours
    )

# Initialize cache on import
initialize_cache()