
import subprocess


# Remote server configuration
REMOTE_SERVERS = {
    "deploy-server": {
        "user": "likesy",
        "host": "192.168.56.101"
    },
    "ci-server": {
        "user": "likesy",
        "host": "192.168.56.102"
    }
}


def run_command(command):
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=10
        )

        return result.stdout.strip() or result.stderr.strip() or "No output"

    except subprocess.TimeoutExpired:
        return "Command timed out"

    except OSError as error:
        return str(error)


def collect_remote_diagnostics(server):
    if server not in REMOTE_SERVERS:
        return {
            "status": "skipped",
            "message": "No remote server configured for this alert",
            "server": server
        }

    config = REMOTE_SERVERS[server]
    destination = f"{config['user']}@{config['host']}"

    remote_command = (
        "echo 'HOSTNAME'; hostname; "
        "echo 'UPTIME'; uptime -p; "
        "echo 'MEMORY'; free -h; "
        "echo 'DISK'; df -h /"
    )

    try:
        result = subprocess.run(
            [
                "ssh",
                "-o", "BatchMode=yes",
                "-o", "ConnectTimeout=5",
                destination,
                remote_command
            ],
            capture_output=True,
            text=True,
            timeout=15
        )

        if result.returncode != 0:
            return {
                "status": "error",
                "server": server,
                "host": config["host"],
                "message": result.stderr.strip() or "SSH command failed"
            }

        return {
            "status": "success",
            "server": server,
            "host": config["host"],
            "output": result.stdout.strip()
        }

    except subprocess.TimeoutExpired:
        return {
            "status": "error",
            "server": server,
            "host": config["host"],
            "message": "Remote diagnostics timed out"
        }

    except OSError as error:
        return {
            "status": "error",
            "server": server,
            "host": config["host"],
            "message": str(error)
        }


def collect_diagnostics(incident=None):

    # Existing local SentinelOps diagnostics
    diagnostics = {
        "uptime": run_command(["uptime"]),
        "memory": run_command(["free", "-m"]),
        "disk": run_command(["df", "-h", "/"]),
        "docker_status": run_command(
            ["systemctl", "is-active", "docker"]
        ),
        "ssh_status": run_command(
            ["systemctl", "is-active", "ssh"]
        ),
        "network_connectivity": run_command(
            ["ping", "-c", "2", "-W", "2", "8.8.8.8"]
        ),
        "dns_check": run_command(
            ["getent", "hosts", "google.com"]
        )
    }

    # Identify the affected server
    server = incident.get("server", "unknown") if incident else "unknown"

    # Collect diagnostics from the actual remote server
    diagnostics["remote_diagnostics"] = (
        collect_remote_diagnostics(server)
    )

    return diagnostics
