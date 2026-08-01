# Stage 3 — GOOD change: private evidence-style bucket
resource "aws_s3_bucket" "analytics_export" {
  bucket = "northstar-analytics-export-2026"
}

resource "aws_s3_bucket_public_access_block" "analytics_export" {
  bucket                  = aws_s3_bucket.analytics_export.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_server_side_encryption_configuration" "analytics_export" {
  bucket = aws_s3_bucket.analytics_export.id
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "aws:kms"
    }
  }
}

resource "aws_s3_bucket_versioning" "analytics_export" {
  bucket = aws_s3_bucket.analytics_export.id
  versioning_configuration { status = "Enabled" }
}
