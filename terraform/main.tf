terraform {
  required_version = ">= 1.0"
}

resource "local_file" "sentinelops_config" {
  filename = "${path.module}/sentinelops-info.txt"

  content = <<-EOT
    Project: SentinelOps
    Purpose: Linux Monitoring and Incident Response
    Monitoring: Prometheus and Grafana
    Logging: Loki and Grafana Alloy
    Automation: Ansible and Terraform
  EOT
}
