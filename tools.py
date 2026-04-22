import math
import requests

def calculator(expr: str):
    try:
        return str(eval(expr, {"__builtins__": None}, {"math": math}))
    except Exception as e:
        return f"calculator error: {e}"

def search(query: str):
    # بسيط: بنستخدم LLM نفسه كـ "بحث"
    prompt = f"اعطني ملخصًا موجزًا وموثوقًا عن: {query}"
    r = requests.post(
        "http://localhost:11434/api/generate",
        json={"model": "llama3", "prompt": prompt, "stream": False}
    ).json()["response"]
    return r

TOOLS = {
    "calculator": calculator,
    "search": search,
}
