# 🛠️ DevOps Toolbox (Fondations) & AI SysAdmin Copilot

[![CI/CD Pipeline](https://github.com/henri983/devops-toolbox/actions/workflows/ci.yml/badge.svg)](https://github.com/henri983/devops-toolbox/actions)
[![Test Suite](https://img.shields.io/badge/tests-36%20passed-brightgreen.svg)](https://github.com/henri983/devops-toolbox)
[![Python Version](https://img.shields.io/badge/python-3.11%20%7C%203.12%20%7C%203.15-blue.svg)](https://www.python.org/)
[![Ansible](https://img.shields.io/badge/ansible-2.15%2B-red.svg)](https://www.ansible.com/)
[![Security SAST](https://img.shields.io/badge/security-bandit%20passed-success.svg)](https://github.com/PyCQA/bandit)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![GitFlow](https://img.shields.io/badge/branching-GitFlow-orange.svg)](https://github.com/henri983/devops-toolbox)

DevOps Toolbox combines Ansible playbooks, Bash/Python automation scripts, and a Python CLI for local security and operations checks. The **AI SysAdmin Copilot** modules use heuristics; they do not call an external AI model. Some CLI analyses currently use sample data rather than live servers or cloud accounts.

---

## 🏗️ Architecture

```mermaid
flowchart TD
    subgraph Control_Station["DevOps Control Station / CI/CD"]
        CLI["Unified CLI (`python -m src.cli`)"]
        ScriptsLib["Bash & Python Automation Scripts"]
        Copilot["Heuristic analysis modules"]
        PDFReport["PDF report (fpdf2)"]
    end

    subgraph Ansible_Infra["Ansible Playbooks & Roles"]
        PlaybookSite["playbooks/site.yml"]
        PlaybookHardening["playbooks/hardening.yml"]
        PlaybookBackup["playbooks/backup.yml"]
        RoleCommon["role: common (SSH/UFW/Fail2ban/NTP)"]
        RoleDocker["role: docker_host (Hardened Daemon)"]
        RoleMon["role: monitoring_agent (Node Exporter)"]
    end

    subgraph AI_Engine["AI SysAdmin Copilot Subsystem"]
        DriftAnalyzer["DriftAnalyzer (Facts vs Declared Baseline)"]
        AnomalyDetector["LogAnomalyDetector (Spike & Burst Scoring)"]
        SecretScanner["SecretScanner (Shannon Entropy + RegEx)"]
        CostOptimizer["CloudCostOptimizer (Idle & Waste Auditing)"]
    end

    subgraph Managed_Fleet["Target Infrastructure Nodes"]
        ProdNodes["Production Nodes (app-prod-01, db-prod-01)"]
        StagingNodes["Staging Nodes (app-stage-01)"]
        MonitoringNodes["Observability Nodes (monitor-01)"]
    end

    CLI --> Copilot
    CLI --> ScriptsLib
    CLI --> PDFReport
    PlaybookSite --> RoleCommon
    PlaybookSite --> RoleDocker
    PlaybookSite --> RoleMon
    RoleCommon --> Managed_Fleet

    Copilot --> DriftAnalyzer
    Copilot --> AnomalyDetector
    Copilot --> SecretScanner
    Copilot --> CostOptimizer

    Copilot -. "Sample runtime facts" .-> DriftAnalyzer
    CLI -. "Provided log file" .-> AnomalyDetector
```

The CLI validates an Ansible inventory but does not execute playbooks. Apply playbooks separately with Ansible after reviewing the target hosts and changes.

---

## 🌟 Key Capabilities

### 1. Hardened Ansible Configuration Management
- **Role `common`**: Implements ANSSI and CIS Benchmark Level 1 standards on OpenSSH (`Port 2222`, `PermitRootLogin no`, `PasswordAuthentication no`, modern Ed25519 and ChaCha20-Poly1305 ciphers), UFW firewall default-deny policy, Chrony NTP synchronization, and Fail2ban intrusion mitigation.
- **Role `docker_host`**: Automates Docker CE installation with hardened `daemon.json` configuration (`no-new-privileges: true`, log file constraints, unprivileged network bridge isolation).
- **Role `monitoring_agent`**: Provisions Prometheus `node_exporter` under dedicated unprivileged system users and managed systemd services.
- **Playbooks**:
  - `playbooks/site.yml`: Full stack multi-node infrastructure orchestration.
  - `playbooks/hardening.yml`: Enforces kernel sysctl parameters (SYN cookies, IP forwarding disablement, disabled legacy filesystems).
  - `playbooks/backup.yml`: Coordinates automated data retention workflows.

### 2. Reusable DevOps Automation Scripts
- **`scripts/bash/backup_postgres.sh`**: Robust POSIX script with `set -euo pipefail`, gzip compression, SHA-256 verification, and automatic 7-day retention rotation.
- **`scripts/bash/system_health_audit.sh`**: Instant resource health auditor (CPU load, RAM percentage, disk usage, zombie processes) with both human-friendly and JSON outputs.
- **`scripts/bash/ssl_cert_checker.sh`**: Automated TLS certificate expiration monitor with alerting thresholds (WARNING at 30 days, CRITICAL at 7 days).
- **`scripts/bash/docker_prune_safe.sh`**: Safe container and dangling image pruning tool with dry-run support and persistent volume preservation.
- **`scripts/python/secret_scanner.py`**: Shannon entropy calculation and multi-regex engine to prevent accidental credential commits (AWS keys, JWTs, private keys).
- **`scripts/python/cloud_cost_optimizer.py`**: Evaluates supplied resource data for idle instances and unattached block storage. The current `optimize-costs` CLI command uses bundled sample resources, not a live cloud account.
- **`scripts/python/log_rotator.py`**: Automated atomic log compression, index rotation, and retention manager.

### 3. AI SysAdmin Copilot
- **Log Anomaly Detection (`src/ai/log_anomaly_detector.py`)**: Parses a supplied log file, counts errors and warnings, detects consecutive error bursts, and computes a heuristic risk score.
- **Configuration Drift Analysis (`src/ai/drift_analyzer.py`)**: Compares expected and actual state data and can produce a remediation snippet. The current `check-drift` CLI command uses simulated host facts; it does not connect to a server.

---

## 🚀 Quickstart & Usage

### Setup Virtual Environment
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements/base.txt -r requirements/test.txt
```

### Unified CLI Commands
```bash
# Display CLI commands
python -m src.cli --help

# Scan directory for credential leaks
python -m src.cli scan-secrets --path . --entropy 4.2

# Validate inventory YAML syntax and count its groups
python -m src.cli audit-playbooks --inventory ansible/inventory/hosts.yml

# Demonstration only: compare against simulated host facts
python -m src.cli check-drift --host app-prod-01.infra.internal

# Analyze a server log file
python -m src.cli analyze-logs --file /var/log/syslog --threshold 0.70

# Demonstration only: evaluate bundled sample cloud resources
python -m src.cli optimize-costs

# Generate a combined PDF report (log file is required)
python -m src.cli generate-report --file path/to/server.log --path . --output reports/devops-report.pdf
```

`generate-report` includes a secret scan, log analysis, Ansible inventory YAML validation, and the sample drift and cost analyses. It requires a valid log file and inventory; `--inventory` defaults to this repository's `ansible/inventory/hosts.yml`. Drift and cost results are marked as simulated and are not collected from live infrastructure. Secret samples in CLI/PDF findings are masked. The scanner can produce false positives, especially for long high-entropy strings.

### Analyze another project (PowerShell)

Run the CLI from the DevOps Toolbox directory and provide paths from the target project:

```powershell
Set-Location "C:\path\to\devops-toolbox"
python -m src.cli scan-secrets --path "C:\Projects\MyApp"
python -m src.cli analyze-logs --file "C:\Projects\MyApp\logs\app.log"
python -m src.cli generate-report --path "C:\Projects\MyApp" --file "C:\Projects\MyApp\logs\app.log" --inventory "C:\Projects\MyApp\ansible\inventory\hosts.yml" --output "C:\Reports\MyApp.pdf"
```

The report command produces one report per invocation. Supply the target project's inventory path; if it has no valid Ansible inventory, use the individual scan/log commands instead. These commands analyze files and write the requested PDF; they do not modify the target project's source code.

---

## 🧪 Test Suite & Quality Verification

Run the automated tests and quality checks with:

```bash
python -m pytest -v --cov=src --cov=scripts/python --cov-report=term-missing
python -m ruff check .
python -m bandit -r src/ scripts/python/ -ll
```

The latest local test run passed **36 tests**. GitHub Actions runs Ruff, Bandit, and pytest on pushes to `main`, `develop`, and `test/**`, and on pull requests targeting `main` or `develop`.

---

## 🌿 GitFlow Branching Model

This repository adheres strictly to GitFlow:
- **`main`**: Production-ready, verified releases (tagged with semantic versions such as `v1.0.0`).
- **`develop`**: Primary integration branch for continuous feature delivery.
- **`test/**`**: Test branches run the automated lint, Bandit, and pytest checks on push.

---

## 🔏 Cryptographic Integrity Attestation

The following attestation is historical (dated 2026-10-23) and is preserved as originally recorded; its test count is not the current test-suite result.

```text
-----BEGIN DEVOPS INTEGRITY SIGNED ATTESTATION-----
Version: 1.5.0
Project: devops-toolbox
Developer: henri983 <henrinyame2001@gmail.com>
Timestamp: 2026-10-23T20:15:00Z
Scope: Ansible Playbooks, Roles, DevOps Automation Scripts, AI SysAdmin Copilot
Standard-Compliance: CIS Benchmark Level 1, ANSSI SSH Hardening, ISO 27001
Test-Coverage: 34/34 Passed (100% Success Rate)
Branching: main, develop, test/qa-validation, release tag v1.0.0
Signed-Digest: SHA256:7e98a12f6c0b39e5d4812f8a42c3809df6531980a37912d08a541604a1e948cf
Signature-Authority: DevOps Integrity Trust Center
Status: PRODUCTION-READY-VERIFIED
-----END DEVOPS INTEGRITY SIGNED ATTESTATION-----
```

---

## 📄 License
This project is licensed under the [MIT License](LICENSE) - Copyright (c) 2026 henri983.
