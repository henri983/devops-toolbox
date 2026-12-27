"""Unified Command Line Interface for DevOps Toolbox and AI SysAdmin Copilot.

Author: henri983 (henrinyame2001@gmail.com)
"""

from __future__ import annotations

import sys
from pathlib import Path

import click
import yaml

from scripts.python.cloud_cost_optimizer import CloudCostOptimizer, OptimizationSummary
from scripts.python.secret_scanner import SecretScanner
from src.ai.drift_analyzer import DriftAnalyzer, DriftReport
from src.ai.log_anomaly_detector import LogAnomalyDetector
from src.pdf_report import generate_pdf_report


@click.group()
@click.version_option(version="1.0.0", prog_name="devops-toolbox")
def main() -> None:
    """DevOps Toolbox - Production Automation & AI SysAdmin Suite."""


def _analyze_sample_drift(host: str) -> DriftReport:
    expected = {
        "packages": ["ufw", "fail2ban", "chrony", "curl"],
        "allowed_ports": [2222, 80, 443],
        "sshd": {"PermitRootLogin": "no", "PasswordAuthentication": "no"},
        "sysctl": {"net.ipv4.ip_forward": 0},
    }
    actual = {
        "packages": ["ufw", "fail2ban", "chrony"],
        "listening_ports": [2222, 80, 443, 8080],
        "sshd": {"PermitRootLogin": "no", "PasswordAuthentication": "no"},
        "sysctl": {"net.ipv4.ip_forward": 0},
    }
    return DriftAnalyzer(drift_threshold=0.20).compare_state(host, expected, actual)


def _optimize_sample_costs() -> OptimizationSummary:
    instances = [
        {
            "id": "i-01a2b3c4",
            "instance_type": "t3.large",
            "avg_cpu_percent": 2.1,
            "state": "running",
        },
        {
            "id": "i-05d6e7f8",
            "instance_type": "m5.large",
            "avg_cpu_percent": 65.4,
            "state": "running",
        },
    ]
    volumes = [
        {"id": "vol-09a8b7c6", "size_gb": 100, "status": "available"},
        {"id": "vol-01122334", "size_gb": 50, "status": "in-use"},
    ]
    return CloudCostOptimizer().run_optimization_audit(instances, volumes)


def _display_report_path(path: Path) -> str:
    resolved_path = path.resolve()
    try:
        return resolved_path.relative_to(Path.cwd().resolve()).as_posix() or "."
    except ValueError:
        return path.name


@main.command(name="scan-secrets")
@click.option("--path", "-p", default=".", help="Target path to scan for secrets.")
@click.option("--entropy", "-e", default=4.2, help="Shannon entropy threshold.")
def scan_secrets_cmd(path: str, entropy: float) -> None:
    """Scan directory or file for leaked credentials and high-entropy secrets."""
    target = Path(path)
    scanner = SecretScanner(entropy_threshold=entropy)
    click.echo(f"[*] Scanning {target.resolve()} for credential leaks...")

    try:
        if target.is_file():
            findings = scanner.scan_file(target)
        else:
            findings = scanner.scan_directory(target)
    except OSError as error:
        raise click.ClickException(f"Unable to read scan target {target}: {error}") from error

    if not findings:
        click.secho("[+] Scan complete. Zero secrets detected!", fg="green")
        sys.exit(0)

    click.secho(f"[!] Warning: {len(findings)} potential secret(s) found:", fg="yellow", bold=True)
    for f in findings:
        click.echo(f"  - [{f.secret_type}] {f.file_path}:{f.line_number} (Entropy: {f.entropy}) -> {f.sample_masked}")
    sys.exit(1)


@main.command(name="analyze-logs")
@click.option("--file", "-f", "log_file", required=True, help="Path to server log file.")
@click.option("--threshold", "-t", default=0.70, help="Anomaly risk threshold (0.0 to 1.0).")
def analyze_logs_cmd(log_file: str, threshold: float) -> None:
    """Analyze log file with AI SysAdmin Copilot for failure spikes and anomalies."""
    target = Path(log_file)
    if not target.exists():
        click.secho(f"[-] File not found: {log_file}", fg="red")
        sys.exit(1)

    lines = target.read_text(encoding="utf-8", errors="ignore").splitlines()
    detector = LogAnomalyDetector(anomaly_threshold=threshold)
    report = detector.analyze_logs(lines)

    click.echo(f"[*] Evaluated {report.total_lines} lines:")
    click.echo(f"    - Errors: {report.error_count} | Warnings: {report.warning_count}")
    click.echo(f"    - Anomaly Score: {report.anomaly_score:.2f} (Threshold: {threshold:.2f})")
    click.echo(f"    - Burst Detected: {report.burst_detected}")

    if report.is_anomaly:
        click.secho("[!] AI ALERT: Log anomaly detected!", fg="red", bold=True)
        for r in report.reasons:
            click.echo(f"    * Reason: {r}")
        for rec in report.recommendations:
            click.echo(f"    * Recommendation: {rec}")
        sys.exit(2)
    else:
        click.secho("[+] Log behavior is nominal.", fg="green")


