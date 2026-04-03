"""
Tavily Research Module
Searches for company information using Tavily for high-accuracy AI research.
"""

import os
import time
import logging
import asyncio
from tavily import TavilyClient
from dotenv import load_dotenv
from mcp_clients import TavilyMCPClient

load_dotenv()

logger = logging.getLogger(__name__)

# Initialize Tavily (Original SDK for fallback)
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
tavily = TavilyClient(api_key=TAVILY_API_KEY) if TAVILY_API_KEY else None

def research_company(company_name: str, max_results: int = 5) -> str:
    """
    Perform deep, multi-step research on a company using Tavily MCP or SDK.
    """
    if not TAVILY_API_KEY:
        logger.error("TAVILY_API_KEY missing. Cannot perform research.")
        return f"Research failed for {company_name}: API key missing."

    # If the name is very short or unspaced, try to broaden/split it
    base_name = company_name
    import re
    if " " not in company_name and len(company_name) > 8:
        for suffix in ["textile", "exports", "group", "vibrant", "vibrante", "tex", "intl", "international", "solutions"]:
            if suffix in company_name.lower() and not company_name.lower().endswith(f" {suffix}"):
                idx = company_name.lower().find(suffix)
                if idx > 0:
                    base_name = f"{company_name[:idx]} {company_name[idx:]}"
                    break
    
    if len(base_name.split()) == 1 and "pakistan" not in base_name.lower():
        base_name = f"{base_name} Pakistan"

    logger.info(f"--- Researching {base_name} (MCP Preference) ---")

    # 1. Try MCP Search first (Approach A)
    try:
        mcp_client = TavilyMCPClient(api_key=TAVILY_API_KEY)
        query = f"Details about {base_name} company Pakistan - products, services, LCCI, office location"
        
        # Run async search in a synchronous wrapper
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        mcp_result = loop.run_until_complete(mcp_client.search(query, max_results))
        loop.close()
        
        if mcp_result:
            logger.info(f"✅ Tavily MCP search successful for {company_name}")
            return f"RESEARCH RESULTS (via MCP):\n{mcp_result}"
            
    except Exception as mcp_err:
        logger.warning(f"⚠️ Tavily MCP search failed, falling back to direct SDK: {mcp_err}")

    # 2. Fallback to Direct SDK (Original Logic)
    try:
        if not tavily:
            return f"No fallback search possible for {company_name} (SDK not initialized)."

        logger.info(f"--- Tavily SDK Fallback: {base_name} ---")
        response = tavily.search(
            query=f"Details about {base_name} company Pakistan - products, services, LCCI, office location",
            search_depth="advanced",
            max_results=max_results,
            include_answer=True 
        )

        results = response.get('results', [])
        answer = response.get('answer', '')

        if not results:
            return f"No detailed information found for {company_name} on Tavily."

        formatted_data = []
        if answer:
            formatted_data.append(f"SUMMARY: {answer}\n")

        for i, res in enumerate(results):
            formatted_data.append(
                f"SOURCE {i+1}: {res.get('title')}\n"
                f"URL: {res.get('url')}\n"
                f"CONTENT: {res.get('content')}\n"
            )

        return "\n".join(formatted_data)

    except Exception as e:
        logger.error(f"Fallback search failed for {company_name}: {e}")
        return f"Search error for {company_name}. Please try again."

def _search_with_retry(query: str, max_results: int = 5, **kwargs) -> list[str]:
    """
    Compatibility wrapper for generic searching.
    """
    if not tavily: return []
    try:
        response = tavily.search(query=query, max_results=max_results, **kwargs)
        return [f"**{r.get('title')}**\n{r.get('content')}\nSource: {r.get('url')}" for r in response.get('results', [])]
    except Exception as e:
        logger.error(f"Generic search failed: {e}")
        return []
