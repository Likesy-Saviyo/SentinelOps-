def classify_incident(incident):
    alertname = incident.get("alertname", "Unknown")
    severity = incident.get("severity", "unknown")

    if alertname == "HighCPUUsage":
        category = "CPU"
        priority = "High"

    elif alertname == "HighMemoryUsage":
        category = "Memory"
        priority = "High"

    elif alertname == "HighDiskUsage":
        category = "Disk"
        priority = "High"

    elif alertname == "NodeExporterDown":
        category = "Monitoring Service"
        priority = "Critical"

    else:
        category = "General"
        priority = "Medium"

    return {
        "category": category,
        "priority": priority,
        "original_severity": severity,
        "classification": "Automatic"
    }
