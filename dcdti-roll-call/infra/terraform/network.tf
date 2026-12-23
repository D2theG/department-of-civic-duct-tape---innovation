# Two public subnets, no NAT gateway: nodes get public IPs (cheaper, and a
# deliberate CSPM finding, DCDTI-STD-001 §8.3). Inbound is still limited by
# the security groups; only the ALB listens to the operator ranges.
data "aws_availability_zones" "available" {
  state = "available"
  filter {
    name   = "opt-in-status"
    values = ["opt-in-not-required"]
  }
}

locals {
  azs = slice(data.aws_availability_zones.available.names, 0, 2)
}

resource "aws_vpc" "main" {
  cidr_block           = "10.42.0.0/16"
  enable_dns_support   = true
  enable_dns_hostnames = true
  tags = {
    Name      = local.names.vpc
    component = local.component.platform
    yor_trace = "cb45fb5e-ecd2-4203-9039-a50afad4245a"
  }
}

resource "aws_internet_gateway" "main" {
  vpc_id = aws_vpc.main.id
  tags = {
    Name      = "igw-${local.name}"
    component = local.component.platform
    yor_trace = "7002bb8b-c14e-4256-8608-a09b68cac1f2"
  }
}

resource "aws_subnet" "public" {
  count                   = length(local.azs)
  vpc_id                  = aws_vpc.main.id
  availability_zone       = local.azs[count.index]
  cidr_block              = cidrsubnet(aws_vpc.main.cidr_block, 4, count.index)
  map_public_ip_on_launch = true
  tags = {
    Name                                           = "snet-${local.name}-public-${local.azs[count.index]}"
    component                                      = local.component.platform
    "kubernetes.io/role/elb"                       = "1"
    "kubernetes.io/cluster/${local.names.cluster}" = "shared"
    yor_trace                                      = "922a75ae-2bcf-477a-9809-42f967d90673"
  }
}

resource "aws_route_table" "public" {
  vpc_id = aws_vpc.main.id
  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.main.id
  }
  tags = {
    Name      = "rt-${local.name}-public"
    component = local.component.platform
    yor_trace = "ff297872-8790-4b93-a7b2-59d1d41f9498"
  }
}

resource "aws_route_table_association" "public" {
  count          = length(aws_subnet.public)
  subnet_id      = aws_subnet.public[count.index].id
  route_table_id = aws_route_table.public.id
}

# --- VPC flow logs -> CloudWatch (telemetry for Cortex, DCDTI-STD-001 §8.4) ------
resource "aws_cloudwatch_log_group" "flow" {
  name              = "/dcdti/${local.lo}/roll-call/vpc-flow"
  retention_in_days = 14
  tags = {
    component = local.component.platform
    yor_trace = "3cfcb72e-092d-4f19-bd3a-1b9d2959d29d"
  }
}

resource "aws_iam_role" "flow" {
  name = "${local.name}-vpc-flow"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "vpc-flow-logs.amazonaws.com" }
      Action    = "sts:AssumeRole"
      Condition = { StringEquals = { "aws:SourceAccount" = data.aws_caller_identity.current.account_id } }
    }]
  })
  tags = {
    component = local.component.identity
    yor_trace = "33673cd1-76bd-4e3c-82c2-fe2f7bf2eb7c"
  }
}

resource "aws_iam_role_policy" "flow" {
  name = "write-flow-logs"
  role = aws_iam_role.flow.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect   = "Allow"
      Action   = ["logs:CreateLogStream", "logs:PutLogEvents", "logs:DescribeLogStreams"]
      Resource = "${aws_cloudwatch_log_group.flow.arn}:*"
    }]
  })
}

resource "aws_flow_log" "vpc" {
  vpc_id               = aws_vpc.main.id
  traffic_type         = "ALL"
  log_destination_type = "cloud-watch-logs"
  log_destination      = aws_cloudwatch_log_group.flow.arn
  iam_role_arn         = aws_iam_role.flow.arn
  tags = {
    component = local.component.platform
    yor_trace = "2d6417e7-c20c-4dfb-842c-a8939a10b7c5"
  }
}
