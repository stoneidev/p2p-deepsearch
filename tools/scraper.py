"""Web scraping utilities for deeper content extraction."""

import aiohttp
from bs4 import BeautifulSoup
from typing import Dict, Any, Optional
import asyncio


class WebScraper:
    """Scraper for extracting content from web pages."""
    
    def __init__(self, timeout: int = 30):
        """Initialize scraper.
        
        Args:
            timeout: Request timeout in seconds
        """
        self.timeout = aiohttp.ClientTimeout(total=timeout)
        
    async def scrape_url(self, url: str) -> Optional[Dict[str, Any]]:
        """Scrape content from a URL.
        
        Args:
            url: URL to scrape
            
        Returns:
            Scraped content or None if failed
        """
        try:
            async with aiohttp.ClientSession(timeout=self.timeout) as session:
                async with session.get(url) as response:
                    if response.status != 200:
                        return None
                    
                    html = await response.text()
                    soup = BeautifulSoup(html, 'html.parser')
                    
                    # Extract main content
                    content = self._extract_content(soup)
                    
                    # Extract metadata
                    metadata = self._extract_metadata(soup)
                    
                    return {
                        'url': url,
                        'title': metadata.get('title', ''),
                        'content': content,
                        'metadata': metadata,
                    }
                    
        except Exception as e:
            print(f"Scraping error for {url}: {e}")
            return None
    
    async def scrape_multiple(self, urls: list[str]) -> list[Dict[str, Any]]:
        """Scrape multiple URLs concurrently.
        
        Args:
            urls: List of URLs to scrape
            
        Returns:
            List of scraped contents
        """
        tasks = [self.scrape_url(url) for url in urls]
        results = await asyncio.gather(*tasks)
        
        # Filter out None results
        return [r for r in results if r is not None]
    
    def _extract_content(self, soup: BeautifulSoup) -> str:
        """Extract main content from HTML.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            Extracted text content
        """
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()
        
        # Try to find main content areas
        main_content = (
            soup.find('main') or
            soup.find('article') or
            soup.find('div', class_='content') or
            soup.find('div', id='content') or
            soup.body
        )
        
        if main_content:
            text = main_content.get_text(separator='\n', strip=True)
        else:
            text = soup.get_text(separator='\n', strip=True)
        
        # Clean up excessive whitespace
        lines = [line.strip() for line in text.split('\n')]
        lines = [line for line in lines if line]
        
        return '\n'.join(lines)
    
    def _extract_metadata(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Extract metadata from HTML.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            Metadata dictionary
        """
        metadata = {}
        
        # Title
        title_tag = soup.find('title')
        if title_tag:
            metadata['title'] = title_tag.text.strip()
        
        # Meta description
        desc_tag = soup.find('meta', attrs={'name': 'description'})
        if desc_tag and desc_tag.get('content'):
            metadata['description'] = desc_tag['content'].strip()
        
        # Author
        author_tag = soup.find('meta', attrs={'name': 'author'})
        if author_tag and author_tag.get('content'):
            metadata['author'] = author_tag['content'].strip()
        
        # Publication date
        date_tag = (
            soup.find('meta', attrs={'property': 'article:published_time'}) or
            soup.find('meta', attrs={'name': 'date'})
        )
        if date_tag and date_tag.get('content'):
            metadata['published_date'] = date_tag['content'].strip()
        
        # Keywords
        keywords_tag = soup.find('meta', attrs={'name': 'keywords'})
        if keywords_tag and keywords_tag.get('content'):
            metadata['keywords'] = keywords_tag['content'].strip()
        
        return metadata


# Global scraper instance
web_scraper = WebScraper()