from typing import List, Dict, Any
from pydantic import BaseModel

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser

from llm.client import get_llm



class Step(BaseModel):
    tool: str
    args: Dict[str, Any]


class Plan(BaseModel):
    steps: List[Step]



plan_parser = PydanticOutputParser(pydantic_object=Plan)

planner_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
You are the PLANNER agent.

Your job:
Break the user request into a sequence of tool calls.

Rules:
- Each step uses EXACTLY one tool
- Use only available tools
- Do NOT solve manually
- Only plan actions

Available tools:
- search(query)
- wiki(query)
- weather(city)
- save(content)

Return ONLY valid JSON.

{format_instructions}
"""
    ),
    ("human", "{task}")
]).partial(format_instructions=plan_parser.get_format_instructions())



def planner_agent(task: str) -> Plan:
    """
    Converts task → structured steps
    """

    llm = get_llm()

    chain = planner_prompt | llm | plan_parser

    return chain.invoke({"task": task})
