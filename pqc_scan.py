#!/usr/bin/env python3
"""pqc-scan: inventory quantum-vulnerable cryptography in a repo tree.

Stdlib only. Heuristic, line-based scanning — a starting inventory for a
post-quantum migration (CBOM-style), not a proof of absence. Beta software.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

VERSION = "0.1.0"

SKIP_DIRS = {".git", ".hg", ".svn", "node_modules", "__pycache__",
             ".venv", "venv", "dist", "build", ".tox", ".mypy_cache"}
CERT_EXTS = {".pem", ".crt", ".cer", ".der", ".key", ".p12", ".pfx", ".jks", ".keystore"}
TEXT_EXTS = {".py", ".js", ".ts", ".tsx", ".jsx", ".go", ".java", ".rb", ".php",
             ".c", ".h", ".cpp", ".hpp", ".cs", ".rs", ".sh", ".yml", ".yaml",
             ".json", ".toml", ".cfg", ".ini", ".conf", ".txt", ".md", ".env",
             ".tf", ".gradle", ".properties", ".xml", ""}

# (algorithm, category, severity, regex, recommendation)
RULES = [
    ("RSA", "asymmetric-encryption/signature", "high",
     re.compile(r"\bRSA\b|rsa_(?:encrypt|sign|generate)|KeyPairGenerator\.getInstance\(\s*[\"']RSA", re.I),
     "Plan migration to ML-KEM (key establishment) / ML-DSA or SLH-DSA (signatures); hybrid during transition."),
    ("ECDSA", "signature", "high",
     re.compile(r"\bECDSA\b|ec\.ECDSA|EllipticCurve.*[Ss]ign|ES256|ES384|ES512", re.I),
     "Plan migration to ML-DSA or SLH-DSA; inventory where signatures must stay verifiable long-term."),
    ("EdDSA", "signature", "high",
     re.compile(r"\bEdDSA\b|Ed25519|Ed448|ed25519", re.I),
     "EdDSA is broken by Shor's algorithm like other ECC; plan ML-DSA/SLH-DSA migration."),
    ("ECDH", "key-agreement", "high",
     re.compile(r"\bECDH\b|X25519|X448|ecdh_|derive.*shared.*secret", re.I),
     "Harvest-now-decrypt-later risk: prioritise ML-KEM (hybrid X25519+ML-KEM) for key establishment."),
    ("DH", "key-agreement", "high",
     re.compile(r"\bDiffie[- ]?Hellman\b|\bDH\b.*(?:key|param|exchange)|\bdhparam\b|DHE[_-]", re.I),
     "Harvest-now-decrypt-later risk: replace finite-field DH with ML-KEM hybrid key establishment."),
    ("DSA", "signature", "high",
     re.compile(r"\bDSA\b(?!.*\bECDSA\b)|dsa_(?:sign|generate)", re.I),
     "DSA is quantum-vulnerable and already legacy; migrate to ML-DSA/SLH-DSA."),
    ("MD5", "weak-hash", "critical",
     re.compile(r"\bMD5\b|hashlib\.md5|createHash\(\s*[\"']md5", re.I),
     "MD5 is collision-broken today, independent of quantum risk. Replace with SHA-256+ / SHA-3."),
    ("SHA1", "weak-hash", "high",
     re.compile(r"\bSHA[-_]?1\b|hashlib\.sha1|createHash\(\s*[\"']sha1", re.I),
     "SHA-1 is collision-broken; replace with SHA-256+ / SHA-3 (note: git object ids are a known exception)."),
    ("DES/3DES", "weak-cipher", "critical",
     re.compile(r"\b3DES\b|\bTripleDES\b|DESede|\bDES\b.*(?:cipher|encrypt|key)", re.I),
     "DES/3DES are broken/legacy today. Replace with AES-256-GCM or ChaCha20-Poly1305."),
    ("RC4", "weak-cipher", "critical",
     re.compile(r"\bRC4\b|ARCFOUR", re.I),
     "RC4 is broken today. Replace with AES-256-GCM or ChaCha20-Poly1305."),
    ("TLS-legacy", "protocol", "high",
     re.compile(r"TLSv?1[._][01]\b|SSLv[23]\b|PROTOCOL_TLSv1(?:_[01])?\b|MinProtocol\s*=\s*TLSv1\.[01]", re.I),
     "Disable TLS 1.0/1.1 and SSL; require TLS 1.2+ (prefer 1.3) and check PQC-hybrid key-exchange support."),
]

KEY_SIZE_RE = re.compile(
    r"(?:key[_-]?size|keySize|modulus[_-]?length|bits)\s*[=:]\s*(512|1024|2048|3072|4096|8192)\b"
    r"|\b(512|1024|2048|3072|4096|8192)[- ]?bit\b", re.I)
SEVERITY_ORDER = {"low": 0, "medium": 1, "high": 2, "critical": 3}
NIST_TIMELINE = ("NIST PQC transition planning horizon: quantum-vulnerable "
                 "algorithms deprecated after 2030, disallowed after 2035 "
                 "(NIST IR 8547 transition guidance). Long-lived data needs "
                 "action well before then (harvest-now, decrypt-later).")


def is_probably_text(path: Path) -> bool:
    if path.suffix.lower() in CERT_EXTS:
        return True
    if path.suffix.lower() not in TEXT_EXTS:
        return False
    try:
        chunk = path.read_bytes()[:4096]
    except OSError:
        return False
    return b"\x00" not in chunk


def scan_file(path: Path, root: Path) -> list[dict]:
    rel = str(path.relative_to(root)) if path.is_relative_to(root) else str(path)
    findings: list[dict] = []
    if path.suffix.lower() in CERT_EXTS:
        findings.append({
            "algorithm": "certificate/key-material", "category": "tls-cert-file",
            "severity": "medium", "file": rel, "line": 0,
            "evidence": f"file extension {path.suffix.lower()}",
            "recommendation": "Inventory this certificate/key: algorithm, key size, expiry, and issuer PQC roadmap. Never commit private keys.",
            "quantum_vulnerable": "unknown-until-inspected",
        })
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return findings
    for lineno, line in enumerate(text.splitlines(), 1):
        for algo, category, severity, regex, rec in RULES:
            if regex.search(line):
                findings.append({
                    "algorithm": algo, "category": category, "severity": severity,
                    "file": rel, "line": lineno,
                    "evidence": line.strip()[:160],
                    "recommendation": rec,
                    "quantum_vulnerable": category not in ("weak-hash", "weak-cipher", "protocol"),
                })
        m = KEY_SIZE_RE.search(line)
        if m:
            bits = int(m.group(1) or m.group(2))
            sev = "critical" if bits < 2048 else "high" if bits < 3072 else "medium"
            findings.append({
                "algorithm": f"key-size-{bits}", "category": "key-size",
                "severity": sev, "file": rel, "line": lineno,
                "evidence": line.strip()[:160],
                "recommendation": ("Below current classical minimums; replace now."
                                   if bits < 2048 else
                                   "Classically acceptable for now, but size does not fix quantum vulnerability; plan PQC migration."),
                "quantum_vulnerable": True, "key_bits": bits,
            })
    return findings


def scan(root: Path) -> dict:
    root = root.resolve()
    files = [root] if root.is_file() else sorted(
        p for p in root.rglob("*")
        if p.is_file() and not (set(p.relative_to(root).parts) & SKIP_DIRS))
    findings: list[dict] = []
    scanned = 0
    for path in files:
        if is_probably_text(path):
            scanned += 1
            findings.extend(scan_file(path, root if root.is_dir() else root.parent))
    findings.sort(key=lambda f: (-SEVERITY_ORDER[f["severity"]], f["file"], f["line"]))
    by_algo = Counter(f["algorithm"] for f in findings)
    by_sev = Counter(f["severity"] for f in findings)
    return {
        "bomFormat": "CBOM-style (CycloneDX-inspired, not a compliance claim)",
        "tool": {"name": "pqc-scan", "version": VERSION, "vendor": "CRIPTOGRAFIA", "status": "beta"},
        "target": str(root),
        "files_scanned": scanned,
        "nist_timeline": NIST_TIMELINE,
        "summary": {"total_findings": len(findings),
                    "by_severity": dict(sorted(by_sev.items())),
                    "by_algorithm": dict(sorted(by_algo.items()))},
        "cryptographic_assets": [
            {"algorithm": algo, "occurrences": n,
             "locations": sorted({f["file"] for f in findings if f["algorithm"] == algo})}
            for algo, n in sorted(by_algo.items())],
        "findings": findings,
    }


def to_markdown(report: dict) -> str:
    s = report["summary"]
    lines = ["# pqc-scan report (beta)", "",
             f"Target: `{report['target']}`  ",
             f"Files scanned: {report['files_scanned']}  ",
             f"Findings: **{s['total_findings']}** "
             f"({', '.join(f'{k}: {v}' for k, v in s['by_severity'].items()) or 'none'})",
             "", f"> {report['nist_timeline']}", "",
             "## Cryptographic assets", "",
             "| Algorithm | Occurrences | Files |", "|---|---|---|"]
    for a in report["cryptographic_assets"]:
        lines.append(f"| {a['algorithm']} | {a['occurrences']} | {len(a['locations'])} |")
    lines += ["", "## Findings", "",
              "| Severity | Algorithm | Location | Evidence | Recommendation |",
              "|---|---|---|---|---|"]
    for f in report["findings"]:
        loc = f"{f['file']}:{f['line']}" if f["line"] else f["file"]
        ev = f["evidence"].replace("|", "\\|")
        lines.append(f"| {f['severity']} | {f['algorithm']} | `{loc}` | `{ev}` | {f['recommendation']} |")
    if not report["findings"]:
        lines.append("| - | - | - | No heuristic matches. This is not proof of PQC readiness. | - |")
    lines += ["", "---",
              "Heuristic scan by pqc-scan (beta) from CRIPTOGRAFIA. "
              "Want a reviewed CBOM + migration plan? https://criptografia.app — marco@criptografia.app"]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Scan a repo tree for quantum-vulnerable cryptography.")
    ap.add_argument("path", nargs="?", default=".", help="file or directory to scan (default: .)")
    ap.add_argument("--json", dest="json_out", help="write CBOM-style JSON report to this path")
    ap.add_argument("--md", dest="md_out", help="write markdown risk report to this path")
    ap.add_argument("--fail-on", choices=["never", "low", "medium", "high", "critical"],
                    default="never", help="exit 1 if any finding is at/above this severity")
    args = ap.parse_args(argv)
    target = Path(args.path)
    if not target.exists():
        print(f"error: path not found: {target}", file=sys.stderr)
        return 2
    report = scan(target)
    if args.json_out:
        Path(args.json_out).write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    if args.md_out:
        Path(args.md_out).write_text(to_markdown(report), encoding="utf-8")
    if not args.json_out and not args.md_out:
        print(json.dumps(report, indent=2))
    else:
        s = report["summary"]
        print(f"pqc-scan: {report['files_scanned']} files, {s['total_findings']} findings "
              f"{s['by_severity']} by_algorithm={s['by_algorithm']}")
    if args.fail_on != "never":
        threshold = SEVERITY_ORDER[args.fail_on]
        if any(SEVERITY_ORDER[f["severity"]] >= threshold for f in report["findings"]):
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
