import subprocess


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


def collect_diagnostics():
    diagnostics = {
        "uptime": run_command(["uptime"]),
        "memory": run_command(["free", "-m"]),
        "disk": run_command(["df", "-h", "/"]),
        "docker_status": run_command(["systemctl", "is-active", "docker"]),
        "ssh_status": run_command(["systemctl", "is-active", "ssh"]),
        "network_connectivity": run_command(
            ["ping", "-c", "2", "-W", "2", "8.8.8.8"]
        ),
        "dns_check": run_command(
            ["getent", "hosts", "google.com"]
        )
    }

    return diagnostics
