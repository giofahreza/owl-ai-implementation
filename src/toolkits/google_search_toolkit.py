"""
Google Search API Toolkit for OWL AI Agent.
Provides tools to search the web using Google Custom Search Engine API.
"""
from typing import Dict, Any, Optional, List
import json
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from ..config import settings
from ..logging_config import get_logger

logger = get_logger(__name__)


class SearchResult:
    """Model for search results."""
    def __init__(self, title: str, link: str, snippet: str, displayLink: Optional[str] = None):
        self.title = title
        self.link = link
        self.snippet = snippet
        self.displayLink = displayLink
    
    def to_dict(self):
        """Convert to dictionary."""
        return {
            'title': self.title,
            'link': self.link,
            'snippet': self.snippet,
            'displayLink': self.displayLink
        }


class GoogleSearchResponse:
    """Model for Google Search API responses."""
    def __init__(self, success: bool, query: str, total_results: Optional[int] = None, 
                 results: List[SearchResult] = None, error: Optional[str] = None, 
                 search_time: Optional[float] = None):
        self.success = success
        self.query = query
        self.total_results = total_results
        self.results = results or []
        self.error = error
        self.search_time = search_time
    
    def to_json(self):
        """Convert to JSON string."""
        return json.dumps({
            'success': self.success,
            'query': self.query,
            'total_results': self.total_results,
            'results': [result.to_dict() for result in self.results],
            'error': self.error,
            'search_time': self.search_time
        })


class GoogleSearchToolkit:
    """Toolkit for Google Search API integration."""
    
    def __init__(
        self, 
        api_key: Optional[str] = None,
        cse_id: Optional[str] = None,
        default_num_results: int = 10
    ):
        """
        Initialize Google Search toolkit.
        
        Args:
            api_key: Google API key
            cse_id: Custom Search Engine ID
            default_num_results: Default number of results to return
        """
        self.api_key = api_key or settings.google_api_key
        self.cse_id = cse_id or settings.google_cse_id
        self.default_num_results = default_num_results
        
        # Initialize the Google Custom Search service
        try:
            self.service = build("customsearch", "v1", developerKey=self.api_key)
            logger.info("Google Search toolkit initialized successfully")
        except Exception as e:
            logger.error("Failed to initialize Google Search service", error=str(e))
            raise
    
    def search_web(
        self,
        query: str,
        num_results: Optional[int] = None,
        search_type: str = "web",
        safe_search: str = "active"
    ) -> str:
        """
        Search the web using Google Custom Search API.
        
        Args:
            query: Search query
            num_results: Number of results to return (max 10 per request)
            search_type: Type of search ('web', 'image')
            safe_search: Safe search setting ('active', 'off')
        
        Returns:
            JSON string with search results
        """
        num_results = min(num_results or self.default_num_results, 10)
        
        try:
            logger.info("Performing web search", query=query, num_results=num_results)
            
            # Perform the search
            search_params = {
                'q': query,
                'cx': self.cse_id,
                'num': num_results,
                'safe': safe_search
            }
            
            if search_type == 'image':
                search_params['searchType'] = 'image'
            
            result = self.service.cse().list(**search_params).execute()
            
            # Parse results
            search_results = []
            items = result.get('items', [])
            
            for item in items:
                search_result = SearchResult(
                    title=item.get('title', ''),
                    link=item.get('link', ''),
                    snippet=item.get('snippet', ''),
                    displayLink=item.get('displayLink')
                )
                search_results.append(search_result)
            
            total_results = int(result.get('searchInformation', {}).get('totalResults', 0))
            search_time = float(result.get('searchInformation', {}).get('searchTime', 0))
            
            response = GoogleSearchResponse(
                success=True,
                query=query,
                total_results=total_results,
                results=search_results,
                search_time=search_time
            )
            
            logger.info(
                "Web search completed successfully",
                query=query,
                results_found=len(search_results),
                total_results=total_results
            )
            
            return response.to_json()
            
        except HttpError as e:
            error_msg = f"Google Search API error: {e}"
            logger.error("Google Search API error", error=str(e), query=query)
            
            error_response = GoogleSearchResponse(
                success=False,
                query=query,
                error=error_msg
            )
            return error_response.to_json()
            
        except Exception as e:
            error_msg = f"Search failed: {str(e)}"
            logger.error("Search operation failed", error=str(e), query=query)
            
            error_response = GoogleSearchResponse(
                success=False,
                query=query,
                error=error_msg
            )
            return error_response.to_json()
