variable "aws_region" {
  description = "AWS region for the EKS cluster."
  type        = string
  default     = "ap-south-1"
}

variable "project_name" {
  type    = string
  default = "tejas-platform-demo"
}

variable "cluster_name" {
  type    = string
  default = "tejas-platform-eks"
}

variable "cluster_version" {
  description = "EKS Kubernetes version; verify AWS regional support before provisioning."
  type        = string
  default     = "1.34"
}

variable "node_instance_type" {
  description = "Worker node instance type. Check regional availability and cost."
  type        = string
  default     = "t3.medium"
}

variable "cluster_endpoint_public_access_cidrs" {
  description = "Restrict this to your public IP CIDR before applying; do not leave open to the internet."
  type        = list(string)
  nullable    = false
}
