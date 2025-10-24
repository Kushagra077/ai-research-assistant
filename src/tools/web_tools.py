"""Web search and content extraction tools."""
import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Optional
from langchain_core.tools import tool
from langchain_community.tools import DuckDuckGoSearchResults
from langchain_community.utilities import DuckDuckGoSearchAPIWrapper
import trafilatura
from datetime import datetime
import time
import json


class WebSearchTool:
    """Web search using DuckDuckGo from LangChain."""
    
    def __init__(self, tavily_api_key: Optional[str] = None):
        self.tavily_api_key = tavily_api_key
        self.use_tavily = tavily_api_key is not None
        
        # Initialize DuckDuckGo search
        self.ddg_wrapper = DuckDuckGoSearchAPIWrapper(max_results=10)
        self.ddg_search = DuckDuckGoSearchResults(api_wrapper=self.ddg_wrapper)
        
    def search(self, query: str, max_results: int = 5) -> List[Dict]:
        """Search the web for information."""
        if self.use_tavily:
            return self._search_tavily(query, max_results)
        else:
            return self._search_duckduckgo(query, max_results)
    
    def _search_tavily(self, query: str, max_results: int) -> List[Dict]:
        """Search using Tavily API."""
        try:
            from tavily import TavilyClient
            client = TavilyClient(api_key=self.tavily_api_key)
            
            response = client.search(
                query=query,
                max_results=max_results,
                search_depth="advanced"
            )
            
            results = []
            for idx, result in enumerate(response.get('results', [])):
                results.append({
                    'id': f"tavily_{idx}_{int(time.time())}",
                    'title': result.get('title', 'No title'),
                    'url': result.get('url', ''),
                    'snippet': result.get('content', ''),
                    'score': result.get('score', 0.5),
                    'source': 'tavily'
                })
            
            return results
        except Exception as e:
            print(f"Tavily search error: {e}")
            return []
    
    def _search_duckduckgo(self, query: str, max_results: int) -> List[Dict]:
        """Search using LangChain DuckDuckGo tool."""
        try:
            # Use LangChain's DuckDuckGo search
            search_results = self.ddg_search.invoke(query)
            
            # Parse results
            results = []
            if isinstance(search_results, str):
                # Parse the string results
                lines = search_results.split('\n')
                current_result = {}
                
                for line in lines:
                    line = line.strip()
                    if line.startswith('['):
                        if current_result:
                            results.append(current_result)
                        current_result = {
                            'id': f"ddg_{len(results)}_{int(time.time())}",
                            'score': 0.5,
                            'source': 'duckduckgo'
                        }
                    elif line.startswith('snippet:'):
                        current_result['snippet'] = line.replace('snippet:', '').strip()
                    elif line.startswith('title:'):
                        current_result['title'] = line.replace('title:', '').strip()
                    elif line.startswith('link:'):
                        current_result['url'] = line.replace('link:', '').strip()
                
                if current_result:
                    results.append(current_result)
            
            # Limit to max_results
            return results[:max_results]
            
        except Exception as e:
            print(f"DuckDuckGo search error: {e}")
            return []


class ContentExtractor:
    """Extract and clean content from URLs."""
    
    @staticmethod
    def extract_content(url: str) -> Dict:
        """Extract main content from a URL."""
        try:
            # Download and extract using trafilatura
            downloaded = trafilatura.fetch_url(url)
            if not downloaded:
                return {
                    'url': url,
                    'content': '',
                    'success': False,
                    'error': 'Failed to download'
                }
            
            # Extract main content
            content = trafilatura.extract(
                downloaded,
                include_comments=False,
                include_tables=True,
                no_fallback=False
            )
            
            if not content:
                # Fallback to BeautifulSoup
                soup = BeautifulSoup(downloaded, 'html.parser')
                paragraphs = soup.find_all('p')
                content = '\n'.join([p.get_text(strip=True) for p in paragraphs])
            
            return {
                'url': url,
                'content': content or '',
                'success': bool(content),
                'extracted_at': datetime.now().isoformat(),
                'word_count': len(content.split()) if content else 0
            }
            
        except Exception as e:
            return {
                'url': url,
                'content': '',
                'success': False,
                'error': str(e)
            }
    
    @staticmethod
    def extract_metadata(url: str) -> Dict:
        """Extract metadata from a URL."""
        try:
            response = requests.get(url, timeout=10, headers={
                'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)'
            })
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Extract metadata
            title = soup.find('title')
            description = soup.find('meta', attrs={'name': 'description'})
            author = soup.find('meta', attrs={'name': 'author'})
            
            return {
                'title': title.get_text(strip=True) if title else '',
                'description': description.get('content', '') if description else '',
                'author': author.get('content', '') if author else '',
                'url': url
            }
        except Exception as e:
            return {
                'title': '',
                'description': '',
                'author': '',
                'url': url,
                'error': str(e)
            }


@tool
def search_web(query: str, max_results: int = 5) -> List[Dict]:
    """Search the web for information on a topic.
    
    Args:
        query: The search query
        max_results: Maximum number of results to return
        
    Returns:
        List of search results with titles, URLs, and snippets
    """
    from src.config import settings
    searcher = WebSearchTool(tavily_api_key=settings.tavily_api_key)
    return searcher.search(query, max_results)


@tool
def extract_url_content(url: str) -> Dict:
    """Extract and clean the main content from a URL.
    
    Args:
        url: The URL to extract content from
        
    Returns:
        Dictionary with extracted content and metadata
    """
    extractor = ContentExtractor()
    return extractor.extract_content(url)
