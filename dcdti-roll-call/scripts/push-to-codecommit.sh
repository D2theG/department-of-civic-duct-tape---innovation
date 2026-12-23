#!/usr/bin/env bash
# Publish this folder as the root of the CodeCommit repository's main branch.
# The CodeCommit history is a series of snapshots of this folder; the source
# of truth stays in the GitHub/GitLab monorepo.
#
#   scripts/push-to-codecommit.sh [clone-url] ["commit message"]
#
# Authentication, whichever applies:
#   - in CloudShell / with AWS credentials: the AWS CLI credential helper (set
#     below for this push only);
#   - elsewhere: the HTTPS credential from Secrets Manager (git asks for it,
#     or a credential-injecting proxy supplies it).
set -euo pipefail
cd "$(dirname "$0")/.."
src=$(pwd)

url="${1:-}"
if [ -z "$url" ]; then
  region="${AWS_REGION:-${AWS_DEFAULT_REGION:-us-east-2}}"
  url="https://git-codecommit.${region}.amazonaws.com/v1/repos/dcdti-roll-call"
fi
msg="${2:-Roll Call snapshot from $(git -C "$src" rev-parse --short HEAD 2>/dev/null || echo working tree)}"

helper=()
if [ "${USE_AWS_CREDENTIAL_HELPER:-auto}" != "0" ] && command -v aws >/dev/null && aws sts get-caller-identity >/dev/null 2>&1; then
  helper=(-c "credential.helper=" -c 'credential.helper=!aws codecommit credential-helper $@' -c credential.UseHttpPath=true)
fi

work=$(mktemp -d); trap 'rm -rf -- "$work"' EXIT
if git "${helper[@]}" ls-remote --exit-code --heads "$url" main >/dev/null 2>&1; then
  git "${helper[@]}" clone -q --branch main "$url" "$work/repo"
else
  git init -q -b main "$work/repo"
  git -C "$work/repo" remote add origin "$url"
fi

# Replace the tree with this folder's tracked files (plus new, unignored ones).
git -C "$work/repo" rm -rq --ignore-unmatch . >/dev/null
list_files() {
  if git -C "$src" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    git -C "$src" ls-files -co --exclude-standard -- .
  else # e.g. unpacked from a zip
    find . -type f ! -path './upstream/*' ! -path '*/.terraform/*' ! -name '*.tfstate*' ! -name tfplan | sed 's|^\./||'
  fi
}
list_files | while IFS= read -r f; do
  [ -f "$src/$f" ] || continue
  mkdir -p "$work/repo/$(dirname "$f")"
  cp -p "$src/$f" "$work/repo/$f"
done
git -C "$work/repo" add -A
if git -C "$work/repo" diff --cached --quiet; then
  echo "CodeCommit main already matches this folder"; exit 0
fi
git -C "$work/repo" -c user.name="${GIT_AUTHOR_NAME:-DCDTI Roll Call}" \
  -c user.email="${GIT_AUTHOR_EMAIL:-roll-call@dcdti.invalid}" commit -qm "$msg"
git -C "$work/repo" "${helper[@]}" push -q origin main
echo "pushed $(git -C "$work/repo" rev-parse --short HEAD) to $url"
