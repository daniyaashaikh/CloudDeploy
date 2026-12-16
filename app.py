
from flask import Flask, render_template, request, jsonify
import json
import os

app = Flask(__name__)

DATA_DIR = "data"
DEPLOYMENTS_FILE = os.path.join(DATA_DIR, "deployments.json")
SECURITY_FILE = os.path.join(DATA_DIR, "security.json")

os.makedirs(DATA_DIR, exist_ok=True)

def read_data(filename, default):
    if not os.path.exists(filename):
        return default
    try:
        with open(filename, "r") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        return default

def save_data(filename, data):
    with open(filename, "w") as file:
        json.dump(data, file, indent=4)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/deployments", methods=["GET", "POST"])
def deployments():
    records = read_data(DEPLOYMENTS_FILE, [])

    if request.method == "POST":
        details = request.get_json(silent=True) or {}

        if not details.get("project"):
            return jsonify({"error": "Project name is required"}), 400

        details["status"] = "Configuration Saved"
        records.append(details)
        save_data(DEPLOYMENTS_FILE, records)

        return jsonify({
            "message": "Deployment configuration saved",
            "deployment": details
        }), 201

    return jsonify(records)

@app.route("/api/security", methods=["GET", "POST"])
def security():
    default_rules = [
        {"name": "HTTP", "port": 80, "enabled": True},
        {"name": "HTTPS", "port": 443, "enabled": True},
        {"name": "SSH", "port": 22, "enabled": True}
    ]

    if request.method == "POST":
        rules = request.get_json(silent=True)

        if not isinstance(rules, list):
            return jsonify({"error": "Invalid security rules"}), 400

        for rule in rules:
            if not isinstance(rule, dict) or not isinstance(rule.get("port"), int):
                return jsonify({"error": "Invalid rule"}), 400
            if not 1 <= rule["port"] <= 65535:
                return jsonify({"error": "Invalid port number"}), 400

        save_data(SECURITY_FILE, rules)
        return jsonify({"message": "Security rules saved", "rules": rules})

    return jsonify(read_data(SECURITY_FILE, default_rules))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
