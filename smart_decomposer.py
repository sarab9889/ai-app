import json
import re
from adaptive_router_pro import adaptive_ask
from tools import TOOLS

def planner(goal):
    prompt = f"""
حلل المهمة وارجع JSON:
{goal}
{{"steps":[{{"desc":"...","type":"tool/reason/write","tool":"...","input":"..."}}]}}
"""
    res = adaptive_ask(prompt)
    m = re.search(r"\{.*\}", res, re.DOTALL)
    return json.loads(m.group(0)) if m else {"steps":[]}

def run_task(goal):
    print("🧠 Decompose...")
    plan = planner(goal)

    results = []
    for s in plan.get("steps", []):
        print("🔹", s["desc"], "|", s["type"])

        if s["type"] == "tool" and s["tool"] in TOOLS:
            results.append(TOOLS[s["tool"]](s["input"]))
        elif s["type"] == "write":
            results.append(adaptive_ask("اكتب:\n"+s["desc"]))
        else:
            results.append(adaptive_ask(s["desc"]))

    print("✍️ Final...")
    return adaptive_ask("\n".join(results))
