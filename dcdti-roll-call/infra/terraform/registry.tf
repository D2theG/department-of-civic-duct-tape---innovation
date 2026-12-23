# The only image Roll Call builds itself: the rebranded Unguard frontend.
# Every other service runs the pinned upstream image from ghcr.io.
resource "aws_ecr_repository" "frontend" {
  name                 = local.names.ecr
  image_tag_mutability = "MUTABLE"
  force_delete         = true # lab stack: destroy removes pushed images too

  image_scanning_configuration {
    scan_on_push = true
  }

  tags = {

    component = local.component.registry

    yor_trace = "cb0aca28-fc8c-46a2-a94f-0f0529f079ee"

  }
}

resource "aws_ecr_lifecycle_policy" "frontend" {
  repository = aws_ecr_repository.frontend.name
  policy = jsonencode({
    rules = [{
      rulePriority = 1
      description  = "Keep the last 10 images"
      selection    = { tagStatus = "any", countType = "imageCountMoreThan", countNumber = 10 }
      action       = { type = "expire" }
    }]
  })
}
