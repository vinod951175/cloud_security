variable "aws_region" {
  description = "AWS region for deployment"
  type        = string
  default     = "us-east-1"
}

variable "resource_prefix" {
  description = "Prefix for all deployed resources"
  type        = string
  default     = "cloud-secure"
}

variable "cloudtrail_bucket_name" {
  description = "S3 bucket name for CloudTrail logs"
  type        = string
  default     = "cloud-secure-cloudtrail-logs"
}
