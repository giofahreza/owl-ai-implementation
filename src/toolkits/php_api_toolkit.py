"""
PHP API Toolkit for OWL AI Agent.
Provides tools to interact with PHP-based APIs.
"""
from typing import Dict, Any, Optional, List
import requests
import json
from pydantic import BaseModel, Field

from ..config import settings
from ..logging_config import get_logger

logger = get_logger(__name__)


class PHPApiResponse(BaseModel):
    """Model for PHP API responses."""
    success: bool
    data: Optional[Dict[str, Any]] = None
    message: Optional[str] = None
    error: Optional[str] = None
    status_code: int


class PHPAPIToolkit:
    """Toolkit for interacting with PHP APIs."""
    
    def __init__(self, base_url: Optional[str] = None, timeout: int = 30):
        """
        Initialize PHP API toolkit.
        
        Args:
            base_url: Base URL for PHP API
            timeout: Request timeout in seconds
        """
        self.base_url = base_url or settings.php_api_base_url
        self.timeout = timeout
        self.session = requests.Session()
        
        # Set common headers
        self.session.headers.update({
            'Content-Type': 'application/json',
            'Accept': 'application/json',
            'User-Agent': f'{settings.app_name}/{settings.app_version}'
        })
        
        logger.info("PHP API Toolkit initialized", base_url=self.base_url)
    
    def _make_request(
        self,
        method: str,
        endpoint: str,
        data: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None
    ) -> PHPApiResponse:
        """
        Make HTTP request to PHP API.
        
        Args:
            method: HTTP method (GET, POST, PUT, DELETE)
            endpoint: API endpoint
            data: Request body data
            params: Query parameters
            headers: Additional headers
        
        Returns:
            PHPApiResponse object
        """
        url = f"{self.base_url.rstrip('/')}/{endpoint.lstrip('/')}"
        
        try:
            logger.info(
                "Making PHP API request",
                method=method,
                url=url,
                endpoint=endpoint
            )
            
            # Merge headers
            request_headers = self.session.headers.copy()
            if headers:
                request_headers.update(headers)
            
            response = self.session.request(
                method=method.upper(),
                url=url,
                json=data if data else None,
                params=params,
                headers=request_headers,
                timeout=self.timeout
            )
            
            # Parse response
            try:
                response_data = response.json()
            except json.JSONDecodeError:
                response_data = {"raw_response": response.text}
            
            api_response = PHPApiResponse(
                success=response.status_code < 400,
                data=response_data,
                status_code=response.status_code,
                message=response_data.get('message') if isinstance(response_data, dict) else None,
                error=response_data.get('error') if isinstance(response_data, dict) else None
            )
            
            if not api_response.success:
                logger.warning(
                    "PHP API request failed",
                    status_code=response.status_code,
                    error=api_response.error,
                    url=url
                )
            
            return api_response
            
        except requests.exceptions.RequestException as e:
            logger.error("PHP API request exception", error=str(e), url=url)
            return PHPApiResponse(
                success=False,
                error=f"Request failed: {str(e)}",
                status_code=0
            )
    
    def get(self, endpoint: str, params: Optional[Dict[str, Any]] = None) -> PHPApiResponse:
        """
        Make GET request to PHP API.
        
        Args:
            endpoint: API endpoint
            params: Query parameters
        
        Returns:
            PHPApiResponse object
        """
        return self._make_request('GET', endpoint, params=params)
    
    def post(self, endpoint: str, data: Optional[Dict[str, Any]] = None) -> PHPApiResponse:
        """
        Make POST request to PHP API.
        
        Args:
            endpoint: API endpoint
            data: Request body data
        
        Returns:
            PHPApiResponse object
        """
        return self._make_request('POST', endpoint, data=data)
    
    def put(self, endpoint: str, data: Optional[Dict[str, Any]] = None) -> PHPApiResponse:
        """
        Make PUT request to PHP API.
        
        Args:
            endpoint: API endpoint
            data: Request body data
        
        Returns:
            PHPApiResponse object
        """
        return self._make_request('PUT', endpoint, data=data)
    
    def delete(self, endpoint: str) -> PHPApiResponse:
        """
        Make DELETE request to PHP API.
        
        Args:
            endpoint: API endpoint
        
        Returns:
            PHPApiResponse object
        """
        return self._make_request('DELETE', endpoint)
    
    def health_check(self) -> PHPApiResponse:
        """
        Check PHP API health.
        
        Returns:
            PHPApiResponse object
        """
        return self.get('/system/status')
