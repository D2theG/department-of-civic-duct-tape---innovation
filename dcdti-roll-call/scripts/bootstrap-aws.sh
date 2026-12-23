#!/usr/bin/env bash
# One-time setup for Roll Call in one AWS account and region (DCDTI-STD-001 §8.1).
# Run from this folder (dcdti-roll-call/) in AWS CloudShell or anywhere with
# the AWS CLI v2, jq, and admin rights in a lab account:
#
#   LAB_OWNER=dgabel LAB_OWNER_EMAIL=you@example.org LAB_TTL_DATE=2027-01-21 \
#   OPERATOR_SOURCE_RANGES=203.0.113.7/32 AWS_REGION=us-east-2 \
#   scripts/bootstrap-aws.sh
#
# Creates (idempotent; safe to re-run, e.g. to change OPERATOR_SOURCE_RANGES):
#   - S3 bucket for Terraform state (versioned, encrypted, private)
#   - CloudFormation stack from ci/pipeline.yaml: CodeCommit repository,
#     CodePipeline + CodeBuild, Parameter Store knobs, Git push user
#   - an HTTPS Git credential (IAM service-specific credential for CodeCommit)
#     for that user, stored in Secrets Manager and never printed
# Optional: EKS_ADMIN_PRINCIPALS (comma-separated IAM ARNs for kubectl; default:
# the role you are running as), ROTATE_GIT_CREDENTIAL=1 (issue a new credential).
set -euo pipefail
cd "$(dirname "$0")/.."

: "${LAB_OWNER:?set LAB_OWNER (e.g. dgabel)}"
: "${LAB_OWNER_EMAIL:?set LAB_OWNER_EMAIL}"
: "${LAB_TTL_DATE:?set LAB_TTL_DATE (YYYY-MM-DD)}"
: "${OPERATOR_SOURCE_RANGES:?set OPERATOR_SOURCE_RANGES (your public IP as x.x.x.x/32)}"
export AWS_REGION="${AWS_REGION:-${AWS_DEFAULT_REGION:-us-east-2}}"
export AWS_DEFAULT_REGION="$AWS_REGION"
export AWS_PAGER=""

stack="dcdti-${LAB_OWNER}-roll-call-pipeline"
account=$(aws sts get-caller-identity --query Account --output text)
caller=$(aws sts get-caller-identity --query Arn --output text)
bucket="dcdti-tfstate-${account}-${AWS_REGION}"

