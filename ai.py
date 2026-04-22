import sys

from multi_agent_pro import multi_agent
from agent_autonomous_pro import autonomous
from hybrid_system import hybrid

def detect_complexity(prompt):

    if len(prompt) < 30:
        return "simple"

    if any(k in prompt for k in ["احسب","كم","+","-","*"]):
        return "simple"

    if any(k in prompt for k in ["قارن","حلل","مشروع","system","build"]):
        return "complex"

    return "medium"

def main():

    goal = input("🎯 الهدف: ")

    level = detect_complexity(goal)

    print(f"🧠 System Mode: {level}")

    if level == "simple":
        result = multi_agent(goal)

    elif level == "medium":
        result = autonomous(goal)

    else:
        result = hybrid(goal)

    print("\n🚀 النتيجة:\n", result)


if __name__ == "__main__":
    main()
