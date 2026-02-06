
from dotenv import load_dotenv
load_dotenv()

import json
from typing import List, Dict, Any

from fastapi import FastAPI
from pydantic import BaseModel

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from tools import search_tool, wiki_tool, save_tool


llm = ChatGoogleGenerativeAI(
    model="gemini-1.5-flash",   
    temperature=0
)


class Step(BaseModel):
    tool: str
    args: Dict[str, Any]


class Plan(BaseModel):
    steps: List[Step]


class Verification(BaseModel):
    status: str  
    summary: str


class TaskRequest(BaseModel):
    task: str




TOOLS = {
    "search": search_tool,
    "wiki": wiki_tool,
    "save": save_tool
}



plan_parser = PydanticOutputParser(pydantic_object=Plan)

planner_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
You are the PLANNER agent.

Break the user task into a step-by-step plan.

Each step MUST:
- use exactly ONE tool
- include tool arguments
- choose from available tools only

Available tools:
- search(query)
- wiki(query)
- save(content)

Return ONLY valid JSON.

{format_instructions}
"""
    ),
    ("human", "{task}")
]).partial(format_instructions=plan_parser.get_format_instructions())


def planner_agent(task: str) -> Plan:
    chain = planner_prompt | llm | plan_parser
    return chain.invoke({"task": task})



def executor_agent(plan: Plan):

    results = []

    for step in plan.steps:
        tool_fn = TOOLS.get(step.tool)

        if not tool_fn:
            results.append({
                "tool": step.tool,
                "error": "Unknown tool"
            })
            continue

        try:
            output = tool_fn(**step.args)

            results.append({
                "tool": step.tool,
                "args": step.args,
                "output": output
            })

        except Exception as e:
            results.append({
                "tool": step.tool,
                "args": step.args,
                "error": str(e)
            })

    return results



verify_parser = PydanticOutputParser(pydantic_object=Verification)

verify_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
You are the VERIFIER agent.

Check if the task has been fully completed using the tool results.

Rules:
- If task satisfied → status = complete
- If missing info → status = retry
- Provide short summary

Return ONLY JSON.

{format_instructions}
"""
    ),
    ("human", "Task: {task}\nResults: {results}")
]).partial(format_instructions=verify_parser.get_format_instructions())


def verifier_agent(task: str, results):
    chain = verify_prompt | llm | verify_parser
    return chain.invoke({
        "task": task,
        "results": json.dumps(results)
    })



app = FastAPI(title="AI Ops Assistant")


@app.post("/run")
def run_task(req: TaskRequest):

    # 1️⃣ PLAN
    plan = planner_agent(req.task)

    # 2️⃣ EXECUTE
    results = executor_agent(plan)

    # 3️⃣ VERIFY
    verification = verifier_agent(req.task, results)

    return {
        "plan": [s.dict() for s in plan.steps],
        "results": results,
        "verification": verification.dict()
    }



if __name__ == "__main__":

    task = input("Enter task: ")

    print("\n--- Planning ---")
    plan = planner_agent(task)
    print(plan)

    print("\n--- Executing ---")
    results = executor_agent(plan)
    print(results)

    print("\n--- Verifying ---")
    verification = verifier_agent(task, results)
    print(verification)
