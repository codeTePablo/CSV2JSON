provider "aws" {
  region = var.region
}


# S3 bucket
module "s3" {
  source      = "./modules/s3"
  bucket_name = var.s3_bucket
}


# ECR
module "ecr" {
  source = "./modules/ecr"
  name   = var.ecr_name
}


# (Opcional) EKS
module "eks" {
  source       = "./modules/eks"
  cluster_name = var.cluster_name
}
