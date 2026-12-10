#!/usr/bin/env python3
"""CI gate for pip-audit reports: fail only on vulnerabilities with no fix.

Rationale: the locked set carries known vulnerabilities whose fixes exist in
newer releases (see the pip-audit job in .github/workflows/headless-ci.yml).
Those are cleared by regenerating the lockfiles, not by code changes, so they
must not break the build. A vulnerability with NO available fix version is
stuck and must block.
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path


def main() -> int:
    report_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("pip-audit-report.json")
    data = json.loads(report_path.read_text(encoding="utf-8"))
    by_package: Counter[str] = Counter()
    no_fix: list[tuple[str, str, str]] = []
    for dep in data.get("dependencies", []):
        for vuln in dep.get("vulns", []):
            by_package[dep["name"]] += 1
            if not vuln.get("fix_versions"):
                no_fix.append((dep["name"], dep["version"], vuln["id"]))
    total = sum(by_package.values())
    print(f"pip-audit: {total} known vulnerabilities in {len(by_package)} packages: {dict(by_package)}")
    if no_fix:
        print(f"FAIL: {len(no_fix)} vulnerabilities have no fix version:")
        for name, version, vuln_id in no_fix:
            print(f"  {name} {version} {vuln_id}")
        return 1
    print("OK: every known vulnerability has an available fix version (lock regeneration backlog).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
