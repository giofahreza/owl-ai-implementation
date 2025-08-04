"""
Production-ready OWL AI Agent using Gemini API.
"""
import logging
import json
from typing import Dict, Any, List, Optional
from dataclasses import dataclass

import google.generativeai as genai

from ..config import settings
from ..logging_config import get_logger
from ..toolkits.php_api_toolkit import PHPAPIToolkit
from ..toolkits.google_search_toolkit import GoogleSearchToolkit

logger = get_logger(__name__)


@dataclass
class AgentResponse:
    """Response from the OWL agent."""
    content: str
    success: bool
    error: Optional[str] = None


class ProductionOwlAgent:
    """Production-ready OWL AI agent with Gemini LLM and toolkits."""
    
    def __init__(
        self,
        name: Optional[str] = None,
        description: Optional[str] = None,
        php_api_base_url: Optional[str] = None,
        temperature: Optional[float] = None
    ):
        """Initialize the OWL AI Agent."""
        self.name = name or settings.agent_name or "OWL AI Agent"
        self.description = description or settings.agent_description or "Production-ready AI assistant"
        self.temperature = temperature or settings.temperature or 0.7
        
        # Initialize Gemini
        genai.configure(api_key=settings.gemini_api_key)
        self.model = genai.GenerativeModel(settings.gemini_model)
        
        logger.info(f"Using Gemini model: {settings.gemini_model}")
        
        # Initialize toolkits
        self.php_toolkit = PHPAPIToolkit(base_url=php_api_base_url or settings.php_api_base_url)
        self.search_toolkit = GoogleSearchToolkit()
        
        # Define available tools
        self.tools = {
            "php_api_get": self._tool_php_api_get,
            "php_api_post": self._tool_php_api_post,
            "google_search": self._tool_google_search,
        }
        
        logger.info(f"OWL Agent '{self.name}' initialized successfully with Gemini and toolkits")
    
    def _tool_php_api_get(self, endpoint: str, params: Optional[Dict] = None) -> Dict[str, Any]:
        """Tool to make GET request to PHP API."""
        try:
            response = self.php_toolkit.get(endpoint, params=params)
            return {
                "success": response.success,
                "data": response.data,
                "message": response.message,
                "error": response.error
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _tool_php_api_post(self, endpoint: str, data: Optional[Dict] = None) -> Dict[str, Any]:
        """Tool to make POST request to PHP API."""
        try:
            response = self.php_toolkit.post(endpoint, data=data)
            return {
                "success": response.success,
                "data": response.data,
                "message": response.message,
                "error": response.error
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _tool_google_search(self, query: str, num_results: int = 5) -> Dict[str, Any]:
        """Tool to perform Google search."""
        try:
            results_json = self.search_toolkit.search_web(query=query, num_results=num_results)
            results = json.loads(results_json)
            return {"success": True, "results": results}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _execute_tool(self, tool_name: str, **kwargs) -> Dict[str, Any]:
        """Execute a tool by name."""
        if tool_name not in self.tools:
            return {"success": False, "error": f"Unknown tool: {tool_name}"}
        
        try:
            return self.tools[tool_name](**kwargs)
        except Exception as e:
            logger.error(f"Tool execution failed: {tool_name}", error=str(e))
            return {"success": False, "error": str(e)}
    
    def chat(self, message: str) -> AgentResponse:
        """Process a chat message synchronously."""
        try:
            logger.info(f"Processing message: {message[:100]}...")
            
            # Create system prompt with tool descriptions
            system_prompt = f"""You are {self.name}, a {self.description}.

You have access to the following tools:
1. php_api_get(endpoint, params=None) - Make GET request to PHP API
2. php_api_post(endpoint, data=None) - Make POST request to PHP API  
3. google_search(query, num_results=5) - Search Google for information

Instructions:
- If the user's request requires calling external APIs or searching, you MUST use the appropriate tool.
- Respond with EXACTLY this format for tool calls: {{"tool": "tool_name", "args": {{"param": "value"}}}}
- Do NOT use markdown, code blocks, or any formatting. Return raw JSON only.
- If no tool is needed, respond normally with helpful text.

User request: "{message}"

Analyze this request and either use a tool or respond directly:"""
            
            # Get response from Gemini
            response = self.model.generate_content(
                system_prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=self.temperature,
                    max_output_tokens=1000,
                )
            )
            
            response_text = response.text.strip()
            logger.info("Gemini response received", length=len(response_text))
            
            # Check if response contains a tool call
            response_text = response_text.strip()
            
            # Remove markdown code blocks if present
            if response_text.startswith('```json\n') and response_text.endswith('\n```'):
                response_text = response_text[8:-4].strip()
            elif response_text.startswith('```\n') and response_text.endswith('\n```'):
                response_text = response_text[4:-4].strip()
            
            if response_text.startswith('{"tool":') and response_text.endswith('}'):
                try:
                    tool_call = json.loads(response_text)
                    tool_name = tool_call.get("tool")
                    tool_args = tool_call.get("args", {})
                    
                    logger.info(f"Executing tool: {tool_name}", args=tool_args)
                    
                    # Execute the tool
                    tool_result = self._execute_tool(tool_name, **tool_args)
                    
                    # Generate final response with tool result
                    final_prompt = f"""Based on the tool result, provide a helpful response to the user.

User question: {message}
Tool used: {tool_name}
Tool result: {json.dumps(tool_result, indent=2)}

If the tool failed, explain what went wrong and suggest alternatives. If it succeeded, provide the requested information in a helpful way:"""
                    
                    final_response = self.model.generate_content(
                        final_prompt,
                        generation_config=genai.types.GenerationConfig(
                            temperature=self.temperature,
                            max_output_tokens=1000,
                        )
                    )
                    
                    response_content = final_response.text.strip()
                    
                except (json.JSONDecodeError, KeyError) as e:
                    logger.warning(f"Failed to parse tool call: {e}")
                    response_content = response_text
            else:
                response_content = response_text
            
            logger.info("Successfully processed message")
            
            return AgentResponse(
                content=response_content,
                success=True
            )
            
        except Exception as e:
            error_msg = f"Error processing message: {str(e)}"
            logger.error(error_msg)
            
            return AgentResponse(
                content="I apologize, but I encountered an error processing your request. Please try again.",
                success=False,
                error=error_msg
            )
    
    def health_check(self) -> Dict[str, Any]:
        """Perform health check on the agent and its components."""
        health_status = {
            "agent": "healthy",
            "name": self.name,
            "status": "ready",
            "gemini": "configured",
            "toolkits": {
                "php_api": "ready" if self.php_toolkit else "unavailable",
                "google_search": "ready" if self.search_toolkit else "unavailable"
            }
        }
        
        # Test PHP API connection
        try:
            php_health = self.php_toolkit.health_check()
            health_status["toolkits"]["php_api"] = "healthy" if php_health.success else "unhealthy"
        except Exception as e:
            health_status["toolkits"]["php_api"] = f"error: {str(e)}"
        
        return health_status


# Create a default instance for easy import
def create_owl_agent(**kwargs) -> ProductionOwlAgent:
    """Create and return an OWL agent instance."""
    return ProductionOwlAgent(**kwargs)


# Legacy alias for compatibility
OWLAgent = ProductionOwlAgent
