output "server_ip" {
  description = "Point the domain's A record here"
  value       = aws_eip.server.public_ip
}

output "github_variables" {
  description = "Add these in GitHub: Settings > Secrets and variables > Actions > Variables"
  value = {
    AWS_REGION      = var.region
    AWS_DEPLOY_ROLE = aws_iam_role.deploy.arn
    INSTANCE_ID     = aws_instance.server.id
    SITE_URL        = "https://${var.domain}"
  }
}

output "open_a_shell" {
  description = "Connects to the server without SSH"
  value       = "aws ssm start-session --region ${var.region} --target ${aws_instance.server.id}"
}
