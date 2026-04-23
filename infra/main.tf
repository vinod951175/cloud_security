terraform {
  required_version = ">= 1.3"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = ">= 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

resource "aws_s3_bucket" "cloudtrail_logs" {
  bucket = var.cloudtrail_bucket_name
  acl    = "private"
  force_destroy = true

  versioning {
    enabled = true
  }

  lifecycle_rule {
    enabled = true
    expiration {
      days = 90
    }
  }
}

resource "aws_cloudtrail" "main" {
  name                          = "security-monitoring-trail"
  s3_bucket_name                = aws_s3_bucket.cloudtrail_logs.id
  include_global_service_events = true
  is_multi_region_trail         = true
  enable_log_file_validation    = true
  event_selector {
    read_write_type           = "All"
    include_management_events = true
    data_resource {
      type = "AWS::S3::Object"
      values = ["arn:aws:s3:::"]
    }
  }
}

resource "aws_guardduty_detector" "main" {
  enable = true
}

resource "aws_s3_bucket" "flow_log_bucket" {
  bucket = "${var.resource_prefix}-vpc-flow-logs"
  acl    = "private"
  force_destroy = true
}

resource "aws_vpc" "monitoring_vpc" {
  cidr_block = "10.0.0.0/16"
  tags = {
    Name = "monitoring-vpc"
  }
}

resource "aws_subnet" "private" {
  count                   = 2
  vpc_id                  = aws_vpc.monitoring_vpc.id
  cidr_block              = cidrsubnet(aws_vpc.monitoring_vpc.cidr_block, 8, count.index)
  availability_zone       = data.aws_availability_zones.available.names[count.index]
  map_public_ip_on_launch = false
}

resource "aws_flow_log" "vpc_flow_log" {
  log_destination      = aws_s3_bucket.flow_log_bucket.arn
  traffic_type         = "ALL"
  vpc_id               = aws_vpc.monitoring_vpc.id
  log_destination_type = "s3"
}

resource "aws_iam_role" "eks_cluster_role" {
  name = "${var.resource_prefix}-eks-cluster-role"
  assume_role_policy = data.aws_iam_policy_document.eks_assume_role_policy.json
}

resource "aws_iam_role_policy_attachment" "eks_cluster_AmazonEKSClusterPolicy" {
  role       = aws_iam_role.eks_cluster_role.name
  policy_arn = "arn:aws:iam::aws:policy/AmazonEKSClusterPolicy"
}

data "aws_iam_policy_document" "eks_assume_role_policy" {
  statement {
    actions = ["sts:AssumeRole"]
    principals {
      type        = "Service"
      identifiers = ["eks.amazonaws.com"]
    }
  }
}

resource "aws_eks_cluster" "security_eks" {
  name     = "${var.resource_prefix}-eks-cluster"
  role_arn = aws_iam_role.eks_cluster_role.arn

  vpc_config {
    subnet_ids = aws_subnet.private[*].id
  }

  depends_on = [aws_iam_role_policy_attachment.eks_cluster_AmazonEKSClusterPolicy]
}

resource "aws_networkfirewall_firewall_policy" "security_policy" {
  name = "${var.resource_prefix}-network-firewall-policy"
  firewall_policy {
    stateless_rule_group_references = []
    stateful_rule_group_references  = []
  }
}

resource "aws_wafv2_web_acl" "web_acl" {
  name        = "${var.resource_prefix}-waf-acl"
  scope       = "REGIONAL"
  default_action { allow = {} }
  visibility_config {
    cloudwatch_metrics_enabled = true
    metric_name                = "security-waf-metric"
    sampled_requests_enabled   = true
  }
  rule {
    name     = "AWSManagedCommonRuleSet"
    priority = 1
    override_action { none = {} }
    statement {
      managed_rule_group_statement {
        name        = "AWSManagedRulesCommonRuleSet"
        vendor_name = "AWS"
      }
    }
    visibility_config {
      sampled_requests_enabled   = true
      cloudwatch_metrics_enabled = true
      metric_name                = "common-rule-metric"
    }
  }
}

output "cloudtrail_bucket" {
  value = aws_s3_bucket.cloudtrail_logs.bucket
}

output "guardduty_detector_id" {
  value = aws_guardduty_detector.main.id
}

output "eks_cluster_name" {
  value = aws_eks_cluster.security_eks.name
}
