
from flask import Flask, render_template, request, jsonify
from database import create_database, save_lead, get_all_leads
from modules.chatbot import get_ai_response

app = Flask(__name__)

# Create database when the application starts
create_database()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/submit-lead", methods=["POST"])
def submit_lead():
    data = request.get_json()

    name = data.get("name", "").strip()
    email = data.get("email", "").strip()
    phone = data.get("phone", "").strip()
    query = data.get("query", "").strip()

    if not name or not email:
        return jsonify({"error": "Name and email are required"}), 400

    save_lead(name, email, phone, query)

    return jsonify({"message": "Lead submitted successfully!"})


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    question = data.get("message", "").strip()

    if not question:
        return jsonify({"error": "Please enter a message"}), 400

    answer = get_ai_response(question)

    return jsonify({"response": answer})


@app.route("/admin")
def admin():
    leads = get_all_leads()
    return render_template("admin.html", leads=leads)


if __name__ == "__main__":
    app.run(debug=True)
