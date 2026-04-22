import requests
import json
import os
import re

AVAILABLE_MODELS = [
    "deepseek-r1:32b","deepseek-r1:14b","gemma4:26b","gpt-oss:20b",
    "llama3.2","llama3","mistral","deepseek-coder-v2:16b"
]

MEMORY_FILE = "model_memory.json"

def load_memory():
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r") as f:
            return json.load(f)
    return {}

def save_memory(mem):
    with open(MEMORY_FILE, "w") as f:
        json.dump(mem, f, indent=2)

memory = load_memory()

def classify_task(prompt):
    p = prompt.lower()
    if any(k in p for k in ["code","python","api","function"]):
        return "coding"
    if any(k in p for k in ["تحليل","analysis","compare","تقرير"]):
        return "analysis"
    if len(prompt) < 40:
        return "simple"
    return "general"

def get_score(model, task):
    scores = memory.get(task, {}).get(model, [])
    return sum(scores)/len(scores) if scores else 5

def best_models(task):
    scored = [(m, get_score(m, task)) for m in AVAILABLE_MODELS]
    scored.sort(key=lambda x: x[1], reverse=True)
    return [scored[0][0], scored[1][0]]

def call_model(model, prompt):
    print(f"🤖 {model}")
    return requests.post(
        "http://localhost:11434/api/generate",
        json={"model": model, "prompt": prompt, "stream": False}
    ).json()["response"]

def evaluate(prompt, answer):
    eval_prompt = f"قيم من 1 الى 10:\n{prompt}\n{answer}\nرقم فقط"
    res = call_model("llama3", eval_prompt)
    try:
        return int(re.findall(r"\d+", res)[0])
    except:
        return 5

def update_memory(task, model, score):
    memory.setdefault(task, {}).setdefault(model, []).append(score)
    save_memory(memory)

def adaptive_ask(prompt):
    task = classify_task(prompt)
    print(f"🧠 Task: {task}")

    # اختيار أولي
    if not memory.get(task):
        if task == "coding":
            model = "deepseek-coder-v2:16b"
        elif task == "analysis":
            model = "deepseek-r1:32b"
        else:
            model = "llama3"
    else:
        model = best_models(task)[0]

    response = call_model(model, prompt)

    score = evaluate(prompt, response)
    print(f"📊 Score: {score}")
    update_memory(task, model, score)

    # Voting لو ضعيف
    if score < 7:
        print("⚠️ Voting...")
        m1, m2 = best_models(task)

        r1 = call_model(m1, prompt)
        r2 = call_model(m2, prompt)

        s1 = evaluate(prompt, r1)
        s2 = evaluate(prompt, r2)

        update_memory(task, m1, s1)
        update_memory(task, m2, s2)

        print(f"📊 {m1}:{s1} | {m2}:{s2}")
        return r1 if s1 >= s2 else r2

    return response
