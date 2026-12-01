import os
from flask import Flask, request, jsonify, send_file
import google.generativeai as genai

app = Flask(__name__)

# Key will come from Render Settings, not from this file
API_KEY = os.environ.get("AQ.Ab8RN6LnD6ovHherQ1d24fb3c5n0YwhQeZrH9Z3S2eXayUX3jw")
if API_KEY:
    genai.configure(api_key=API_KEY)
    model = genai.GenerativeModel("gemini-3.5-flash-lite")
else:
    model = None

@app.route("/")
def home():
    return send_file("chat.html")

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    user_msg = data.get("message", "")
    if not model:
        return jsonify({"reply": "API Key not set in Render yet!"})
    try:
        response = model.generate_content(user_msg)
        return jsonify({"reply": response.text})
    except Exception as e:
        return jsonify({"reply": "Error: " + str(e)})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)