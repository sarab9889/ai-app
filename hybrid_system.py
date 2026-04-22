from multi_agent_pro import multi_agent
from agent_autonomous_pro import autonomous

def hybrid(goal):
    print("🧠 Autonomous...")
    first = autonomous(goal)

    print("\n🤝 تحسين بـ Multi-Agent...")
    return multi_agent(first)

if __name__ == "__main__":
    while True:
        g = input("🎯 الهدف: ")
        print("\n🚀", hybrid(g))
