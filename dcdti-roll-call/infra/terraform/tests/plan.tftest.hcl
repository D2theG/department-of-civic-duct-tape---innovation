# Offline plan checks with a mocked AWS provider: `terraform test` (no account
# or credentials needed). Runs in the pipeline's plan stage before the plan.
mock_provider "aws" {
  mock_data "aws_availability_zones" {
    defaults = { names = ["us-east-2a", "us-east-2b", "us-east-2c"] }
  }
  mock_data "aws_caller_identity" {
    defaults = { account_id = "123456789012" }
  }
  mock_data "aws_partition" {
    defaults = { partition = "aws" }
  }
}

mock_provider "random" {}

variables {
  lab_owner              = "dgabel"
  lab_owner_email        = "owner@example.org"
  lab_ttl_date           = "2027-01-21"
  operator_source_ranges = ["203.0.113.7/32"]
}

run "department_level_tags" {
  command = plan

  assert {
    condition     = local.tags.org == "dcdti" && local.tags.division == "os" && local.tags.sub_org == "opa" && local.tags.owned_by == "opa" && local.tags.app == "dcdti-roll-call"
    error_message = "Roll Call must be tagged org=dcdti, division=os, sub_org=opa, owned_by=opa, app=dcdti-roll-call."
  }
  assert {
    condition     = local.tags.env == "prod" && local.tags.criticality == "high" && local.tags.lab_owner == "dgabel"
    error_message = "Core Six tags wrong."
  }
  assert {
    condition     = !contains(keys(local.k8s_labels), "lab_owner_email")
    error_message = "Kubernetes labels must not carry the email."
  }
}

run "network_and_cluster" {
  command = plan

  assert {
    condition     = length(aws_subnet.public) == 2 && aws_subnet.public[0].availability_zone != aws_subnet.public[1].availability_zone
    error_message = "Expected two public subnets in two AZs."
  }
  assert {
    condition     = aws_subnet.public[0].tags["kubernetes.io/role/elb"] == "1"
    error_message = "Public subnets need the ELB role tag for the load balancer controller."
  }
  assert {
    condition     = aws_eks_cluster.main.access_config[0].authentication_mode == "API"
    error_message = "EKS must use access entries (API mode)."
  }
  assert {
    condition     = length(aws_eks_cluster.main.enabled_cluster_log_types) == 3
    error_message = "EKS control-plane logs (api, audit, authenticator) must be on."
  }
  assert {
    condition     = length(local.names.alb) <= 32
    error_message = "ALB name too long."
  }
}

run "long_owner_and_other_region" {
  command = plan
  variables {
    lab_owner = "a-very-long-owner-xy"
    region    = "eu-west-1"
  }
  assert {
    condition     = length(local.names.alb) <= 32
    error_message = "ALB name must be truncated to 32 characters."
  }
}

run "rejects_bad_cidr" {
  command = plan
  variables {
    operator_source_ranges = ["not-a-cidr"]
  }
  expect_failures = [var.operator_source_ranges]
}

# Taxonomy parent rule (DCDTI-STD-001 rev 1.3 §2.1): a unit must belong to
# its division.
run "rejects_unit_outside_its_division" {
  command = plan

  module {
    source = "./modules/dcdti-taxonomy"
  }

  variables {
    division  = "os"
    sub_org   = "cpe"
    lab_owner = "dgabel"
  }

  expect_failures = [var.sub_org]
}
