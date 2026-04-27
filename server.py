from flask import Flask, request, jsonify, send_from_directory
import os
from summarizer import summarise, _ensure_nltk_resources

_ensure_nltk_resources()

app = Flask(__name__, static_folder="static")


@app.route("/")
def index():
    return send_from_directory("static", "index.html")


@app.route("/summarize", methods=["POST"])
def summarize():
    data = request.get_json()
    text = (data or {}).get("text", "").strip()
    n    = int((data or {}).get("sentences", 3))
    if not text:
        return jsonify({"error": "No text provided"}), 400
    try:
        result = summarise(text, n=n)
        return jsonify({"summary": result})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    print("Starting AI Text Summarizer at http://127.0.0.1:5000")
    app.run(debug=False, port=5000)
