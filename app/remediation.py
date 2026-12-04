import subprocess


def run_remediation(incident):
    alertname = incident.get("alertname", "")

    if alertname == "HighDiskUsage":
        action = "Disk cleanup assessment"
        result = "No files deleted. Manual cleanup recommended."

    elif alertname == "HighCPUUsage":
        action = "CPU process assessment"
        result = subprocess.run(
            ["ps", "-eo", "pid,comm,%cpu", "--sort=-%cpu"],
            capture_output=True,
            text=True,
            timeout=10
        ).stdout.splitlines()[:6]

    elif alertname == "HighMemoryUsage":
        action = "Memory usage assessment"
        result = subprocess.run(
            ["free", "-h"],
            capture_output=True,
            text=True,
            timeout=10
        ).stdout.strip()

    else:
        action = "No automated action"
        result = "Alert does not have a configured remediation."

    return {
        "action": action,
        "result": result,
        "execution_status": "completed"
    }