# Default kubectl admin: the IAM role behind the current session.
if [ -z "${EKS_ADMIN_PRINCIPALS:-}" ]; then
  case "$caller" in
    arn:*:sts::*:assumed-role/*)
      role_name=$(cut -d/ -f2 <<<"$caller")
      EKS_ADMIN_PRINCIPALS=$(aws iam get-role --role-name "$role_name" --query Role.Arn --output text) ;;
    arn:*:iam::*:user/*) EKS_ADMIN_PRINCIPALS="$caller" ;;
    *) EKS_ADMIN_PRINCIPALS=none ;;
  esac
fi

tags=(org=dcdti sub_org=hq env=prod criticality=high "lab_owner=${LAB_OWNER}"
      app=dcdti-roll-call component=pipeline managed_by=cloudformation
      "lab_owner_email=${LAB_OWNER_EMAIL}" "lab_ttl_date=${LAB_TTL_DATE}" sec_plane=cortex-native)

echo "== Account $account, region $AWS_REGION, owner $LAB_OWNER"

echo "== 1/3 Terraform state bucket s3://$bucket"
if ! aws s3api head-bucket --bucket "$bucket" 2>/dev/null; then
  if [ "$AWS_REGION" = "us-east-1" ]; then
    aws s3api create-bucket --bucket "$bucket" >/dev/null
  else
    aws s3api create-bucket --bucket "$bucket" \
      --create-bucket-configuration "LocationConstraint=$AWS_REGION" >/dev/null
  fi
fi
aws s3api put-bucket-versioning --bucket "$bucket" --versioning-configuration Status=Enabled
aws s3api put-bucket-encryption --bucket "$bucket" --server-side-encryption-configuration \
  '{"Rules":[{"ApplyServerSideEncryptionByDefault":{"SSEAlgorithm":"AES256"}}]}'
aws s3api put-public-access-block --bucket "$bucket" --public-access-block-configuration \
  BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true
aws s3api put-bucket-tagging --bucket "$bucket" --tagging "$(printf '%s\n' "${tags[@]}" \
  | sed 's/^component=pipeline$/component=state/' \
  | jq -R 'split("=") | {Key: .[0], Value: (.[1:] | join("="))}' | jq -sc '{TagSet: .}')"

echo "== 2/3 CloudFormation stack $stack"
aws cloudformation deploy \
  --stack-name "$stack" \
  --template-file ci/pipeline.yaml \
  --capabilities CAPABILITY_NAMED_IAM \
  --no-fail-on-empty-changeset \
  --parameter-overrides \
    "LabOwner=$LAB_OWNER" \
    "LabOwnerEmail=$LAB_OWNER_EMAIL" \
    "LabTtlDate=$LAB_TTL_DATE" \
    "OperatorSourceRanges=$OPERATOR_SOURCE_RANGES" \
    "EksAdminPrincipals=$EKS_ADMIN_PRINCIPALS" \
    "StateBucket=$bucket" \
  --tags "${tags[@]}"

outputs=$(aws cloudformation describe-stacks --stack-name "$stack" --query 'Stacks[0].Outputs' --output json)
out() { jq -r --arg k "$1" '.[] | select(.OutputKey == $k) | .OutputValue' <<<"$outputs"; }
clone_url=$(out CloneUrlHttp); git_user=$(out GitUserName); secret_arn=$(out GitCredentialSecretArn)

echo "== 3/3 HTTPS Git credential for $git_user"
current=$(aws secretsmanager get-secret-value --secret-id "$secret_arn" --query SecretString --output text)
old_id=$(jq -r '.credential_id // empty' <<<"$current" 2>/dev/null || true)
if [ -n "$old_id" ] && [ "${ROTATE_GIT_CREDENTIAL:-0}" != "1" ]; then
  echo "credential already stored (id $old_id); set ROTATE_GIT_CREDENTIAL=1 to replace it"
else
  # IAM allows two CodeCommit credentials per user: drop any not in the secret.
  for id in $(aws iam list-service-specific-credentials --user-name "$git_user" \
      --service-name codecommit.amazonaws.com \
      --query 'ServiceSpecificCredentials[].ServiceSpecificCredentialId' --output text); do
    [ "$id" = "$old_id" ] || aws iam delete-service-specific-credential --user-name "$git_user" --service-specific-credential-id "$id"
  done
  umask 077
  tmp=$(mktemp); trap 'rm -f -- "$tmp"' EXIT
  # Straight from IAM into a 0600 file and on to Secrets Manager: the password
  # is never echoed or passed on a command line.
  aws iam create-service-specific-credential --user-name "$git_user" \
      --service-name codecommit.amazonaws.com --output json \
    | jq --arg url "$clone_url" --arg region "$AWS_REGION" '{
        username: .ServiceSpecificCredential.ServiceUserName,
        password: .ServiceSpecificCredential.ServicePassword,
        credential_id: .ServiceSpecificCredential.ServiceSpecificCredentialId,
        clone_url: $url, host: ("git-codecommit." + $region + ".amazonaws.com"),
        created: (now | todate)
      }' > "$tmp"
  aws secretsmanager put-secret-value --secret-id "$secret_arn" --secret-string "file://$tmp" >/dev/null
  rm -f -- "$tmp"
  if [ -n "$old_id" ]; then
    aws iam delete-service-specific-credential --user-name "$git_user" --service-specific-credential-id "$old_id"
  fi
  echo "new credential stored in Secrets Manager"
fi

cat <<MSG

Roll Call bootstrap done.
  CodeCommit clone URL : $clone_url
  Git credential secret: $secret_arn
  Pipeline             : $(out PipelineName)  (runs on every push to main)
  kubectl admins       : $EKS_ADMIN_PRINCIPALS

Next: push this folder to CodeCommit with scripts/push-to-codecommit.sh.
To see the Git credential yourself (it is not printed here):
  aws secretsmanager get-secret-value --secret-id '$secret_arn' --query SecretString --output text | jq .
MSG
