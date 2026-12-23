output "region" {
  value = var.region
}

output "cluster_name" {
  value = aws_eks_cluster.main.name
}

output "vpc_id" {
  value = aws_vpc.main.id
}

output "ecr_repository_url" {
  value = aws_ecr_repository.frontend.repository_url
}

output "mariadb_secret_arn" {
  value = aws_secretsmanager_secret.mariadb.arn
}

output "alb_name" {
  value = local.names.alb
}

output "operator_source_ranges" {
  value = var.operator_source_ranges
}

# Taxonomy for things Terraform does not create directly: the ALB (via the
# load balancer controller's defaultTags) and the Kubernetes workload labels.
output "aws_tags" {
  value = local.tags
}

output "k8s_labels" {
  value = local.k8s_labels
}

output "kubeconfig_command" {
  value = "aws eks update-kubeconfig --region ${var.region} --name ${aws_eks_cluster.main.name}"
}
