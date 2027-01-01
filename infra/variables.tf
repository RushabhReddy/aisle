variable "region" {
  description = "AWS region to run in"
  type        = string
  default     = "us-east-1"
}

variable "domain" {
  description = "Address of the site"
  type        = string
  default     = "aisle.rushabhctl.dev"
}

variable "alert_email" {
  description = "Where AWS sends spending alerts"
  type        = string
}

variable "monthly_budget_usd" {
  description = "Spending alerts are based on this amount. It doesn't stop anything by itself."
  type        = number
  default     = 25
}

variable "instance_type" {
  description = "Server size. Must be x86, because that's what the images are built for."
  type        = string
  default     = "t3.small"
}

variable "github_repo" {
  description = "Repo that may deploy"
  type        = string
  default     = "RushabhReddy/aisle"
}

variable "github_oidc_subject" {
  description = "Identity GitHub sends for the main branch. Repos created after July 15, 2026 include the owner and repo IDs."
  type        = string
  default     = "repo:RushabhReddy@20433504/aisle@1520293239:ref:refs/heads/main"
}

variable "create_github_oidc_provider" {
  description = "An AWS account can only have one. Set to false if yours already has it."
  type        = bool
  default     = true
}
