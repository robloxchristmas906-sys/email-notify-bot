import os
import re
import requests
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")

HTML = """
<h2>Подписка на уведомления</h2>
<form id="form">
<input type="email" name="email" placeholder="Твой Email" required>
<br><br>
<label>
<input type="checkbox" required>
Я согласен на отправку моего Email владельцу сайта.
</label>
<br><br>
<button>Подтвердить</button>
</form>
<p id="result"></p>
<script>
document.querySelector("form").onsubmit = async (e) => {
 e.preventDefault();
 const email = new FormData(e.target).get("email");
 const r = await fetch("/submit", {
  method: "POST",
  headers: {"Content-Type":"application/json"},
  body: JSON.stringify({email})
 });
 document.querySelector("#result").textContent =
  r.ok ? "Email отправлен!" : "Ошибка отправки";
};
</script>
"""

@app.route("/")
def home():
    return render_template_string(HTML)

@app.route("/submit", methods=["POST"])
def submit():
    email = request.json.get("email", "").strip()

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return jsonify(error="Invalid email"), 400

    if not BOT_TOKEN or not CHAT_ID:
        return jsonify(error="Server not configured"), 500

    response = requests.post(
        f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
        json={
            "chat_id": CHAT_ID,
            "text": f"📧 Новый Email: {email}"
        },
        timeout=10
    )

    if not response.ok:
        return jsonify(error="Telegram error"), 502

    return jsonify(success=True)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
