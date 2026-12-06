# SentinelOps – Automated Linux Infrastructure Monitoring & Incident Response

SentinelOps is a hands-on DevOps and infrastructure monitoring project that monitors multiple Linux servers, detects infrastructure issues, processes alerts, collects diagnostic information, and maintains centralized incident logs.

The platform integrates Prometheus, Alertmanager, Grafana, Flask, Grafana Alloy, Loki, Ansible, and Terraform.

## Architecture

```text
       Linux Infrastructure
   ┌──────────────────────────┐
   │ SentinelOps Local (WSL)  │
   │ deploy-server            │
   │ ci-server                │
   └────────────┬─────────────┘
                │
          Node Exporter
                │
                ▼
           Prometheus
                │
          Alert Rules
                │
                ▼
          Alertmanager
                │
          Webhook (HTTP)
                │
                ▼
        Flask Incident API
                │
       ┌────────┼───────────┐
       ▼        ▼           ▼
 Classification Diagnostics Remediation
                  │
             SSH Remote
             Diagnostics
                  │
                  ▼
          Incident Verification
                  │
                  ▼
          JSONL Incident Logs
                  │
                  ▼
             Grafana Alloy
                  │
                  ▼
                 Loki
                  │
                  ▼
                Grafana
```

## Key Features

### 1. Multi-Server Monitoring
- Monitors three Linux environments.
- Uses Prometheus and Node Exporter.
- Collects CPU, memory, disk and system metrics.
- Identifies individual servers using Prometheus labels.

### 2. Automated Alerting
Configured Prometheus alert rules:
- HighCPUUsage
- HighMemoryUsage
- HighDiskUsage
- NodeExporterDown

Alertmanager forwards firing and resolved alerts to the Flask webhook.

### 3. Flask Incident Response
The Flask application:
- Receives Alertmanager webhook payloads.
- Extracts alert and server information.
- Classifies incidents by category and priority.
- Collects system diagnostics.
- Assesses possible remediation actions.
- Performs basic incident verification.
- Saves incident records in JSONL format.

### 4. Remote Server Diagnostics
Uses passwordless SSH authentication to collect information from remote Linux servers.

Configured servers:
- deploy-server – 192.168.56.101
- ci-server – 192.168.56.102

Remote diagnostics include:
- Hostname
- System uptime
- Memory usage
- Root filesystem usage

### 5. Incident Classification
Automatically categorizes incidents based on alert type.

Examples:
- HighCPUUsage → CPU
- HighMemoryUsage → Memory
- HighDiskUsage → Disk
- NodeExporterDown → Monitoring Service

Assigns incident priorities based on configured classification rules.

### 6. Remediation Assessment
Provides incident-specific remediation assessments.

Examples:
- CPU incidents: identifies high-CPU processes.
- Memory incidents: collects memory information.
- Disk incidents: provides manual cleanup recommendations.

Destructive automatic cleanup is not enabled.

### 7. Centralized Logging
- Stores incident records in JSONL format.
- Grafana Alloy collects application logs.
- Loki stores and indexes logs.
- Grafana Explore supports incident log queries.

### 8. Infrastructure Dashboards
Grafana dashboard includes:
- CPU utilization
- Memory utilization
- Disk utilization
- Server selection through dashboard variables

### 9. Ansible Automation
Uses an Ansible playbook to collect:
- System uptime
- Memory information
- Disk information

### 10. Terraform
Includes a local Terraform configuration demonstrating infrastructure-as-code using a local file resource.

## Technology Stack

| Category | Technologies |
|---|---|
| Operating Systems | Ubuntu Linux, WSL2 |
| Monitoring | Prometheus, Node Exporter |
| Alerting | Alertmanager |
| Visualization | Grafana |
| Application | Python, Flask |
| Remote Access | SSH |
| Logging | Grafana Alloy, Loki |
| Automation | Ansible |
| Infrastructure as Code | Terraform |
| Containers | Docker, Docker Compose |
| Version Control | Git, GitHub |

## Project Structure

