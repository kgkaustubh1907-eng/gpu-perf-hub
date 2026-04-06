import datetime
import json
from pathlib import Path

from flask import Flask, jsonify, request

app = Flask(__name__)

data_store = []
DATA_DIR = Path(__file__).parent / "data"


@app.after_request
def add_cors_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    return response


@app.route("/upload", methods=["POST", "OPTIONS"])
def upload():
    if request.method == "OPTIONS":
        return ("", 204)

    data = request.get_json(silent=True)
    if data is None:
        return jsonify({"status": "error", "message": "Invalid JSON body"}), 400

    payload = dict(data)
    payload["time_readable"] = str(datetime.datetime.now())
    if "timestamp" not in payload:
        payload["timestamp"] = datetime.datetime.now().timestamp()
    data_store.append(payload)
    persist_record(payload)
    return jsonify({"status": "success"})


@app.route("/data", methods=["GET"])
def get_data():
    return jsonify(data_store[-60:])


@app.route("/history/today", methods=["GET"])
def history_today():
    today = datetime.date.today().isoformat()
    path = DATA_DIR / f"{today}.jsonl"

    records = []
    if path.exists():
        with path.open("r", encoding="utf-8") as file:
            for line in file:
                try:
                    records.append(json.loads(line))
                except json.JSONDecodeError:
                    continue

    if not records:
        records = list(data_store)

    return jsonify(records)


def persist_record(record: dict) -> None:
    DATA_DIR.mkdir(exist_ok=True)
    timestamp = record.get("timestamp", datetime.datetime.now().timestamp())
    date_str = datetime.datetime.fromtimestamp(timestamp).date().isoformat()
    path = DATA_DIR / f"{date_str}.jsonl"
    with path.open("a", encoding="utf-8") as file:
        json.dump(record, file)
        file.write("\n")


if __name__ == "__main__":
    app.run(debug=True)
