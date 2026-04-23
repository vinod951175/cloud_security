output "vpc_id" {
  value = aws_vpc.monitoring_vpc.id
}

output "flow_log_bucket" {
  value = aws_s3_bucket.flow_log_bucket.bucket
}

output "waf_arn" {
  value = aws_wafv2_web_acl.web_acl.arn
}
