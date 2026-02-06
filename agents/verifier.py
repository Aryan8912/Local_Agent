

import json
from pydantic import BaseModel

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser

from llm.client import get_llm



class Verification(BaseModel):
    status: str      # complete | retry
    summary: str


verify_parser = PydanticOutputParser(pydantic_object=Verification)

verify_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
You are the VERIFIER agent.

Check if the task is fully satisfied using execution results.

Rules:
- If completed → status = complete
- If missing/incorrect → status = retry
- Provide short summary
- Be strict and logical

Return ONLY JSON.

{format_instructions}
"""
    ),
    ("human", "Task: {task}\nExecution Results: {results}")
]).partial(format_instructions=verify_parser.get_format_instructions())



def verifier_agent(task: str, results):
    """
    Validates executor outputs
    """

    llm = get_llm()

    chain = verify_prompt | llm | verify_parser

    return chain.invoke({
        "task": task,
        "results": json.dumps(results, indent=2)
    })
