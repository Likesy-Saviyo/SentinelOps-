
from flask import Flask, request, jsonify
from datetime import datetime, timezone
import json
import os

from diagnostics import collect_diagnostics
from classifier import classify_incident
from remediation import run_remediation
from verification import verify_incident

app = Flask(__name__)

INCIDENT_LOG = os.path.join(
    os.path.dirname(__file__),
    "..",
    "logs",
    "incidents.jsonl"
)


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "project": "SentinelOps",
        "service": "Incident Response Service",
        "status": "running",
        "timestamp": datetime.now(timezone.utc).isoformat()
    })


@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "healthy",
        "service": "sentinelops-incident-response"
    })


def save_incident(incident):
    os.makedirs(os.path.dirname(INCIDENT_LOG), exist_ok=True)

    with open(INCIDENT_LOG, "a", encoding="utf-8") as log_file:
        log_file.write(json.dumps(incident) + "\n")


@app.route("/webhook", methods=["POST"])
def webhook():
    alert_data = request.get_json(silent=True)

    if not isinstance(alert_data, dict):
        return jsonify({
            "status": "error",
            "message": "Invalid or missing JSON payload"
        }), 400

    alerts = alert_data.get("alerts")

    if not isinstance(alerts, list):
        return jsonify({
            "status": "error",
            "message": "Missing or invalid alerts list"
        }), 400

    received_at = datetime.now(timezone.utc).isoformat()
    webhook_status = alert_data.get("status", "unknown")
    processed_count = 0

    for alert in alerts:
        if not isinstance(alert, dict):
            continue

        labels = alert.get("labels", {})
        annotations = alert.get("annotations", {})

        if not isinstance(labels, dict):
            labels = {}

        if not isinstance(annotations, dict):
            annotations = {}

        incident = {
            "received_at": received_at,
            "status": alert.get("status", webhook_status),
            "alertname": labels.get("alertname", "Unknown"),
            "severity": labels.get("severity", "unknown"),
            "server": labels.get("server", "unknown"),
            "instance": labels.get("instance", "unknown"),
            "summary": annotations.get("summary", ""),
            "description": annotations.get("description", ""),
            "starts_at": alert.get("startsAt"),
            "ends_at": alert.get("endsAt"),
            "fingerprint": alert.get("fingerprint")
        }

        # Automatic incident classification
        incident["classification"] = classify_incident(incident)

        # Local and affected-server diagnostics
        incident["diagnostics"] = collect_diagnostics(incident)

        # Safe remediation assessment
        incident["remediation"] = run_remediation(incident)

        # Incident verification
        incident["verification"] = verify_incident(incident)

        # Save incident
        save_incident(incident)

        processed_count += 1

        print("\n========== SENTINELOPS INCIDENT ==========")
        print(f"Alert: {incident['alertname']}")
        print(f"Server: {incident['server']}")
        print(f"Instance: {incident['instance']}")
        print(f"Status: {incident['status']}")
        print(f"Priority: {incident['classification']['priority']}")
        print(f"Category: {incident['classification']['category']}")
        print(f"Remote Diagnostics: {incident['diagnostics']['remote_diagnostics']['status']}")
        print(f"Remediation: {incident['remediation']['action']}")
        print(
            f"Verification: "
            f"{incident['verification']['verification_status']}"
        )
        print("==========================================\n")

    return jsonify({
        "status": "success",
        "message": "Alert payload processed",
        "processed_incidents": processed_count,
        "received_at": received_at
    }), 200


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )

