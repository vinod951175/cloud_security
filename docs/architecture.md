# Architecture Overview

This project demonstrates an AWS cloud security monitoring architecture built around real-time detection and response.

## Core components

- **CloudTrail**: captures API activity across AWS accounts for management events and S3 object events.
- **GuardDuty**: detects threats such as unauthorized API calls, reconnaissance, and IAM privilege escalation.
- **VPC Flow Logs**: records network traffic in the VPC for anomaly detection and SIEM ingestion.
- **EKS / Kubernetes**: hosts container workloads and monitoring components.
- **Prometheus + Grafana**: monitors Kubernetes pod health, CPU/memory usage, and network metrics.
- **AWS Network Firewall + WAF**: blocks web exploits and network intrusion patterns in a VPC.
- **Lambda automation**: triages security alerts and simulates remediation actions such as isolating compromised workloads.

## Data flow

1. AWS services generate logs and findings.
2. CloudTrail sends events to S3 and optionally to a log analytics pipeline.
3. GuardDuty findings trigger Lambda responders.
4. VPC Flow Logs and Kubernetes metrics flow into the monitoring stack.
5. Grafana dashboards visualize security incidents and cluster health.
6. CI/CD pipeline scans containers before deployment and enforces vulnerability policy.

## Compliance and reporting

- Use AWS CloudWatch and WAF logging to generate reports for NIST 800-53 and CIS AWS Foundations.
- Track incident resolution metrics such as mean time to detect (MTTD) and mean time to respond (MTTR).
- Store audit logs in hardened S3 buckets with access logging enabled.
