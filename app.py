from flask import Flask, request, render_template_string, Response
import re
import requests
from datetime import datetime, timezone, timedelta
from openai import OpenAI
import os

app = Flask(__name__)

# ===== OpenAI =====
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# =========================
# 🧠 Language
# =========================
def detect_language(text):
    return "ar" if re.search(r'[\u0600-\u06FF]', text) else "en"

# =========================
# 🧠 Intent
# =========================
def detect_intent(prompt):
    p = prompt.lower()

    if any(x in p for x in ["وقت","ساعة","time"]):
        return "time"

    if any(x in p for x in ["دولار","يورو","استرليني","gbp","eur","usd"]):
        return "currency"

    if any(x in p for x in ["بنزين","بترول","fuel"]):
        return "fuel"

    return "general"

# =========================
# 🌍 Country
# =========================
def extract_country(prompt):
    if "مصر" in prompt:
        return "Egypt"
    if "الإمارات" in prompt or "الامارات" in prompt:
        return "UAE"
    return None

# =========================
# 🕒 Time
# =========================
def get_time(country):
    if country == "Egypt":
        tz = timezone(timedelta(hours=2))
    elif country == "UAE":
        tz = timezone(timedelta(hours=4))
    else:
        tz = timezone(timedelta(hours=4))

    return f"🕒 الوقت الآن: {datetime.now(tz).strftime('%H:%M')}"

# =========================
# 💰 Currency
# =========================
def get_currency_rate(prompt):
    try:
        url = "https://open.er-api.com/v6/latest/USD"
        rates = requests.get(url).json()["rates"]

        if "استرليني" in prompt or "gbp" in prompt.lower():
            rate = rates["EGP"] / rates["GBP"]
            return f"💰 الجنيه الإسترليني:\n1 GBP = {rate:.2f} جنيه مصري"

        if "يورو" in prompt or "eur" in prompt.lower():
            rate = rates["EGP"] / rates["EUR"]
            return f"💰 اليورو:\n1 EUR = {rate:.2f} جنيه مصري"

        if "دولار" in prompt or "usd" in prompt.lower():
            return f"💰 الدولار:\n1 USD = {rates['EGP']:.2f} جنيه مصري"

        return "❗ حدد العملة"

    except:
        return "❌ تعذر جلب السعر"

# =========================
# ⛽ Fuel
# =========================
def get_fuel(country):
    if country == "Egypt":
        return """⛽ أسعار البنزين:
95: ~24 جنيه
92: ~22.25 جنيه
80: ~20.75 جنيه"""
    elif country == "UAE":
        return """⛽ أسعار البنزين:
95: ~3.02 درهم
98: ~3.14 درهم"""
    return "❗ حدد الدولة"

# =========================
# 🤖 OpenAI
# =========================
def ask_ai(prompt):
    try:
        lang = detect_language(prompt)

        system_msg = "أجب بالعربية فقط بدون خلط" if lang == "ar" else "Answer in English only"

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_msg},
                {"role": "user", "content": prompt}
            ]
        )

        return response.choices[0].message.content

    except Exception as e:
        return f"❌ خطأ: {str(e)}"

# =========================
# 🎨 UI (مختصر)
# =========================
HTML = """
<!DOCTYPE html>
<html lang="ar">
<head>
<meta name="viewport" content="width=device-width">
<style>
body{margin:0;background:#343541;color:white;font-family:sans-serif}
#chat{height:85vh;overflow:auto;padding:20px}
.msg{margin:10px}
textarea{width:100%;padding:10px;background:#444;color:white}
button{width:100%;padding:10px;background:#19c37d}
</style>
</head>
<body>

<div id="chat"></div>

<textarea id="msg"></textarea>
<button onclick="send()">Send</button>

<script>
async function send(){
  let msg=document.getElementById("msg").value;
  document.getElementById("msg").value="";

  let chat=document.getElementById("chat");
  chat.innerHTML+="<div class='msg'>"+msg+"</div>";

  let res=await fetch("/ask",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({message:msg})});
  let text=await res.text();

  chat.innerHTML+="<div class='msg'>"+text+"</div>";
}
</script>

</body>
</html>
"""

# =========================
# ROUTES
# =========================
@app.route("/")
def home():
    return render_template_string(HTML)

@app.route("/ask", methods=["POST"])
def ask():
    prompt = request.json.get("message","")
    intent = detect_intent(prompt)
    country = extract_country(prompt)

    if intent == "time":
        return get_time(country)

    if intent == "currency":
        return get_currency_rate(prompt)

    if intent == "fuel":
        return get_fuel(country)

    return ask_ai(prompt)

# =========================
# RUN
# =========================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5002)