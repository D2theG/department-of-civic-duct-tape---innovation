# Department level: division hq / sub_org ost, the Office of the Secretary of
# Tape (DCDTI-STD-001 rev 1.3 §1.1, §8). org defaults to dcdti.
module "taxonomy" {
  source = "./modules/dcdti-taxonomy"

  division        = "hq"
  sub_org         = "ost"
  app             = "dcdti-roll-call"
  lab_owner       = var.lab_owner
  lab_owner_email = var.lab_owner_email
  lab_ttl_date    = var.lab_ttl_date
  sec_plane       = var.sec_plane
}

data "aws_caller_identity" "current" {}
data "aws_partition" "current" {}

locals {
  lo = var.lab_owner

  # One environment (prod / high, DCDTI-STD-001 §8.2).
  tags = module.taxonomy.aws_tags["prod"]

  # Kubernetes labels cannot hold '@', so the workload labels omit the email.
  k8s_labels = module.taxonomy.labels["prod"]

  # component tag (DCDTI-STD-001 §2.2)
  component = {
    platform   = "platform"   # VPC, subnets, flow logs
    cluster    = "cluster"    # EKS control plane, nodes, add-ons
    identity   = "identity"   # IAM roles for EKS and its controllers
    registry   = "registry"   # ECR repository for the branded frontend
    data_store = "data-store" # MariaDB credential
  }

  name = "dcdti-${local.lo}-roll-call"

  names = {
    vpc        = "vpc-${local.name}"
    cluster    = "eks-${local.name}"
    node_group = "ng-${local.name}"
    ecr        = "dcdti-${local.lo}/roll-call-frontend"
    alb        = substr("alb-${local.name}", 0, 32) # ALB names are at most 32 characters
    secret_db  = "dcdti/${local.lo}/roll-call/mariadb-root"
  }
}
