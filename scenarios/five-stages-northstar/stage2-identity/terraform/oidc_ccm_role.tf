# Stage 2 — runtime identity for the nightly CCM job
# Pattern orgs actually use: GitHub Actions OIDC → AWS role (no long-lived keys)
# → read Okta token from Secrets Manager → PutObject-only to evidence bucket.

terraform {
  required_version = ">= 1.5.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

variable "github_org" { type = string }
variable "github_repo" { type = string }
variable "aws_account_id" { type = string }

data "aws_iam_openid_connect_provider" "github" {
  url = "https://token.actions.githubusercontent.com"
}

# Evidence vault — object lock optional in prod; versioning on
resource "aws_s3_bucket" "ccm_evidence" {
  bucket = "northstar-ccm-evidence-prod"
}

resource "aws_s3_bucket_versioning" "ccm_evidence" {
  bucket = aws_s3_bucket.ccm_evidence.id
  versioning_configuration { status = "Enabled" }
}

resource "aws_s3_bucket_public_access_block" "ccm_evidence" {
  bucket                  = aws_s3_bucket.ccm_evidence.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_server_side_encryption_configuration" "ccm_evidence" {
  bucket = aws_s3_bucket.ccm_evidence.id
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "aws:kms"
    }
    bucket_key_enabled = true
  }
}

# Role assumed by GitHub Actions via OIDC — NOT a laptop access key
resource "aws_iam_role" "ccm_okta_mfa" {
  name = "ccm-okta-mfa-github"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect = "Allow"
      Principal = {
        Federated = data.aws_iam_openid_connect_provider.github.arn
      }
      Action = "sts:AssumeRoleWithWebIdentity"
      Condition = {
        StringEquals = {
          "token.actions.githubusercontent.com:aud" = "sts.amazonaws.com"
        }
        StringLike = {
          "token.actions.githubusercontent.com:sub" = "repo:${var.github_org}/${var.github_repo}:ref:refs/heads/main"
        }
      }
    }]
  })
}

resource "aws_iam_role_policy" "ccm_okta_mfa" {
  name = "ccm-okta-mfa-least-privilege"
  role = aws_iam_role.ccm_okta_mfa.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid      = "PutEvidenceOnly"
        Effect   = "Allow"
        Action   = ["s3:PutObject", "s3:PutObjectTagging"]
        Resource = "${aws_s3_bucket.ccm_evidence.arn}/CTRL-IAM-MFA-001/*"
      },
      {
        Sid      = "ReadOktaToken"
        Effect   = "Allow"
        Action   = ["secretsmanager:GetSecretValue"]
        Resource = "arn:aws:secretsmanager:*:${var.aws_account_id}:secret:ccm/okta/api-token-*"
      },
      {
        Sid      = "DenyEverythingElseExplicit"
        Effect   = "Deny"
        NotAction = [
          "s3:PutObject",
          "s3:PutObjectTagging",
          "secretsmanager:GetSecretValue",
          "sts:GetCallerIdentity"
        ]
        Resource = "*"
      }
    ]
  })
}

output "ccm_role_arn" {
  value = aws_iam_role.ccm_okta_mfa.arn
}

output "evidence_bucket" {
  value = aws_s3_bucket.ccm_evidence.bucket
}
