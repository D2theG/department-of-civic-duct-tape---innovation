terraform {
  required_version = ">= 1.9"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.75"
    }
    random = {
      source  = "hashicorp/random"
      version = "~> 3.9"
    }
  }

  # State: S3 (partial config). CodeBuild passes bucket/key/region with
  # -backend-config; locally use `make tf-init` with backend.hcl, or
  # `terraform init -backend=false` to validate only.
  backend "s3" {}
}

provider "aws" {
  region = var.region

  # Every resource gets the taxonomy tags (DCDTI-STD-001 §2) without having to
  # repeat them; resources add only their component tag.
  default_tags {
    tags = local.tags
  }
}
