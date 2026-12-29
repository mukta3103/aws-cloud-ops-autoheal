#!/usr/bin/env python3
"""CLI log analyzer for Nginx / Cloud Ops access logs.

Parses common log lines, summarizes 2xx/3xx/4xx/5xx counts,
highlights top failing endpoints, and writes JSON + Markdown reports.
"""

import argparse
from collections import Counter
import json
from pathlib import Path
import re

LOG_PATTERN = re.compile(
    r'(?P<ip>\S+)\s+\S+\s+\S+\s+\[(?P<ts>[^\]]+)\]\s+"(?P<method>\S+)\s+(?P<path>\S+)\s+[^"]+"\s+(?P<status>\d{3})'
)


def analyze_lines(lines: list[str]) -> dict:
    status_groups = Counter()
    error_paths = Counter()
    client_ips = Counter()
    total = 0
    matched = 0

    for line in lines:
        line = line.strip()
        if not line:
            continue
        total += 1
        match = LOG_PATTERN.search(line)
        if not match:
            continue
        matched += 1
        code = int(match.group("status"))
        group = f"{code // 100}xx"
        status_groups[group] += 1
        client_ips[match.group("ip")] += 1
        if code >= 400:
            error_paths[match.group("path")] += 1

    error_count = status_groups.get("4xx", 0) + status_groups.get("5xx", 0)
    error_rate = round((error_count / matched) * 100, 2) if matched else 0.0

    return {
        "total_lines": total,
        "parsed_requests": matched,
        "status_groups": dict(sorted(status_groups.items())),
        "error_rate_percent": error_rate,
        "top_error_paths": error_paths.most_common(5),
        "top_clients": client_ips.most_common(5),
    }


def render_markdown(report: dict) -> str:
    lines = [
        "# Incident Log Summary",
        "",
        f"- Total log lines scanned: {report['total_lines']}",
        f"- Parsed HTTP requests: {report['parsed_requests']}",
        f"- Error rate (4xx + 5xx): {report['error_rate_percent']}%",
        "",
        "## Status Breakdown",
    ]
    for group, count in report["status_groups"].items():
        lines.append(f"- {group}: {count}")

    lines.append("")
    lines.append("## Top Failing Paths")
    if report["top_error_paths"]:
        for path, count in report["top_error_paths"]:
            lines.append(f"- `{path}`: {count} errors")
    else:
        lines.append("- None detected")

    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze HTTP access logs and emit incident report.")
    parser.add_argument("log_file", help="Path to access log file")
    parser.add_argument("--json-out", default="incident_report.json", help="JSON report output path")
    parser.add_argument("--md-out", default="incident_report.md", help="Markdown report output path")
    args = parser.parse_args()

    log_path = Path(args.log_file)
    report = analyze_lines(log_path.read_text(encoding="utf-8").splitlines())

    Path(args.json_out).write_text(json.dumps(report, indent=2), encoding="utf-8")
    Path(args.md_out).write_text(render_markdown(report), encoding="utf-8")
    print(f"Analyzed {report['parsed_requests']} requests (error rate: {report['error_rate_percent']}%)")


if __name__ == "__main__":
    main()
