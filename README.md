# AWS Cloud Security Monitoring Dashboard

This project is a sample AWS cloud security monitoring and incident response platform modeled after a real-time threat detection dashboard. It includes:

- AWS CloudTrail, GuardDuty, VPC Flow Logs, Network Firewall, and WAF monitoring
- EKS/Kubernetes monitoring with Prometheus + Grafana
- Python Lambda and incident response automation scripts
- ELK-style log ingestion and dashboarding guidance
- CI/CD pipeline with container vulnerability scanning

## Project structure

- `infra/` - Terraform templates for AWS security, logging, and EKS infrastructure
- `lambda/` - Python incident response and GuardDuty triage functions
- `app/` - Sample security dashboard application and Docker container
- `k8s/` - Kubernetes manifests for Prometheus, Grafana, and log collectors
- `.github/workflows/` - CI/CD pipeline for build, scan, and deploy checks
- `docs/` - Architecture and compliance notes

## Quick start

1. Configure AWS credentials locally.
2. Review `infra/variables.tf` and set values for `aws_region`, `account_id`, and other variables.
3. Run `terraform init` and `terraform apply` in `infra/`.
4. Build the dashboard container in `app/` and deploy it to EKS.
5. Apply the `k8s/` manifests to deploy Prometheus and Grafana.
6. Use `lambda/guardduty_responder.py` as the basis for automated incident workflows.

## S3 Log Collection

The sample `s3_log_collector.py` script pulls logs from AWS S3 buckets for CloudTrail, GuardDuty, and CloudWatch. To use it as a real example, populate these fields in the `main()` function:

- `buckets['cloudtrail']` = your CloudTrail S3 log bucket name
- `buckets['guardduty']` = your GuardDuty findings bucket name (if using S3 export)
- `buckets['cloudwatch']` = your CloudWatch Logs export bucket name
- `prefixes['cloudtrail']` = the CloudTrail prefix path (usually `AWSLogs/<account-id>/CloudTrail/`)
- `prefixes['guardduty']` = the GuardDuty export prefix path (for example `findings/`)
- `prefixes['cloudwatch']` = the CloudWatch Logs export prefix path (usually `AWSLogs/<account-id>/Logs/`)

Example values for a real AWS environment:

- `your-cloudtrail-log-bucket` → `my-org-cloudtrail-logs`
- `your-guardduty-findings-bucket` → `my-org-guardduty-findings`
- `your-cloudwatch-logs-bucket` → `my-org-cloudwatch-logs`
- `AWSLogs/` prefix → `AWSLogs/123456789012/CloudTrail/us-east-1/`

The script also expects valid AWS credentials in the environment or shared credentials file. It downloads `.gz` log objects and prints parsed records from each service.

## Notes

This scaffold is intended as a comprehensive starter for an AWS security monitoring project. It simulates a multi-account detection environment, supports threat triage workflows, and shows how to integrate observability and response automation.
