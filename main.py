import os
import re
import requests
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 2048

BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")

HTML = """
<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Email Form</title>
<style>
* { box-sizing: border-box; }
body {
    margin: 0;
    min-height: 100vh;
    display: grid;
    place-items: center;
    background: linear-gradient(135deg,#101326,#29205a);
    font-family: Arial,sans-serif;
    color: white;
    padding: 20px;
}
.card {
    width: 100%;
    max-width: 400px;
    padding: 30px;
    border-radius: 22px;
    background: #1d2040;
    box-shadow: 0 15px 50px #0006;
}
h2 { text-align: center; }
p { color: #b9bbd5; text-align: center; }
input[type=email] {
    width: 100%;
    padding: 15px;
    border: 1px solid #555a85;
    border-radius: 12px;
    background: #11152e;
    color: white;
    font-size: 16px;
}
label {
    display: flex;
    gap: 10px;
    margin: 20px 0;
    font-size: 13px;
    line-height: 1.5;
}
button {
    width: 100%;
    padding: 15px;
    border: 0;
    border-radius: 12px;
    background: #7664ff;
    color: white;
    font-size: 16px;
    font-weight: bold;
}
button:disabled { opacity: .6; }
#result { margin-top: 18px; }
</style>
</head>
<body>
<div class="card">
<h2>📧 Email</h2>
<p>Оставьте свой адрес электронной почты</p>

<form id="form">
<input type="email" name="email"
placeholder="example@mail.com" maxlength="254" required>

<label>
<input type="checkbox" name="consent" required>
Я согласен на отправку моего Email владельцу сайта.
</label>

<button id="btn">Подтвердить</button>
<p id="result" role="status"></p>
</form>
</div>

<script>
const form = document.getElementById("form");
const btn = document.getElementById("btn");
const result = document.getElementById("result");

form.addEventListener("submit", async (e) => {
    e.preventDefault();
    btn.disabled = true;
    result.textContent = "Отправка...";

    try {
        const data = {
            email: form.email.value,
            consent: form.consent.checked
        };

        const response = await fetch("/submit", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify(data)
        });

        const answer = await response.json();

        result.textContent = response.ok
            ? "✅ Email успешно отправлен!"
            : "❌ Не удалось отправить. Попробуйте позже.";

        if (response.ok) form.reset();

    } catch (error) {
        result.textContent = "Ошибка соединения.";
    } finally {
        btn.disabled = false;
    }
});
</script>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML)


@app.route("/submit", methods=["POST"])
def submit():
    data = request.get_json(silent=True) or {}

    email = data.get("email", "")
    consent = data.get("consent")

    if not isinstance(email, str):
        return jsonify(error="Invalid email"), 400

    email = email.strip()

    if not re.fullmatch(
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
        email
    ):
        return jsonify(error="Invalid email"), 400

    if consent is not True:
        return jsonify(error="Consent required"), 400

    if not BOT_TOKEN or not CHAT_ID:
        return jsonify(error="Server configuration error"), 500

    try:
        response = requests.post(
            f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
            json={
                "chat_id": CHAT_ID,
                "text": f"📧 Новый Email!\n\nEmail: {email}\nСогласие: получено"
            },
            timeout=10
        )

        result = response.json()

        if not response.ok or not result.get("ok"):
            return jsonify(error="Telegram error"), 502

    except requests.RequestException:
        return jsonify(error="Connection error"), 502

    return jsonify(success=True)


@app.errorhandler(413)
def too_large(error):
    return jsonify(error="Request too large"), 413


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 10000))
    )
