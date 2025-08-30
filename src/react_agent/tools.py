"""This module provides example tools for web scraping and search functionality.

It includes a basic Tavily search function (as an example)

These tools are intended as free examples to get started. For production use,
consider implementing more robust and specialized tools tailored to your needs.
"""
import os
from dotenv import load_dotenv
from typing import Any, Callable, List, Optional, cast
import requests
# from langchain_tavily import TavilySearch
from langgraph.runtime import get_runtime
from react_agent.context import Context


# async def search(query: str) -> Optional[dict[str, Any]]:
#     """Search for general web results.

#     This function performs a search using the Tavily search engine, which is designed
#     to provide comprehensive, accurate, and trusted results. It's particularly useful
#     for answering questions about current events.
#     """
#     runtime = get_runtime(Context)
#     wrapped = TavilySearch(max_results=runtime.context.max_search_results)
#     return cast(dict[str, Any], await wrapped.ainvoke({"query": query}))


def search(query: str):
    '''Web Search Tool designed to provide comprehensive, accurate, and trusted results. It's particularly useful
    for answering questions about current events.
    '''

    runtime = get_runtime(Context)
    url = "https://open.bigmodel.cn/api/paas/v4/web_search"
    payload = {
        "search_query": query,
        "search_engine": "search_std",
        "search_intent": False,
        "count": runtime.context.max_search_results,
    }
    headers = {
        "Authorization": runtime.context.api_key,
        "Content-Type": "application/json"
    }
    response = requests.post(url, json=payload, headers=headers).json()
    return cast(dict[str, Any], response)



TOOLS: List[Callable[..., Any]] = [search]
