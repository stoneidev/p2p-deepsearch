"""Helper utilities."""

import re
from typing import List, Dict, Any
from datetime import datetime


def clean_text(text: str) -> str:
    """Clean and normalize text.
    
    Args:
        text: Raw text
        
    Returns:
        Cleaned text
    """
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Remove special characters
    text = re.sub(r'[^\w\s\-.,!?:;()\[\]"\']', '', text)
    
    return text.strip()


def extract_citations(text: str) -> List[Dict[str, str]]:
    """Extract citations from markdown text.
    
    Args:
        text: Markdown text with citations
        
    Returns:
        List of citation dictionaries
    """
    # Pattern: [Title](URL)
    pattern = r'\[([^\]]+)\]\(([^\)]+)\)'
    matches = re.findall(pattern, text)
    
    citations = []
    seen = set()
    
    for title, url in matches:
        if url not in seen:
            citations.append({
                "title": title,
                "url": url,
            })
            seen.add(url)
    
    return citations


def format_sources(sources: List[Dict[str, Any]], max_sources: int = 20) -> str:
    """Format sources for display.
    
    Args:
        sources: List of source dictionaries
        max_sources: Maximum number of sources to include
        
    Returns:
        Formatted sources string
    """
    output = []
    
    for i, source in enumerate(sources[:max_sources], 1):
        title = source.get("title", "Untitled")
        url = source.get("url", "")
        
        output.append(f"{i}. [{title}]({url})")
    
    return "\n".join(output)


def truncate_text(text: str, max_length: int = 1000, suffix: str = "...") -> str:
    """Truncate text to maximum length.
    
    Args:
        text: Text to truncate
        max_length: Maximum length
        suffix: Suffix to add if truncated
        
    Returns:
        Truncated text
    """
    if len(text) <= max_length:
        return text
    
    return text[:max_length - len(suffix)] + suffix


def estimate_tokens(text: str) -> int:
    """Estimate token count (rough approximation).
    
    Args:
        text: Text to estimate
        
    Returns:
        Estimated token count
    """
    # Rough approximation: 1 token ≈ 4 characters
    return len(text) // 4


def format_duration(seconds: float) -> str:
    """Format duration in human-readable format.
    
    Args:
        seconds: Duration in seconds
        
    Returns:
        Formatted duration string
    """
    if seconds < 60:
        return f"{seconds:.1f}s"
    elif seconds < 3600:
        minutes = seconds / 60
        return f"{minutes:.1f}m"
    else:
        hours = seconds / 3600
        return f"{hours:.1f}h"


def create_metadata(
    task: str,
    industry: str,
    sources_count: int,
    report_length: int,
) -> Dict[str, Any]:
    """Create report metadata.
    
    Args:
        task: Research task
        industry: Target industry
        sources_count: Number of sources
        report_length: Length of report in characters
        
    Returns:
        Metadata dictionary
    """
    return {
        "task": task,
        "industry": industry,
        "generated_at": datetime.now().isoformat(),
        "sources_count": sources_count,
        "report_length": report_length,
        "estimated_tokens": estimate_tokens(str(report_length)),
        "version": "1.0.0",
    }


def validate_url(url: str) -> bool:
    """Validate URL format.
    
    Args:
        url: URL to validate
        
    Returns:
        True if valid URL
    """
    url_pattern = re.compile(
        r'^https?://'  # http:// or https://
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain
        r'localhost|'  # localhost
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # or IP
        r'(?::\d+)?'  # optional port
        r'(?:/?|[/?]\S+)$', re.IGNORECASE
    )
    return bool(url_pattern.match(url))


def deduplicate_sources(sources: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Remove duplicate sources based on URL.
    
    Args:
        sources: List of sources
        
    Returns:
        Deduplicated list
    """
    seen_urls = set()
    unique_sources = []
    
    for source in sources:
        url = source.get("url", "")
        if url and url not in seen_urls:
            unique_sources.append(source)
            seen_urls.add(url)
    
    return unique_sources


def split_into_chunks(text: str, chunk_size: int = 1000) -> List[str]:
    """Split text into chunks of specified size.
    
    Args:
        text: Text to split
        chunk_size: Maximum size of each chunk
        
    Returns:
        List of text chunks
    """
    chunks = []
    current_chunk = []
    current_size = 0
    
    # Split by sentences (simple approach)
    sentences = re.split(r'(?<=[.!?])\s+', text)
    
    for sentence in sentences:
        sentence_size = len(sentence)
        
        if current_size + sentence_size > chunk_size and current_chunk:
            # Save current chunk
            chunks.append(' '.join(current_chunk))
            current_chunk = [sentence]
            current_size = sentence_size
        else:
            current_chunk.append(sentence)
            current_size += sentence_size
    
    # Add remaining chunk
    if current_chunk:
        chunks.append(' '.join(current_chunk))
    
    return chunks


def extract_key_phrases(text: str, max_phrases: int = 10) -> List[str]:
    """Extract key phrases from text (simple implementation).
    
    Args:
        text: Text to analyze
        max_phrases: Maximum number of phrases to extract
        
    Returns:
        List of key phrases
    """
    # Remove common words
    common_words = {
        'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
        'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'be',
        'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will',
        'would', 'should', 'could', 'may', 'might', 'must', 'can', 'this',
        'that', 'these', 'those', 'it', 'its', 'they', 'them', 'their'
    }
    
    # Extract words
    words = re.findall(r'\b[a-zA-Z]{4,}\b', text.lower())
    
    # Filter and count
    word_freq = {}
    for word in words:
        if word not in common_words:
            word_freq[word] = word_freq.get(word, 0) + 1
    
    # Sort by frequency
    sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
    
    return [word for word, _ in sorted_words[:max_phrases]]


def format_number(number: int) -> str:
    """Format number with thousands separator.
    
    Args:
        number: Number to format
        
    Returns:
        Formatted number string
    """
    return f"{number:,}"


def calculate_readability_score(text: str) -> float:
    """Calculate simple readability score (0-100, higher is more readable).
    
    Args:
        text: Text to analyze
        
    Returns:
        Readability score
    """
    # Simple approach based on:
    # - Average sentence length
    # - Average word length
    
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if s.strip()]
    
    if not sentences:
        return 0.0
    
    words = re.findall(r'\b\w+\b', text)
    
    if not words:
        return 0.0
    
    # Calculate averages
    avg_sentence_length = len(words) / len(sentences)
    avg_word_length = sum(len(word) for word in words) / len(words)
    
    # Score calculation (arbitrary formula)
    # Penalize long sentences and long words
    sentence_penalty = max(0, (avg_sentence_length - 15) * 2)
    word_penalty = max(0, (avg_word_length - 5) * 5)
    
    score = 100 - sentence_penalty - word_penalty
    
    return max(0.0, min(100.0, score))


def merge_dicts(*dicts: Dict) -> Dict:
    """Merge multiple dictionaries.
    
    Args:
        *dicts: Dictionaries to merge
        
    Returns:
        Merged dictionary
    """
    result = {}
    for d in dicts:
        result.update(d)
    return result


def safe_get(dictionary: Dict, *keys, default=None):
    """Safely get nested dictionary value.
    
    Args:
        dictionary: Dictionary to access
        *keys: Keys to traverse
        default: Default value if key not found
        
    Returns:
        Value or default
    """
    current = dictionary
    for key in keys:
        if isinstance(current, dict):
            current = current.get(key)
            if current is None:
                return default
        else:
            return default
    return current if current is not None else default