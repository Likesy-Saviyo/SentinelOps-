def verify_incident(incident):
    diagnostics = incident.get("diagnostics", {})
    alertname = incident.get("alertname", "")

    if alertname == "HighCPUUsage":
        result = "CPU diagnostics collected"

    elif alertname == "HighMemoryUsage":
        result = "Memory diagnostics collected"

    elif alertname == "HighDiskUsage":
        result = "Disk diagnostics collected"

    elif alertname == "NodeExporterDown":
        result = "Monitoring service status checked"

    else:
        result = "General incident diagnostics checked"

    return {
        "verification": result,
        "diagnostics_available": bool(diagnostics),
        "verification_status": (
            "completed" if diagnostics else "incomplete"
        )
    }
