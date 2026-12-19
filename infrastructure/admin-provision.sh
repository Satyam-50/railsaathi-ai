#!/usr/bin/env bash
# Admin-only setup for the approved RailSaathi AI deployment.
# Optional argument: named admin profile. With no argument, uses the current
# AWS CLI credentials (for example, the temporary AWS CloudShell session).
set -euo pipefail

PROFILE="${1:-}"
REGION="ap-south-1"
DEVELOPER="RailSaathi-Developer"
BASE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
POL="$BASE/policies"

aws_call() {
  if [ -n "$PROFILE" ]; then
    aws --profile "$PROFILE" "$@"
  else
    aws "$@"
  fi
}

ACCOUNT="$(aws_call sts get-caller-identity --query Account --output text)"
ARN="$(aws_call sts get-caller-identity --query Arn --output text)"
if [ "$ACCOUNT" != "687350478026" ]; then
  echo "Unexpected AWS account. Stop." >&2
  exit 1
fi
if [[ "$ARN" != arn:aws:iam::687350478026:* ]]; then
  echo "Unexpected identity type. Stop." >&2
  exit 1
fi
echo "Account ${ACCOUNT} verified."

BOUNDARY="arn:aws:iam::${ACCOUNT}:policy/railsaathi-execution-boundary"
CFN_POLICY="arn:aws:iam::${ACCOUNT}:policy/railsaathi-cloudformation-execution"
BUCKET="railsaathi-demo-artifacts-${ACCOUNT}-${REGION}"

ensure_policy() {
  local name="$1" file="$2"
  local arn="arn:aws:iam::${ACCOUNT}:policy/${name}"
  if aws_call iam get-policy --policy-arn "$arn" >/dev/null 2>&1; then
    echo "Policy exists: ${name}"
  else
    aws_call iam create-policy --policy-name "$name" --policy-document "file://${POL}/${file}" >/dev/null
    echo "Created policy: ${name}"
  fi
}

ensure_policy railsaathi-execution-boundary runtime-boundary.json
ensure_policy railsaathi-cloudformation-execution cloudformation-execution-policy.json
ensure_policy railsaathi-deployment-access deployment-access.json
ensure_policy railsaathi-artifact-upload artifact-upload.json
ensure_policy railsaathi-change-set-execute change-set-execute.json
ensure_policy railsaathi-cloud-testing cloud-testing.json
ensure_policy railsaathi-rollback-cleanup rollback-cleanup.json
ensure_policy railsaathi-artifact-cleanup-admin artifact-cleanup-admin.json

ensure_role() {
  local role="$1" trust="$2" boundary="$3" inline_name="${4:-}" inline_file="${5:-}"
  if aws_call iam get-role --role-name "$role" >/dev/null 2>&1; then
    echo "Role exists: ${role}"
  else
    aws_call iam create-role --role-name "$role" \
      --assume-role-policy-document "file://${POL}/${trust}" \
      --permissions-boundary "$boundary" >/dev/null
    echo "Created role: ${role}"
  fi
  if [ -n "$inline_name" ]; then
    aws_call iam put-role-policy --role-name "$role" \
      --policy-name "$inline_name" \
      --policy-document "file://${POL}/${inline_file}" >/dev/null
  fi
  local actual
  actual="$(aws_call iam get-role --role-name "$role" \
    --query 'Role.PermissionsBoundary.PermissionsBoundaryArn' --output text)"
  if [ "$actual" != "$boundary" ]; then
    echo "Required permissions boundary is missing on ${role}. Stop." >&2
    exit 1
  fi
}

ensure_role railsaathi-demo-ApplicationRole application-trust.json "$BOUNDARY" RailSaathiApplicationAccess application-role-policy.json
ensure_role railsaathi-demo-MonitorRole monitor-trust.json "$BOUNDARY" RailSaathiMonitorAccess monitor-role-policy.json
ensure_role railsaathi-demo-SchedulerRole scheduler-trust.json "$BOUNDARY" RailSaathiSchedulerAccess scheduler-role-policy.json
ensure_role railsaathi-demo-CloudFormationRole cloudformation-trust.json "$CFN_POLICY"
aws_call iam attach-role-policy --role-name railsaathi-demo-CloudFormationRole --policy-arn "$CFN_POLICY" >/dev/null
echo "Runtime and CloudFormation roles are ready."

if aws_call s3api head-bucket --bucket "$BUCKET" --region "$REGION" >/dev/null 2>&1; then
  echo "Bucket exists: ${BUCKET}"
else
  aws_call s3api create-bucket --bucket "$BUCKET" --region "$REGION" \
    --create-bucket-configuration "LocationConstraint=${REGION}" >/dev/null
  echo "Created bucket: ${BUCKET}"
fi
aws_call s3api put-bucket-ownership-controls --bucket "$BUCKET" --region "$REGION" \
  --ownership-controls 'Rules=[{ObjectOwnership=BucketOwnerEnforced}]' >/dev/null
aws_call s3api put-bucket-public-access-block --bucket "$BUCKET" --region "$REGION" \
  --public-access-block-configuration 'BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true' >/dev/null
aws_call s3api put-bucket-encryption --bucket "$BUCKET" --region "$REGION" \
  --server-side-encryption-configuration '{"Rules":[{"ApplyServerSideEncryptionByDefault":{"SSEAlgorithm":"AES256"}}]}' >/dev/null
echo "Bucket privacy, ownership and encryption are set."

for p in railsaathi-deployment-access railsaathi-artifact-upload railsaathi-change-set-execute railsaathi-cloud-testing; do
  aws_call iam attach-user-policy --user-name "$DEVELOPER" \
    --policy-arn "arn:aws:iam::${ACCOUNT}:policy/${p}" >/dev/null
  echo "Attached ${p} to ${DEVELOPER}"
done

echo
echo "Admin setup complete."
echo "Bucket: ${BUCKET}"
