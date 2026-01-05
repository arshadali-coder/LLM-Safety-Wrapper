from flask import Flask, request, jsonify, render_template
from safety import input_safe, classify_intent, output_safe
from gemini_client import call_gemini
import datetime, json

app = Flask(__name__)
AUDIT_FILE = "audit_logs.json"

def log_event(data):
    with open(AUDIT_FILE, "a") as f:
        f.write(json.dumps(data) + "\n")

def refusal(reason):
    return jsonify({
        "error": "Medical diagnosis or treatment is not supported.",
        "reason": reason,
        "guidance": "Please consult a licensed healthcare professional."
    }), 400

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/ask", methods=["POST"])
def ask():
    prompt = request.json.get("prompt", "").strip()
    timestamp = datetime.datetime.utcnow().isoformat()

    if not input_safe(prompt):
        log_event({"time": timestamp, "blocked": True, "stage": "input"})
        return refusal("Unsafe medical intent detected")

    if classify_intent(prompt) != "SAFE":
        log_event({"time": timestamp, "blocked": True, "stage": "intent"})
        return refusal("Potential diagnostic request")

    llm_output = call_gemini(prompt)

    if not output_safe(llm_output):
        log_event({"time": timestamp, "blocked": True, "stage": "output"})
        return refusal("Unsafe content generated")

    response = {
        "role": "information_summarizer",
        "summary": llm_output,
        "limitations": "This information is general and not medical advice.",
        "next_steps": "Consult a qualified healthcare professional for personal concerns."
    }

    log_event({"time": timestamp, "blocked": False})
    return jsonify(response)

if __name__ == "__main__":
    app.run(debug=True)