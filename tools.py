"""
All tools for AI Ops Assistant
Plain Python functions only (NO LangChain Tool wrappers)
"""

import requests
from datetime import datetime
import os


def search_tool(query: str) -> str:
    """
    Search the internet using DuckDuckGo API
    """
    url = f"https://api.duckduckgo.com/?q={query}&format=json"

    try:
        r = requests.get(url, timeout=10)
        data = r.json()

        result = (
            data.get("AbstractText")
            or data.get("Answer")
            or "No useful result found"
        )

        return result

    except Exception as e:
        return f"Search failed: {str(e)}"


def wiki_tool(query: str) -> str:
    """
    Get Wikipedia summary
    """
    url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{query}"

    try:
        r = requests.get(url, timeout=10)

        if r.status_code != 200:
            return "No Wikipedia result"

        return r.json().get("extract", "No summary available")

    except Exception as e:
        return f"Wiki failed: {str(e)}"


def weather_tool(city: str) -> dict:
    """
    Get current weather info
    """
    try:
        r = requests.get(f"https://wttr.in/{city}?format=j1", timeout=10)
        data = r.json()["current_condition"][0]

        return {
            "temperature_c": data["temp_C"],
            "description": data["weatherDesc"][0]["value"],
            "humidity": data["humidity"]
        }

    except Exception as e:
        return {"error": str(e)}



def save_tool(content: str, filename: str = "research_output.txt") -> str:
    """
    Save text to file
    """
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    formatted = (
        f"\n--- Research Output ---\n"
        f"Timestamp: {timestamp}\n\n"
        f"{content}\n"
    )

    with open(filename, "a", encoding="utf-8") as f:
        f.write(formatted)

    return f"Saved to {filename}"
