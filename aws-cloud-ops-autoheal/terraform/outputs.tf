output "ops_node_public_ip" {
  description = "Public IP of the Cloud Ops monitoring and self-healing EC2 node"
  value       = aws_instance.ops_node.public_ip
}

output "backup_bucket_name" {
  description = "S3 bucket storing compressed backups and checksums"
  value       = aws_s3_bucket.ops_backups.bucket
}

output "vpc_id" {
  description = "VPC identifier created for the Cloud Ops environment"
  value       = aws_vpc.ops_vpc.id
}
