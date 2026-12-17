module "vpc" {
  source  = "terraform-aws-modules/vpc/aws"
  version = "5.21.0"
  name = "${var.project_name}-vpc"
  cidr = var.vpc_cidr
  azs = var.availability_zones
  public_subnets = var.public_subnets
  private_subnets = var.private_subnets
  enable_nat_gateway = true
  single_nat_gateway = true
  enable_dns_hostnames = true
  enable_dns_support = true
  public_subnet_tags = { "kubernetes.io/role/elb" = "1" }
  private_subnet_tags = { "kubernetes.io/role/internal-elb" = "1" }
  tags = { Project = var.project_name }
}
module "eks" {
  source  = "terraform-aws-modules/eks/aws"
  version = "20.37.1"
  cluster_name = "${var.project_name}-eks"
  cluster_version = var.cluster_version
  cluster_endpoint_public_access = true
  cluster_endpoint_private_access = true
  vpc_id = module.vpc.vpc_id
  subnet_ids = module.vpc.private_subnets
  enable_irsa = true
  eks_managed_node_groups = {
    general = {
      instance_types = var.node_instance_types
      min_size = var.min_capacity
      max_size = var.max_capacity
      desired_size = var.desired_capacity
      capacity_type = "ON_DEMAND"
    }
  }
  tags = { Project = var.project_name }
}
locals {
  services = toset([
    "user-service", "restaurant-service", "menu-service", "search-service",
    "cart-service", "order-service", "payment-service", "inventory-service",
    "delivery-service", "tracking-service", "notification-service", "review-service",
    "api-gateway", "frontend"
  ])
}
resource "aws_ecr_repository" "service" {
  for_each = local.services
  name = "${var.project_name}-${each.value}"
  image_tag_mutability = "MUTABLE"
  image_scanning_configuration { scan_on_push = true }
  force_delete = false
  tags = { Project = var.project_name }
}
