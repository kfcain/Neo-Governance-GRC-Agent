provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      Project     = "ai-grc-lab"
      ManagedBy   = "terraform"
      LabMode     = var.lab_mode
      CostCenter  = "learning"
      Environment = "lab"
    }
  }
}
