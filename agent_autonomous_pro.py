import json
import re
from adaptive_router_pro import adaptive_ask
from tools import TOOLS

def planner(goal):
    res = adaptive_ask(f"قسم المهمة JSON:\n{goal}")
    m = re.search(r"\{.*\}", res, re.DOTALL)
    return json.loads(m.group(0)) if m else {"steps":[]}

def execute(step):
    if step.get("tool") in TOOLS:
        return TOOLS[step["tool"]](step["input"])
    return adaptive_ask(step["desc"])

def reflect(ans, goal):
    return adaptive_ask(f"راجع وحسّن:\n{goal}\n{ans}")

def autonomous(goal, loops=2):
    print("🧠 Planning...")
    final = ""

    for i in range(loops):
        print(f"\n🔁 Loop {i+1}")
        plan = planner(goal)

        results = []
        for s in plan.get("steps", []):
            print("🔹", s["desc"])
            results.append(execute(s))

        final = adaptive_ask("اكتب نتيجة:\n" + "\n".join(map(str, results)))

        score = adaptive_ask(f"قيم من 1-10:\n{goal}\n{final}")
        try:
            if int(re.findall(r"\d+", score)[0]) >= 7:
                return final
        except:
            pass

        print("⚠️ إعادة المحاولة...")

    return reflect(final, goal)

if __name__ == "__main__":
    while True:
        g = input("🎯 الهدف: ")
        print("\n🚀", autonomous(g))
