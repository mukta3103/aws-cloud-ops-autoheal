variable "aws_region" {
  description = "AWS region for provisioning resources"
  type        = string
  default     = "ap-south-1"
}

variable "project_name" {
  description = "Prefix for resource naming"
  type        = string
  default     = "cloud-ops-autoheal"
}

variable "instance_type" {
  description = "EC2 instance size for ops and app nodes"
  type        = string
  default     = "t3.small"
}

variable "key_pair_name" {
  description = "Existing EC2 SSH key pair name in AWS"
  type        = string
  default     = "mukta-ops-key"
}

variable "admin_cidr" {
  description = "Trusted CIDR block allowed for SSH access"
  type        = string
  default     = "203.0.113.10/32"
}

variable "backup_bucket_name" {
  description = "Globally unique S3 bucket name for compressed ops backups"
  type        = string
  default     = "yasasvi-cloud-ops-backups-ap-south-1"
}
