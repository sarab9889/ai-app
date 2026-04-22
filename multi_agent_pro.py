import json
import re
from adaptive_router_pro import adaptive_ask
from tools import TOOLS

def planner(goal):
    prompt = f"""
ارجع JSON فقط:
{goal}
{{"steps":[{{"desc":"...","tool":"search أو calculator أو null","input":"..."}}]}}
"""
    res = adaptive_ask(prompt)
    m = re.search(r"\{.*\}", res, re.DOTALL)
    return json.loads(m.group(0)) if m else {"steps":[]}

def execute(step):
    tool = step.get("tool")
    if tool in TOOLS and tool != "null":
        return TOOLS[tool](step.get("input"))
    return adaptive_ask(step.get("desc"))

def writer(data, goal):
    return adaptive_ask(f"اكتب نتيجة نهائية:\n{goal}\n{data}")

def multi_agent(goal):
    print("🧠 Planning...")
    plan = planner(goal)

    results = []
    for s in plan.get("steps", []):
        print("🔹", s["desc"])
        results.append(execute(s))

    print("✍️ Writing...")
    return writer("\n".join(map(str, results)), goal)

if __name__ == "__main__":
    while True:
        g = input("🎯 الهدف: ")
        print("\n🚀", multi_agent(g))
