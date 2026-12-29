# AWS Cloud Ops & Self-Healing Platform (`aws-cloud-ops-autoheal`)

A Cloud Support and DevOps project built with **Python, Linux, Bash, Git & GitHub, AWS, Docker, Kubernetes, Terraform, Ansible, Jenkins, Prometheus, and Grafana**.

## What This Project Does (Simple Explanation)
Imagine running a small shop website all day and night. You do not want to stay awake waiting for something to break. This project builds a **robot helper** for your server:
1. A small Python web app answers requests and shares health numbers (`/health`, `/ready`, `/metrics`).
2. A Bash watchdog (`scripts/self_heal.sh`) checks the app regularly. If it stops answering, it collects clues (disk, memory, running processes) and restarts it automatically.
3. A Python log detective (`scripts/log_analyzer.py`) reads access logs and writes a neat report showing what errors happened most often.
4. A backup script (`scripts/backup_to_s3.sh`) zips your logs, creates a tamper-check fingerprint (`sha256`), uploads them to AWS S3, and cleans up old copies.
5. Prometheus and Grafana show live charts and raise alerts if errors spike.

## Folder Layout
- `app/` — Zero-dependency Python HTTP health/telemetry API, `Dockerfile`, and `unittest` suite.
- `scripts/` — Self-healing script, S3 backup script, Linux health audit, Python log analyzer, and sample log.
- `terraform/` — AWS VPC, public subnet, security group, encrypted EC2 ops node, and versioned S3 backup bucket.
- `ansible/` — Server hardening, Docker setup, UFW firewall, and cron scheduling.
- `kubernetes/` — Namespace, Deployment with liveness/readiness probes, Service, PodDisruptionBudget, and health-check CronJob.
- `jenkins/` — Declarative CI/CD pipeline with lint, test, Docker build, and K8s rollout.
- `monitoring/` — Prometheus scrape config, alert rules, and Grafana dashboard JSON.

## Local Validation (Zero Cost)
Run these checks locally before pushing or applying Terraform:

```bash
python3 -m py_compile app/app.py scripts/log_analyzer.py
python3 -m unittest discover -s app/tests -v
python3 scripts/log_analyzer.py scripts/sample_access.log
bash -n scripts/self_heal.sh scripts/backup_to_s3.sh scripts/disk_memory_audit.sh
bash scripts/backup_to_s3.sh --dry-run
```

If Terraform and Ansible are installed locally:

```bash
terraform -chdir=terraform init -backend=false
terraform -chdir=terraform validate
ansible-playbook --syntax-check -i ansible/hosts.ini.example ansible/site.yml
```

## Windows PowerShell: Unzip & Push to GitHub (4 Incremental Commits)
After downloading `aws-cloud-ops-autoheal.zip` to `C:\Users\yasas\Downloads`:

```powershell
Expand-Archive -Path "C:\Users\yasas\Downloads\aws-cloud-ops-autoheal.zip" -DestinationPath "C:\Users\yasas\Downloads\aws-cloud-ops-autoheal" -Force
cd "C:\Users\yasas\Downloads\aws-cloud-ops-autoheal"
git init
git branch -M main

# Commit 1: App and tests
git add .gitignore app/
git commit -m "Add Python cloud ops health API, Dockerfile, and unit tests"

# Commit 2: Operational scripts
git add scripts/
git commit -m "Add self-healing watchdog, S3 backup, host audit, and log analyzer scripts"

# Commit 3: Infrastructure and config management
git add terraform/ ansible/
git commit -m "Add Terraform AWS VPC/EC2/S3 stack and Ansible hardening playbook"

# Commit 4: Kubernetes, Jenkins, Monitoring, and Docs
git add kubernetes/ jenkins/ monitoring/ README.md
git commit -m "Add Kubernetes probes, Jenkins pipeline, Prometheus alerts, and documentation"

git remote add origin https://github.com/mukta3103/aws-cloud-ops-autoheal.git
git push -u origin main
```

## Suggested Resume Bullet Points
- Built an AWS Cloud Operations and self-healing platform using Python, Bash, Terraform, Ansible, Docker, Kubernetes, Jenkins, Prometheus, and Grafana to automate health checks, diagnostics capture, and service recovery.
- Automated encrypted S3 backups with SHA-256 checksums, 30-day lifecycle expiration, and a Python HTTP log analyzer generating JSON/Markdown incident reports for Cloud Support triage.
- Configured Kubernetes liveness/readiness probes, PodDisruptionBudget, Prometheus error-rate alerting rules, and a declarative Jenkins CI/CD pipeline with static checks and automated unit tests.
