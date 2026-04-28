from flask import Flask, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# Shared status memory
status = {"state": "SAFE"}

# Called by AI when drowsy detected
@app.route("/drowsy")
def drowsy():
    status["state"] = "DROWSY"
    return jsonify(status)

# Reset button from web
@app.route("/safe")
def safe():
    status["state"] = "SAFE"
    return jsonify(status)

# Web reads status
@app.route("/status")
def get_status():
    return jsonify(status)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)