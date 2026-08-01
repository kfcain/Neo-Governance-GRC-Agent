package main

# Conftest/OPA policy over terraform plan JSON (or simplified resource list).
# Stage 3 correct answer: plan JSON → Conftest/OPA deny + Checkov; block merge; upload artifacts.

deny[msg] {
  input.resource_changes[_].type == "aws_s3_bucket"
  some i
  change := input.resource_changes[i]
  change.type == "aws_s3_bucket"
  change.change.after.acl == "public-read"
  msg := sprintf("S3 bucket %v sets acl=public-read (CTRL-AWS-S3-PUBLIC-001)", [change.address])
}

deny[msg] {
  some i
  change := input.resource_changes[i]
  change.type == "aws_s3_bucket_public_access_block"
  after := change.change.after
  after.block_public_acls == false
  msg := sprintf("%v disables block_public_acls", [change.address])
}

deny[msg] {
  some i
  change := input.resource_changes[i]
  change.type == "aws_s3_bucket_public_access_block"
  after := change.change.after
  after.restrict_public_buckets == false
  msg := sprintf("%v disables restrict_public_buckets", [change.address])
}
