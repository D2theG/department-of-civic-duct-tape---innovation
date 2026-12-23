# --- control plane ------------------------------------------------------------------
resource "aws_iam_role" "cluster" {
  name = "${local.name}-eks-cluster"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "eks.amazonaws.com" }
      Action    = ["sts:AssumeRole", "sts:TagSession"]
    }]
  })
  tags = {
    component = local.component.identity
    yor_trace = "d307969f-0687-40b7-a4ee-a6b861ed9cfd"
  }
}

resource "aws_iam_role_policy_attachment" "cluster" {
  role       = aws_iam_role.cluster.name
  policy_arn = "arn:${data.aws_partition.current.partition}:iam::aws:policy/AmazonEKSClusterPolicy"
}

resource "aws_cloudwatch_log_group" "eks" {
  # EKS writes control-plane logs to this exact name.
  name              = "/aws/eks/${local.names.cluster}/cluster"
  retention_in_days = 14
  tags = {
    component = local.component.cluster
    yor_trace = "cafb6afc-bb25-45d7-bfb1-2cceb3d677e6"
  }
}

resource "aws_eks_cluster" "main" {
  name     = local.names.cluster
  version  = var.kubernetes_version
  role_arn = aws_iam_role.cluster.arn

  access_config {
    authentication_mode = "API"
    # The identity that creates the cluster (the pipeline's build role) is admin.
    bootstrap_cluster_creator_admin_permissions = true
  }

  vpc_config {
    subnet_ids = aws_subnet.public[*].id
    # Public API endpoint open to the internet: CodeBuild has no fixed egress
    # IP. Deliberate finding (DCDTI-STD-001 §8.3); authentication still applies.
    endpoint_public_access  = true
    endpoint_private_access = true
    public_access_cidrs     = ["0.0.0.0/0"]
  }

  enabled_cluster_log_types = ["api", "audit", "authenticator"]

  tags = {

    component = local.component.cluster

    yor_trace = "d6e78483-ba7e-42e4-b6d5-9c786cecaa48"

  }

  depends_on = [aws_iam_role_policy_attachment.cluster, aws_cloudwatch_log_group.eks]
}

# --- worker nodes ---------------------------------------------------------------------
resource "aws_iam_role" "node" {
  name = "${local.name}-eks-node"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "ec2.amazonaws.com" }
      Action    = "sts:AssumeRole"
    }]
  })
  tags = {
    component = local.component.identity
    yor_trace = "8ebab027-1603-4700-9af4-a709401673c0"
  }
}

resource "aws_iam_role_policy_attachment" "node" {
  for_each = toset([
    "AmazonEKSWorkerNodePolicy",
    "AmazonEKS_CNI_Policy",
    "AmazonEC2ContainerRegistryReadOnly",
    "AmazonSSMManagedInstanceCore", # Session Manager, and a path for agent installs
  ])
  role       = aws_iam_role.node.name
  policy_arn = "arn:${data.aws_partition.current.partition}:iam::aws:policy/${each.value}"
}

resource "aws_eks_node_group" "main" {
  cluster_name    = aws_eks_cluster.main.name
  node_group_name = local.names.node_group
  node_role_arn   = aws_iam_role.node.arn
  subnet_ids      = aws_subnet.public[*].id
  ami_type        = "AL2023_x86_64_STANDARD"
  instance_types  = [var.node_instance_type]
  capacity_type   = "ON_DEMAND"
  disk_size       = 30

  scaling_config {
    desired_size = var.node_count
    min_size     = 1
    max_size     = var.node_count + 1
  }

  update_config {
    max_unavailable = 1
  }

  labels = { "dcdti.org/app" = "dcdti-roll-call" }

  tags = {

    Name = local.names.node_group

    component = local.component.cluster

    yor_trace = "0a37f54f-5496-42c3-b7c0-ad22de927c26"

  }

  depends_on = [aws_iam_role_policy_attachment.node, aws_eks_addon.vpc_cni]
}

# --- add-ons (versions: the cluster's default) ---------------------------------------------
resource "aws_eks_addon" "vpc_cni" {
  cluster_name = aws_eks_cluster.main.name
  addon_name   = "vpc-cni"
  tags = {
    component = local.component.cluster
    yor_trace = "39a5747a-33c7-4528-bf72-35b4ecab0812"
  }
}

resource "aws_eks_addon" "kube_proxy" {
  cluster_name = aws_eks_cluster.main.name
  addon_name   = "kube-proxy"
  tags = {
    component = local.component.cluster
    yor_trace = "b7fea873-3954-4c60-91aa-0dc3aba4ee7c"
  }
}

resource "aws_eks_addon" "pod_identity" {
  cluster_name = aws_eks_cluster.main.name
  addon_name   = "eks-pod-identity-agent"
  tags = {
    component = local.component.cluster
    yor_trace = "d2bbd026-129a-4a4e-a3b1-2985ae04adac"
  }
}

resource "aws_eks_addon" "coredns" {
  cluster_name = aws_eks_cluster.main.name
  addon_name   = "coredns"
  tags = {
    component = local.component.cluster
    yor_trace = "5ab6971b-a00c-49ae-97ca-c17baebc1988"
  }
  depends_on = [aws_eks_node_group.main] # needs nodes to become ACTIVE
}

# --- kubectl access for people ----------------------------------------------------------
resource "aws_eks_access_entry" "admin" {
  for_each      = toset(var.eks_admin_principals)
  cluster_name  = aws_eks_cluster.main.name
  principal_arn = each.value
  tags          = { component = local.component.identity }
}

resource "aws_eks_access_policy_association" "admin" {
  for_each      = toset(var.eks_admin_principals)
  cluster_name  = aws_eks_cluster.main.name
  principal_arn = each.value
  policy_arn    = "arn:${data.aws_partition.current.partition}:eks::aws:cluster-access-policy/AmazonEKSClusterAdminPolicy"
  access_scope {
    type = "cluster"
  }
  depends_on = [aws_eks_access_entry.admin]
}

# --- AWS Load Balancer Controller identity (EKS Pod Identity) -------------------------------
resource "aws_iam_role" "lbc" {
  name = "${local.name}-aws-lb-controller"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "pods.eks.amazonaws.com" }
      Action    = ["sts:AssumeRole", "sts:TagSession"]
    }]
  })
  tags = {
    component = local.component.identity
    yor_trace = "6727003f-e804-4788-9993-ea1cc1917d43"
  }
}

resource "aws_iam_policy" "lbc" {
  name        = "${local.name}-aws-lb-controller"
  description = "AWS Load Balancer Controller v3.8.0 (upstream docs/install/iam_policy.json)."
  policy      = file("${path.module}/policies/aws-load-balancer-controller-v3.8.0.json")
  tags = {
    component = local.component.identity
    yor_trace = "898268b4-411c-48d1-8d1f-c635418e0028"
  }
}

resource "aws_iam_role_policy_attachment" "lbc" {
  role       = aws_iam_role.lbc.name
  policy_arn = aws_iam_policy.lbc.arn
}

resource "aws_eks_pod_identity_association" "lbc" {
  cluster_name    = aws_eks_cluster.main.name
  namespace       = "kube-system"
  service_account = "aws-load-balancer-controller"
  role_arn        = aws_iam_role.lbc.arn
  tags            = { component = local.component.identity }
  depends_on      = [aws_eks_addon.pod_identity]
}
