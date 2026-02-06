"""
Executor Agent

Responsibilities:
- Execute tool calls from planner
- No LLM usage
- Deterministic
- Safe error handling
- Return structured outputs
"""

import time
from typing import List, Dict, Any

from tools import (
    search_tool,
    wiki_tool,
    weather_tool,
    save_tool
)


TOOLS = {
    "search": search_tool,
    "wiki": wiki_tool,
    "weather": weather_tool,
    "save": save_tool
}


def executor_agent(plan_steps: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Executes each step sequentially.

    Input:
        [
          {"tool":"search","args":{"query":"AI"}},
          {"tool":"save","args":{"content":"text"}}
        ]

    Output:
        [
          {
            "step": 1,
            "tool": "search",
            "args": {...},
            "status": "success",
            "output": "...",
            "latency_ms": 123
          }
        ]
    """

    results = []

    for idx, step in enumerate(plan_steps, start=1):

        tool_name = step.get("tool")
        args = step.get("args", {})

        start = time.time()

        if tool_name not in TOOLS:
            results.append({
                "step": idx,
                "tool": tool_name,
                "args": args,
                "status": "failed",
                "error": f"Unknown tool: {tool_name}",
                "latency_ms": 0
            })
            continue

        tool_fn = TOOLS[tool_name]

        try:
            output = tool_fn(**args)

            latency = int((time.time() - start) * 1000)

            results.append({
                "step": idx,
                "tool": tool_name,
                "args": args,
                "status": "success",
                "output": output,
                "latency_ms": latency
            })

        except Exception as e:

            latency = int((time.time() - start) * 1000)

            results.append({
                "step": idx,
                "tool": tool_name,
                "args": args,
                "status": "failed",
                "error": str(e),
                "latency_ms": latency
            })

    return results