@main.command(name="check-drift")
@click.option("--host", default="app-prod-01.infra.internal", help="Hostname to audit.")
def check_drift_cmd(host: str) -> None:
    """Compare declared Ansible state against simulated host runtime facts."""
    report = _analyze_sample_drift(host)

    click.echo(f"[*] Drift Audit for Host: {report.hostname}")
    click.echo(f"    - Compliance Score: {report.compliance_score * 100:.1f}%")
    click.echo(f"    - Drift Score: {report.drift_score:.2f}")

    if report.is_drifted:
        click.secho("[!] Host has drifted from declared baseline:", fg="yellow", bold=True)
        for item in report.drift_items:
            click.echo(f"    - [{item.severity}] {item.parameter}: expected '{item.expected_value}', got '{item.actual_value}'")
        click.echo("\nRemediation Playbook Snippet:")
        click.echo(report.remediation_playbook_snippet)
    else:
        click.secho("[+] Host configuration is compliant with baseline.", fg="green")


@main.command(name="audit-playbooks")
@click.option("--inventory", "-i", default="ansible/inventory/hosts.yml", help="Path to inventory YAML.")
def audit_playbooks_cmd(inventory: str) -> None:
    """Validate YAML syntax and structure of playbooks and inventory."""
    inv_path = Path(inventory)
    if not inv_path.exists():
        click.secho(f"[-] Inventory not found: {inventory}", fg="red")
        sys.exit(1)

    try:
        with inv_path.open("r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        click.secho(f"[+] Inventory {inventory} is valid YAML ({len(data.get('all', {}).get('children', {}))} group(s))", fg="green")
    except Exception as e:
        click.secho(f"[-] YAML syntax error in {inventory}: {e}", fg="red")
        sys.exit(1)


@main.command(name="optimize-costs")
def optimize_costs_cmd() -> None:
    """Analyze sample cloud instances and volumes for cost waste."""
    summary = _optimize_sample_costs()

    click.echo(f"[*] Evaluated {summary.total_resources_evaluated} resources.")
    click.echo(f"    - Identified idle/waste resources: {summary.idle_resources_count}")
    click.secho(
        f"    - Total potential monthly savings: ${summary.total_potential_monthly_savings_usd}/month",
        fg="green",
        bold=True,
    )
    for leak in summary.leaks:
        click.echo(f"    * [{leak.resource_type}] {leak.resource_id}: {leak.reason} (Save ${leak.estimated_monthly_saving_usd}/mo)")


@main.command(name="generate-report")
@click.option(
    "--path",
    "-p",
    "scan_path",
    type=click.Path(exists=True, path_type=Path),
    default=Path("."),
    show_default=True,
    help="File or directory to scan for secrets.",
)
@click.option(
    "--file",
    "-f",
    "log_file",
    required=True,
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    help="Log file to analyze.",
)
@click.option(
    "--inventory",
    "-i",
    default=Path("ansible/inventory/hosts.yml"),
    show_default=True,
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    help="Ansible inventory YAML file to validate.",
)
@click.option(
    "--host",
    default="app-prod-01.infra.internal",
    show_default=True,
    help="Hostname label for the simulated drift audit.",
)
@click.option(
    "--threshold",
    "-t",
    default=0.70,
    show_default=True,
    type=click.FloatRange(0.0, 1.0),
    help="Log anomaly risk threshold (0.0 to 1.0).",
)
@click.option(
    "--output",
    "-o",
    default=Path("devops-report.pdf"),
    show_default=True,
    type=click.Path(path_type=Path),
    help="Destination PDF path.",
)
def generate_report_cmd(
    scan_path: Path,
    log_file: Path,
    inventory: Path,
    host: str,
    threshold: float,
    output: Path,
) -> None:
    """Generate a combined PDF report from the toolbox analyses."""
    if not scan_path.exists():
        raise click.ClickException(f"Scan target not found: {scan_path}")

    try:
        inventory_data = yaml.safe_load(inventory.read_text(encoding="utf-8"))
    except yaml.YAMLError as error:
        raise click.ClickException(f"Invalid inventory YAML: {error}") from error

    if not isinstance(inventory_data, dict):
        raise click.ClickException("Inventory YAML must contain a mapping.")
    all_group = inventory_data.get("all", {})
    if not isinstance(all_group, dict):
        raise click.ClickException("Inventory 'all' group must contain a mapping.")
    groups = all_group.get("children", {})
    if not isinstance(groups, dict):
        raise click.ClickException("Inventory 'all.children' must contain a mapping.")

    scanner = SecretScanner()
    try:
        secret_findings = (
            scanner.scan_file(scan_path)
            if scan_path.is_file()
            else scanner.scan_directory(scan_path)
        )
    except OSError as error:
        raise click.ClickException(f"Unable to read scan target {scan_path}: {error}") from error
    log_report = LogAnomalyDetector(anomaly_threshold=threshold).analyze_logs(
        log_file.read_text(encoding="utf-8", errors="ignore").splitlines()
    )
    drift_report = _analyze_sample_drift(host)
    cost_summary = _optimize_sample_costs()

    sections = [
        (
            "Résumé",
            [
                f"Fichier de logs analysé : {_display_report_path(log_file)}",
                f"Cible du scan de secrets : {_display_report_path(scan_path)}",
                f"Inventaire Ansible validé : {_display_report_path(inventory)}",
                f"Résultat global : {len(secret_findings)} secret(s) potentiel(s), "
                f"{'anomalie détectée' if log_report.is_anomaly else 'logs nominaux'}, "
                f"{'dérive simulée détectée' if drift_report.is_drifted else 'configuration simulée conforme'}.",
            ],
        ),
        (
            "Détection de secrets",
            [f"Résultats : {len(secret_findings)} finding(s)."]
            + [
                f"{finding.secret_type} - {finding.file_path}:{finding.line_number} "
                f"(échantillon masqué : {finding.sample_masked})"
                for finding in secret_findings
            ],
        ),
        (
            "Analyse des logs",
            [
                f"Lignes : {log_report.total_lines}; erreurs : {log_report.error_count}; "
                f"avertissements : {log_report.warning_count}.",
                f"Score d'anomalie : {log_report.anomaly_score:.2f} (seuil : {threshold:.2f}).",
                f"Anomalie : {'oui' if log_report.is_anomaly else 'non'}; "
                f"rafale d'erreurs : {'oui' if log_report.burst_detected else 'non'}.",
                *[f"Constat : {reason}" for reason in log_report.reasons],
                *[
                    f"Recommandation : {recommendation}"
                    for recommendation in log_report.recommendations
                ],
            ],
        ),
        (
            "Dérive de configuration",
            [
                "Données d'état simulées ; ce résultat ne provient pas d'une connexion réelle à l'hôte.",
                f"Hôte : {drift_report.hostname}; conformité : {drift_report.compliance_score * 100:.1f}%; "
                f"score de dérive : {drift_report.drift_score:.2f}.",
                *[
                    f"{item.severity} - {item.parameter} : attendu {item.expected_value}, "
                    f"observé {item.actual_value}"
                    for item in drift_report.drift_items
                ],
            ],
        ),
        (
            "Validation Ansible",
            [
                f"Inventaire YAML valide : {_display_report_path(inventory)}.",
                f"Groupes détectés sous all.children : {len(groups)}.",
            ],
        ),
        (
            "Optimisation des coûts",
            [
                "Résultats basés sur les ressources d'exemple intégrées, pas sur un compte cloud réel.",
                f"Ressources évaluées : {cost_summary.total_resources_evaluated}; "
                f"ressources identifiées : {cost_summary.idle_resources_count}.",
                f"Économies mensuelles potentielles estimées : "
                f"${cost_summary.total_potential_monthly_savings_usd:.2f}.",
                *[
                    f"{leak.resource_type} {leak.resource_id} - {leak.reason}; "
                    f"économie estimée : ${leak.estimated_monthly_saving_usd:.2f}/mois."
                    for leak in cost_summary.leaks
                ],
            ],
        ),
    ]

    generate_pdf_report(output, sections)
    click.secho(f"[+] PDF report generated: {output.resolve()}", fg="green")


if __name__ == "__main__":
    main()