```text
SentinelOps/
├── alertmanager/
├── ansible/
├── app/
│   ├── app.py
│   ├── diagnostics.py
│   ├── classifier.py
│   ├── remediation.py
│   └── verification.py
├── docs/
├── loki/
├── monitoring/
│   └── prometheus/
│       ├── prometheus.yml
│       └── rules/
│           └── alerts.yml
├── scripts/
├── terraform/
├── tests/
├── docker-compose.yml
└── README.md
```

## Installation and Setup

### Prerequisites
- Ubuntu Linux or WSL2
- Docker Engine
- Docker Compose
- Python 3
- Git
- Two additional Ubuntu Linux VMs for remote monitoring

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd SentinelOps
```

### 2. Start monitoring services

```bash
docker compose up -d
```

### 3. Configure Python environment

```bash
python3 -m venv app/venv
source app/venv/bin/activate
pip install flask
```

Install any additional Python dependencies required by the project.

### 4. Configure remote SSH access

Generate an SSH key:

```bash
ssh-keygen -t ed25519 -C "sentinelops"
```

Copy the public key to each remote server:

```bash
ssh-copy-id likesy@192.168.56.101
ssh-copy-id likesy@192.168.56.102
```

Verify connectivity:

```bash
ssh likesy@192.168.56.101 "hostname && uptime"
ssh likesy@192.168.56.102 "hostname && uptime"
```

Update the SSH usernames and IP addresses in the application configuration to match your environment.

### 5. Start Flask application

```bash
source app/venv/bin/activate
python app/app.py
```

The incident response API listens on port 5000.

### 6. Verify services

| Service | URL |
|---|---|
| Prometheus | http://localhost:9090 |
| Alertmanager | http://localhost:9093 |
| Grafana | http://localhost:3000 |
| Flask Health | http://localhost:5000/health |
| Loki Ready | http://localhost:3100/ready |

## Testing

Check Prometheus monitoring targets:

```bash
curl http://localhost:9090/api/v1/targets
```

Check Flask health:

```bash
curl http://localhost:5000/health
```

Test remote diagnostics:

```bash
cd app
python -c "from diagnostics import collect_remote_diagnostics; print(collect_remote_diagnostics('ci-server'))"
```

Inspect incident records:

```bash
cd ..
tail -n 1 logs/incidents.jsonl | python -m json.tool
```

Example Loki query:

```logql
{job="sentinelops-incidents"}
```

## Validation

The following integrations have been tested:
- Prometheus scraping all three Linux environments.
- Prometheus alert rules.
- Alertmanager webhook delivery.
- Flask incident processing.
- Automatic incident classification.
- Local and remote SSH diagnostics.
- JSONL incident logging.
- Grafana Alloy log collection.
- Loki log ingestion and querying.
- Grafana dashboard availability.
- Ansible playbook execution.
- Terraform local resource deployment.

## Future Enhancements

- Automated service recovery with controlled execution.
- Advanced incident correlation.
- Structured remote diagnostic results.
- Enhanced incident recovery verification.
- More infrastructure automation.
- Cloud infrastructure integration.
- Role-based incident management interface.

## Learning Outcomes

This project demonstrates practical experience with:
- Linux system administration concepts.
- Infrastructure monitoring and alerting.
- Python automation and REST APIs.
- SSH-based remote administration.
- Docker-based service deployment.
- Centralized logging and troubleshooting.
- Infrastructure automation using Ansible.
- Infrastructure as Code using Terraform.
- Git-based project management.

## Disclaimer

This is a personal DevOps learning project developed in a local virtualized lab environment. It is not a production-ready incident management platform.

---

**Project:** SentinelOps  
**Focus:** Linux | DevOps | Infrastructure Monitoring | Automation | Incident Response

## Project Screenshots

### Grafana Infrastructure Dashboard
![Grafana Dashboard](docs/screenshots/grafana_redacted.png)

### Prometheus Monitoring Targets
![Prometheus Targets](docs/screenshots/prometheus_redacted.png)

### Alertmanager
![Alertmanager](docs/screenshots/alertmanager_redacted.png)

### Loki Incident Logs
![Loki Incident Logs](docs/screenshots/loki_redacted.png)
