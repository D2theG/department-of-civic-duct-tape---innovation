# Roll Call: the Department's social feed (`division:hq` / `sub_org:ost`, AWS)

> **Every voice, firmly attached.**

Roll Call is the official social network of the Department of Civic Duct Tape &
Innovation. Citizens tear off a fresh **strip** (post), **stick** strips they
like, and check in with their **constituents**. It's named after two things the
Department holds dear: roll call (everyone present and accounted for) and the
roll (of tape). Its mark is a tape roll with a "present" check mark at the core,
whose loose end curls into a speech bubble.

Under the branding it is [Unguard](https://github.com/dynatrace-oss/unguard)
(Dynatrace, Apache 2.0), a deliberately insecure cloud-native microservices
app. **Run it only in a lab account, reachable from your own IP only.**

App 4 of the DCDTI lab, and the first one that is department-level and on AWS.
For variety its source and CI/CD are AWS-native: **CodeCommit → CodePipeline →
CodeBuild**, not GitLab (DCDTI-STD-001 §8).

![Roll Call sign-in page](docs/roll-call-sign-in.png)

## The app

| Roll Call | Unguard | |
|---|---|---|
| Town Square | Home | Public timeline |
| Constituents | Users | User directory |
| My Roll | My Timeline | Posts by people you follow |
| Tear Off a Fresh Strip / Stick It | Share New Post / Post | Text, URL or image posts |
| Civic Adhesion Tiers | Membership Plans | |
| Public Notices Desk | Ad Manager | Ad upload (admin role) |
| Sign In / Enlist | Login / Sign Up | |

Anyone can enlist (register) on the sign-in page. A user simulator CronJob
signs in fake users and posts every three minutes, so the timeline fills up by
itself.

**Weaknesses** (all from upstream; see its README and `exploit-toolkit/`):

| Service | Stack | Weakness |
|---|---|---|
| user-auth-service | Node.js | JWT key confusion, SQL injection |
| proxy-service | Java Spring | SSRF (URL posts are fetched server-side, unsanitised) |
| profile-service | Java Spring + H2 | SQL injection (biography) |
| membership-service | .NET | SQL injection |
| like-service | PHP | SQL injection |
| status-service | Go | SQL injection; reads Kubernetes deployment health |
| microblog-service | Java Spring + Redis | Calls vulnerable jackson-databind 2.9.9 |
| envoy-proxy | Envoy | Vulnerable health endpoint |
| payment-service | Python Flask | Stores and returns credit card data per user |
| ad-service | .NET | Image upload and an ad page (Public Notices Desk) |

Off by default, in `k8s/values-roll-call.yaml`:
- **RAG, feedback ingestion and Ollama** (LLM data-poisoning scenarios): they need a bigger node.
- **The malicious load generator** (CMD, JNDI and SQL injection traffic from inside the cluster): set `maliciousLoadGenerator.enabled: true` for a detection demo.

## What gets deployed

```
CodeCommit (main) ──push──▶ EventBridge ──▶ CodePipeline V2
   Plan    CodeBuild: fmt, validate, terraform test, overlay fit check, terraform plan
   Approve manual approval (read the plan summary first)
   Apply   CodeBuild: terraform apply <the approved plan>
   Deploy  CodeBuild: build the Roll Call frontend → ECR; Helm: AWS LB Controller,
           MariaDB, Unguard (pinned commit) → ALB (operator IPs only)
```

| Layer | Resources | Where |
|---|---|---|
| Bootstrap | S3 state bucket; CloudFormation stack: CodeCommit repo, CodePipeline, 4 CodeBuild projects, Parameter Store knobs, Git push user, Secrets Manager secret with its HTTPS Git credential | `scripts/bootstrap-aws.sh`, `ci/pipeline.yaml` |
| Infra (Terraform) | VPC (2 public subnets, no NAT), flow logs; EKS (API auth mode, control-plane logs) + managed node group (2× t3.large, AL2023); add-ons; LB Controller IAM role (Pod Identity); ECR; MariaDB password in Secrets Manager | `infra/terraform/` |
| App | Unguard chart from upstream at the commit in `upstream.env`; every image from `ghcr.io/dynatrace-oss/unguard` 0.26.0 except the frontend, which is rebuilt with `overlays/roll-call/` | `ci/deploy.sh`, `k8s/` |

The frontend branding is an overlay applied at build time. It copies the
logo, icons and favicon from `overlays/roll-call/assets/`, then makes 38 text
edits. Each edit must match exactly once, so a moved string in a new upstream
version fails the Plan stage. It never fails silently. Upstream code is never
committed here.

Every AWS resource carries the taxonomy tags through the provider's
`default_tags`. The ALB gets them through the controller's `defaultTags`, and
Kubernetes objects get them as labels (without the email).

**Region:** any region with EKS and CodeCommit. The pipeline runs in the
region you bootstrap, and Terraform uses that region. Ohio (`us-east-2`) is the default.

**Cost:** roughly $6–10 a day while it runs. That is the EKS control plane at about $2.40, two t3.large nodes at about $4, plus the ALB and logs. Run the destroy project when you are done.

## One-time setup

In **AWS CloudShell** in the target region, signed in with admin rights to the
lab account:

1. Get this folder into CloudShell. Clone the monorepo (with a GitHub token if it is
   private), or zip `dcdti-roll-call/` and upload it (*Actions → Upload file*).
2. Run the bootstrap. Use your public IP for `OPERATOR_SOURCE_RANGES` (`curl -s ifconfig.me` from your own machine, not from CloudShell):

   ```bash
   cd dcdti-roll-call
   LAB_OWNER=dgabel LAB_OWNER_EMAIL=you@example.org LAB_TTL_DATE=2027-01-21 \
   OPERATOR_SOURCE_RANGES=203.0.113.7/32 AWS_REGION=us-east-2 \
   scripts/bootstrap-aws.sh
   ```

   This creates the HTTPS Git credential and stores it in Secrets Manager as
   `dcdti/<lab_owner>/roll-call/codecommit-https`. The secret holds `username`,
   `password`, `clone_url` and `host`. The script never prints it.
   - Re-run the script any time; it is idempotent.
   - To issue a new credential and delete the old one, set `ROTATE_GIT_CREDENTIAL=1`.
   - `EKS_ADMIN_PRINCIPALS` defaults to the role you run as, so `kubectl` works from CloudShell.
3. Publish the code, which starts the first pipeline run:

   ```bash
   scripts/push-to-codecommit.sh
   ```

4. In the CodePipeline console, open **Plan → View details** and read the plan summary. Approve **ReviewPlan** only if there is no unexpected destroy or replace.
   - The first apply takes about 15 minutes (EKS).
   - The Deploy log ends with the Roll Call URL, `http://<alb>/ui`.

To push from somewhere else (for example a Claude Code session), use the HTTPS
credential from the secret. The username and password are basic auth for
`git-codecommit.<region>.amazonaws.com`. Then run
`scripts/push-to-codecommit.sh <clone_url>`.

## Day to day

| Task | How |
|---|---|
| Change who can reach the site | Edit Parameter Store `/dcdti/<lab_owner>/roll-call/operator-source-ranges` (comma-separated CIDRs), then *Release change* on the pipeline |
| kubectl | `make kubeconfig LAB_OWNER=dgabel`, then `kubectl -n unguard get pods` |
| MariaDB password | Secrets Manager `dcdti/<lab_owner>/roll-call/mariadb-root` |
| Checks before pushing | `make check` (Terraform fmt/validate/test with a mocked AWS, overlay fit, script syntax) |
| Preview the branding | `make overlay`, then `npm ci && npm run build` in `upstream/unguard/src/frontend-nextjs` |
| Tear down | `aws codebuild start-build --project-name dcdti-<lab_owner>-roll-call-destroy`. It removes the Helm releases first, so the ALB is gone before the VPC is deleted, then runs `terraform destroy`. Delete the CloudFormation stack and the state bucket afterwards if you want everything gone. The CodeCommit repository is retained. |

## Posture (deliberate findings, DCDTI-STD-001 §8.3)

- **CodeBuild role.** It has unrestricted `ec2:*` and `eks:*`, and can write the contents of its own customer-managed IAM policies. IAM is otherwise limited to `dcdti-<lab_owner>-roll-call-*` names and a fixed list of attachable policies; it is not `AdministratorAccess`, which lab SCPs often block.
- **EKS API endpoint.** It is public to `0.0.0.0/0`, because CodeBuild has no fixed egress IP. Authentication still applies.
- **Nodes.** They are in public subnets with public IPs, and there is no NAT gateway.
- **ALB.** It serves plain HTTP. It is internet-facing, but its `inbound-cidrs` allow only the operator ranges.
- **MariaDB.** It runs in the cluster with no TLS and no persistence, using the legacy Bitnami image.
- **Git credential.** It is a long-lived IAM user credential, the kind CodeCommit HTTPS Git needs, scoped to this one repository.

## Telemetry

Sources for Cortex XSIAM / Cortex Cloud:
- EKS control-plane logs (api, audit, authenticator) in `/aws/eks/<cluster>/cluster`.
- VPC flow logs in `/dcdti/<lab_owner>/roll-call/vpc-flow`.
- CodeBuild logs in `/dcdti/<lab_owner>/roll-call/codebuild`.
- CloudTrail, account level, including CodeCommit Git push and pull events.
- Nodes have the SSM agent role for a Cortex XDR or Kubernetes connector install.
