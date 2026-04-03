import os
import logging
import asyncio
from typing import Optional, List, Dict, Any
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

logger = logging.getLogger(__name__)

class TavilyMCPClient:
    """
    Client for interacting with the Tavily MCP server.
    """
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.server_params = StdioServerParameters(
            command="npx",
            args=["-y", "@tavily/mcp-server@latest"],
            env={**os.environ, "TAVILY_API_KEY": api_key}
        )

    async def search(self, query: str, max_results: int = 5) -> Optional[str]:
        """
        Perform a search using the Tavily MCP server's search tool.
        """
        try:
            async with stdio_client(self.server_params) as (read, write):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    
                    # Call the search tool
                    # Note: The tool name might vary based on the MCP server implementation
                    # Usually it's 'tavily_search' or 'search'
                    result = await session.call_tool("tavily_search", {
                        "query": query,
                        "max_results": max_results,
                        "search_depth": "advanced"
                    })
                    
                    if result and hasattr(result, 'content') and result.content:
                        # MCP tool results usually return a list of content blocks
                        return "\n".join([c.text for c in result.content if hasattr(c, 'text')])
                    
                    return None
        except Exception as e:
            logger.error(f"Tavily MCP search failed: {e}")
            return None

async def get_tavily_research_mcp(query: str, api_key: str, max_results: int = 5) -> Optional[str]:
    """Helper to run the async MCP client from synchronous code if needed."""
    client = TavilyMCPClient(api_key)
    return await client.search(query, max_results)
