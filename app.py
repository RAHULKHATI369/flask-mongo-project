from flask import Flask, render_template, request, redirect, url_for, jsonify
import os, json
from pymongo import MongoClient
from dotenv import load_dotenv

# Load env vars from .env
load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")
DB_NAME = os.getenv("DB_NAME", "mydb")
COLLECTION_NAME = os.getenv("COLLECTION_NAME", "submissions")
DATA_FILE = os.path.join(os.path.dirname(__file__), "data.json")

app = Flask(__name__)

client = None
db = None
if MONGO_URI:
    try:
        client = MongoClient(MONGO_URI)
        db = client[DB_NAME]
    except Exception as e:
        print("Warning: Could not connect to MongoDB:", e)

@app.route("/api")
def api_list():
    with open(DATA_FILE, "r") as f:
        data = json.load(f)
    return jsonify(data)

@app.route("/submit", methods=["GET", "POST"])
def submit():
    error = None
    form_values = {"name": "", "email": "", "message": ""}

    if request.method == "POST":
        form_values["name"] = request.form.get("name", "").strip()
        form_values["email"] = request.form.get("email", "").strip()
        form_values["message"] = request.form.get("message", "").strip()

        if not form_values["name"] or not form_values["email"]:
            error = "Name and email are required."
            return render_template("form.html", error=error, **form_values)

        if db is None:
            error = "Database not configured. Check .env"
            return render_template("form.html", error=error, **form_values)

        try:
            db[COLLECTION_NAME].insert_one(form_values)
            return redirect(url_for("success"))
        except Exception as e:
            error = f"Database error: {e}"
            return render_template("form.html", error=error, **form_values)

    return render_template("form.html", error=error, **form_values)

@app.route("/success")
def success():
    return render_template("success.html")

if __name__ == "__main__":
    app.run(debug=True)
