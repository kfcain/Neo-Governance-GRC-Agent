# Stage 3 — BAD PR: public bucket (must be denied by PaC)
resource "aws_s3_bucket" "analytics_export" {
  bucket = "northstar-analytics-export-2026"
  # Intentionally unsafe — training fixture
  acl    = "public-read"
}

resource "aws_s3_bucket_public_access_block" "analytics_export" {
  bucket = aws_s3_bucket.analytics_export.id

  block_public_acls       = false
  block_public_policy     = false
  ignore_public_acls      = false
  restrict_public_buckets = false
}
