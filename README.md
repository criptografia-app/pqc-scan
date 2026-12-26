<p align="center"><img src="assets/banner.svg" alt="pqc-scan — CRIPTOGRAFIA, a Sec/AI-first company" width="100%"></p>

<p align="center">
  <a href="https://criptografia.app"><img src="https://raw.githubusercontent.com/criptografia-app/www.criptografia.app/main/assets/img/logo-turing.png" alt="CRIPTOGRAFIA logo" width="84"></a>
</p>

<h1 align="center">pqc-scan</h1>

<p align="center"><strong>Where is your quantum-vulnerable cryptography hiding?</strong><br>
One command inventories RSA, ECC, DH, weak hashes, legacy TLS and cert files across your repo — CBOM-style JSON + a readable risk report, gated in CI.</p>

<p align="center"><a href="https://github.com/criptografia-app/pqc-scan/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/criptografia-app/pqc-scan/actions/workflows/ci.yml/badge.svg"></a> <img alt="status: beta, pre-revenue" src="https://img.shields.io/badge/status-beta%20%C2%B7%20pre-revenue-e09040?style=flat-square&amp;labelColor=04060a"> <img alt="version 0.1.0" src="https://img.shields.io/badge/version-0.1.0-F7C948?style=flat-square&amp;labelColor=04060a"> <img alt="GitHub Action ready" src="https://img.shields.io/badge/GitHub%20Action-ready-F7C948?style=flat-square&amp;labelColor=04060a"> <img alt="Python 3.9+ stdlib only, zero dependencies" src="https://img.shields.io/badge/python-3.9%2B%20%C2%B7%20stdlib%20only-3776AB?style=flat-square&amp;labelColor=04060a"> <img alt="output: CBOM-style JSON and Markdown" src="https://img.shields.io/badge/output-CBOM%20JSON%20%2B%20Markdown-19f59a?style=flat-square&amp;labelColor=04060a"> <img alt="license: MIT" src="https://img.shields.io/badge/license-MIT-c8a448?style=flat-square&amp;labelColor=04060a"></p>

<p align="center">
  <a href="#30-second-quickstart"><strong>Quickstart</strong></a> ·
  <a href="#see-it-run--real-output">Example output</a> ·
  <a href="#github-action">GitHub Action</a> ·
  <a href="#configuration">Configuration</a> ·
  <a href="#faq">FAQ</a> ·
  <a href="https://criptografia.app"><strong>criptografia.app</strong></a> ·
  <a href="mailto:marco@criptografia.app">marco@criptografia.app</a>
</p>

---

> **Honest status: beta, pre-revenue, building in public.** pqc-scan is a free,
> open-source (MIT) tool from [CRIPTOGRAFIA](https://criptografia.app), a
> Sec/AI-first company. No clients, users, stars or certifications are claimed
> here — the value proposition is the inventory itself, and you can verify
> every claim below by running it on the bundled `fixtures/`.

## Why this exists — the stakes

RSA, ECDSA, EdDSA, DH and ECDH all fall to Shor's algorithm on a
cryptographically relevant quantum computer. The deadlines are no longer
theoretical, and they are closer than most migration budgets assume:

| Horizon | What it means for your codebase |
|---|---|
| **Harvest now, decrypt later** | Traffic and archives encrypted today with RSA/ECDH key agreement can be recorded now and decrypted retroactively. For long-lived data, the exposure clock is already running — this is why key agreement migrates first. |
| **CNSA 2.0 — 2027 milestones** | The NSA's Commercial National Security Algorithm Suite 2.0 puts support-and-prefer milestones for post-quantum algorithms on the calendar for national-security systems, with some categories hitting them in **2027**. Vendors selling into that ecosystem feel this first; everyone else inherits the requirements through procurement. |
| **NIST — deprecated after 2030** | NIST's PQC transition guidance (IR 8547) plans to **deprecate** quantum-vulnerable algorithms (RSA, ECDSA, EdDSA, DH, ECDH) after **2030**. |
| **NIST — disallowed after 2035** | The same guidance plans to **disallow** them after **2035**. Code you ship this year will still be running then. |

The replacement standards exist — ML-KEM (FIPS 203) for key establishment,
ML-DSA (FIPS 204) and SLH-DSA (FIPS 205) for signatures, typically deployed
hybrid (classical + PQC) during transition. What most teams cannot answer is
the first migration question: **where is the vulnerable cryptography in our
codebase, exactly, file and line?** pqc-scan answers that in seconds and
keeps answering it on every pull request.

## What it detects

| Capability | Detail | Severity |
|---|---|---|
| **Quantum-vulnerable asymmetric crypto** | RSA, ECDSA (incl. ES256/384/512), EdDSA/Ed25519/Ed448, ECDH (incl. X25519/X448), finite-field DH, DSA — per file and line, with evidence and a migration recommendation per finding | `high` |
| **Explicit key sizes** | `512`–`8192`-bit patterns (`key_size=…`, `2048-bit`, …): below 2048 is below classical minimums; 2048–3071 is classically acceptable but still quantum-vulnerable; 3072+ still needs a migration plan | `critical` / `high` / `medium` |
| **Broken today, quantum or not** | MD5, DES/3DES, RC4 | `critical` |
| **Broken today** | SHA-1 | `high` |
| **Legacy protocols** | SSLv2/v3, TLS 1.0/1.1 configuration | `high` |
| **Certificate / key material** | `.pem` `.crt` `.cer` `.der` `.key` `.p12` `.pfx` `.jks` `.keystore` files flagged for inventory (algorithm, size, expiry, issuer PQC roadmap) | `medium` |
| **CBOM-style inventory** | JSON with `cryptographic_assets` (algorithm → occurrences → locations), summary counts by severity and algorithm, and a `quantum_vulnerable` flag per finding | — |
| **Human risk report** | Markdown report with the NIST timeline, asset table and every finding sorted by severity | — |
| **CI gate** | `--fail-on` threshold with exit code `1`, so new vulnerable crypto can fail a build | — |
| **Zero-dependency, offline** | Python 3.9+ standard library only. No install step, no network calls, your code never leaves the runner | — |

Scanned text extensions include Python, JS/TS, Go, Java, Ruby, PHP, C/C++,
C#, Rust, shell, YAML/JSON/TOML/INI/config, Terraform, Gradle, XML and
extensionless files. `.git`, `node_modules`, virtualenvs, `dist/`/`build/`
and similar directories are skipped automatically.

## 30-second quickstart

No dependencies to install — clone and run:

```bash
git clone https://github.com/criptografia-app/pqc-scan.git
cd pqc-scan
python3 pqc_scan.py fixtures --json report.json --md report.md
```

Then point it at your own code:

```bash
python3 pqc_scan.py /path/to/your/repo --json report.json --md report.md --fail-on high
```

With no `--json`/`--md` flags it prints the full CBOM-style JSON to stdout,
so it pipes cleanly into `jq` or your own tooling.

## See it run — real output

Captured verbatim from the bundled `fixtures/` (a deliberately vulnerable
Python file, a legacy JS file, a fake example cert, and a clean file):

```console
$ python3 pqc_scan.py fixtures --json report.json --md report.md
pqc-scan: 4 files, 18 findings {'critical': 3, 'high': 14, 'medium': 1} by_algorithm={'DES/3DES': 1, 'DH': 1, 'ECDH': 2, 'ECDSA': 2, 'EdDSA': 3, 'MD5': 2, 'RSA': 3, 'SHA1': 1, 'TLS-legacy': 1, 'certificate/key-material': 1, 'key-size-2048': 1}
```

Excerpt from the generated `report.md` (findings are severity-sorted):

| Severity | Algorithm | Location | Evidence | Recommendation |
|---|---|---|---|---|
| critical | MD5 | `legacy.js:11` | `const h = crypto.createHash("md5");` | MD5 is collision-broken today, independent of quantum risk. Replace with SHA-256+ / SHA-3. |
| critical | DES/3DES | `legacy.js:12` | `const cipher = "DESede"; // 3DES` | DES/3DES are broken/legacy today. Replace with AES-256-GCM or ChaCha20-Poly1305. |
| critical | MD5 | `vulnerable.py:18` | `digest_md5 = hashlib.md5(b"data").hexdigest()` | MD5 is collision-broken today, independent of quantum risk. Replace with SHA-256+ / SHA-3. |
| high | ECDH | `legacy.js:5` | `const ecdh = crypto.createECDH("prime256v1");` | Harvest-now-decrypt-later risk: prioritise ML-KEM (hybrid X25519+ML-KEM) for key establishment. |
| high | RSA | `vulnerable.py:9` | `rsa_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)` | Plan migration to ML-KEM (key establishment) / ML-DSA or SLH-DSA (signatures); hybrid during transition. |
| high | key-size-2048 | `vulnerable.py:9` | `rsa_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)` | Classically acceptable for now, but size does not fix quantum vulnerability; plan PQC migration. |
| high | TLS-legacy | `vulnerable.py:22` | `ctx = ssl.SSLContext(ssl.PROTOCOL_TLSv1_1)` | Disable TLS 1.0/1.1 and SSL; require TLS 1.2+ (prefer 1.3) and check PQC-hybrid key-exchange support. |
| medium | certificate/key-material | `example-cert.pem` | `file extension .pem` | Inventory this certificate/key: algorithm, key size, expiry, and issuer PQC roadmap. Never commit private keys. |

And the clean fixture stays clean — symmetric-only modern code produces zero
findings and exit code `0`, even with `--fail-on low`:

```console
$ python3 pqc_scan.py fixtures/clean.py --fail-on low
{ ... "files_scanned": 1, "summary": {"total_findings": 0, ...}, "findings": [] }
$ echo $?
0
```

One honest detail: the scan is heuristic and line-based, so comment lines
mentioning an algorithm (e.g. `# RSA key generation`) count as findings too.
Treat the output as an inventory of leads for human review — deduplicate
comments in triage, and never read "no findings" as proof of PQC readiness.

## GitHub Action

Drop this into `.github/workflows/pqc-scan.yml`:

```yaml
name: pqc-scan
on: [push, pull_request]
jobs:
  pqc-scan:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: criptografia-app/pqc-scan@main
        with:
          path: "."
          fail-on: "critical"   # never | low | medium | high | critical
      - uses: actions/upload-artifact@v4
        if: always()
        with:
          name: pqc-scan-report
          path: |
            pqc-scan-report.json
            pqc-scan-report.md
```

Start with `fail-on: "never"` to get the inventory without breaking builds,
then ratchet the threshold up as you burn findings down. As with any
third-party Action, pin to a commit SHA you have reviewed once you depend on
it in production.

## Configuration

### CLI

```console
$ python3 pqc_scan.py --help
usage: pqc_scan.py [-h] [--json JSON_OUT] [--md MD_OUT]
                   [--fail-on {never,low,medium,high,critical}]
                   [path]
```

| Argument | Default | Description |
|---|---|---|
| `path` (positional) | `.` | File or directory to scan, recursively |
| `--json JSON_OUT` | — | Write the CBOM-style JSON report to this path |
| `--md MD_OUT` | — | Write the Markdown risk report to this path |
| `--fail-on` | `never` | Exit `1` if any finding is at or above this severity: `never` \| `low` \| `medium` \| `high` \| `critical` |
| `-h`, `--help` | — | Show usage and exit |

With neither `--json` nor `--md`, the JSON report goes to stdout instead of
the one-line summary.

**Exit codes:** `0` clean or below threshold · `1` a finding met `--fail-on`
· `2` path not found.

### GitHub Action inputs / outputs

| Input | Default | Description |
|---|---|---|
| `path` | `.` | File or directory to scan |
| `fail-on` | `never` | Fail the job at/above this severity: `never` \| `low` \| `medium` \| `high` \| `critical` |
| `json-output` | `pqc-scan-report.json` | Path for the CBOM-style JSON report |
| `markdown-output` | `pqc-scan-report.md` | Path for the Markdown risk report |

Outputs `json-output` and `markdown-output` echo those paths for downstream
steps (artifact upload, PR comments, dashboards).

## How it works

```mermaid
flowchart LR
    A["Repo / PR diff"] --> B["Walk tree<br/>skip .git, node_modules,<br/>venvs, build dirs"]
    B --> C["Line-based rules<br/>RSA · ECDSA · EdDSA · ECDH · DH · DSA<br/>MD5 · SHA-1 · DES/3DES · RC4 · legacy TLS"]
    C --> D["Key-size + cert-file<br/>inventory"]
    D --> E["CBOM-style JSON<br/>assets · locations · severity"]
    D --> F["Markdown risk report<br/>vs 2030 / 2035"]
    E --> G{"--fail-on<br/>threshold met?"}
    F --> G
    G -- "yes" --> H["Exit 1<br/>CI gate fails"]
    G -- "no" --> I["Exit 0<br/>merge proceeds"]
    style A fill:#04060a,stroke:#F7C948,color:#f5efe0
    style C fill:#0e0c07,stroke:#F7C948,color:#f5efe0
    style E fill:#0e0c07,stroke:#c8a448,color:#f5efe0
    style H fill:#04060a,stroke:#e5484d,color:#f5efe0
    style I fill:#04060a,stroke:#19f59a,color:#f5efe0
```

Deliberately simple: a single stdlib-only Python file, heuristic regex rules
per line, evidence truncated to 160 characters, findings sorted by severity
then location. No AST, no binary analysis, no certificate parsing — yet (see
roadmap). That simplicity is the point for a first inventory: it runs
anywhere Python 3.9+ runs, in well under a second on typical repos, and every
rule is readable in one sitting.

### Limitations, plainly

- **Heuristic, not proof.** Comments and strings can match; obfuscated or
  dynamically-constructed crypto calls can be missed. Absence of findings is
  not a PQC-readiness claim and not a compliance certificate.
- **CBOM-style, not CycloneDX-conformant.** The JSON is inspired by CBOM
  structure (`bomFormat` says so in the output itself); a strict CycloneDX
  export is on the roadmap.
- **Certificates are inventoried, not parsed.** A `.pem` in the tree is
  flagged for review; algorithm/size/expiry extraction is roadmap work.
- **Key sizes** are only detected when written explicitly in the patterns
  above — a key generated with library defaults won't produce a key-size
  finding (the algorithm finding still fires).

## Roadmap

Directions, not dated promises — this is beta software built in public:

- [ ] SARIF output for GitHub code-scanning annotations
- [ ] Strict CycloneDX CBOM export alongside the current CBOM-style JSON
- [ ] Certificate parsing (algorithm, key size, expiry) for flagged cert files
- [ ] Baseline / suppression file so teams can gate on *new* findings only
- [ ] AST-aware rules for Python/JS to cut comment-and-string false positives
- [ ] Hybrid-deployment detection (recognise X25519+ML-KEM etc. as migrated)
- [ ] More ecosystems: dependency-manifest crypto libraries, IaC TLS policies

## Research alignment — Anthropic `crypto-notes`

In December 2026 Anthropic published
[`crypto-notes`](https://github.com/anthropics/crypto-notes), a public set of
cryptography research notes (rough, unpolished, CC0/MIT). We track it because
it works on exactly the problems CRIPTOGRAFIA builds for: post-quantum
signatures, threshold signing, and what happens to custody when the
cryptography changes underneath it.

**Honest framing:** the constructions below are *research we align our
roadmap with* — they are **not implemented in this tool today**, and nothing
here is an endorsement by Anthropic. Where a note maps to something this
tool already does, we say so; where it is future work, we say that too.

pqc-scan inventories quantum-vulnerable cryptography (RSA, ECC, DH, weak
hashes, legacy TLS) so a team knows what must migrate before the NIST
2030/2035 deadlines. The `crypto-notes` work is the other side of that
migration — what the replacement cryptography looks like when it is fast
and standardised:

- [000003 — Fast ML-KEM / ML-DSA](https://github.com/anthropics/crypto-notes/blob/main/notes/000003-fast-mlkem-mldsa/README.md) and
  [000004 — Fast FrodoKEM](https://github.com/anthropics/crypto-notes/blob/main/notes/000004-fast-frodokem/README.md) — performance work on
  the NIST-standardised replacements (FIPS 203/204) and a conservative
  alternative. When pqc-scan flags RSA/ECDSA, these notes are evidence the
  replacements are deployable at production speed, not just standardised
  on paper.
- [000014 — Standards](https://github.com/anthropics/crypto-notes/blob/main/notes/000014-standards/README.md) — the exact FIPS 203/204/205
  transcriptions the other notes build on; our detection rules and
  replacement mapping follow the same standards.
- [000002 — Fast P-521 / P-384](https://github.com/anthropics/crypto-notes/blob/main/notes/000002-fast-p521-p384/README.md) and
  [000016 — Fast hash-to-group for P-384/P-521](https://github.com/anthropics/crypto-notes/blob/main/notes/000016-fast-hash-to-group-p384-p521/README.md)
  — a reminder that classical curves remain in inventories for years;
  pqc-scan flags them as quantum-vulnerable regardless of how fast they
  get.

What is true today: pqc-scan detects and reports; it does not implement
ML-KEM, ML-DSA or FrodoKEM, and it does not migrate anything for you.
Hybrid-deployment detection (recognising X25519+ML-KEM as migrated) is on
the roadmap above.

## FAQ

**Does pqc-scan make us post-quantum ready or compliant?**
No. It produces the inventory a migration starts from. Readiness means
actually migrating (usually hybrid first), and compliance is assessed by
auditors against a framework — a scanner output is evidence input, not a
certificate.

**Why is a 2048-bit RSA key `high` if it's classically fine?**
Because key size doesn't fix quantum vulnerability — Shor's algorithm breaks
RSA at any practical size. The severity encodes migration urgency against
the 2030/2035 horizon, not classical breakability. Below 2048 bits is
`critical` because it's weak *today*.

**What should we migrate first?**
Anything broken today (`critical`: MD5, DES/3DES, RC4, sub-2048 keys), then
key agreement protecting long-lived data (ECDH/DH/RSA key transport —
harvest-now-decrypt-later), then signatures that must stay verifiable for
years (ECDSA/EdDSA/RSA signing). The per-finding recommendations encode
exactly this ordering.

**Does my code leave my machine / CI runner?**
No. Stdlib-only, no network calls, no telemetry. In the Action, the report
files stay in your workspace unless *you* upload them as artifacts.

**False positives in comments and docs — how do we handle them?**
They're expected with a line-based heuristic; triage them as inventory noise.
A baseline/suppression mechanism is on the roadmap. In the meantime, gate CI
on `critical` first, where matches are almost always real usage.

**How is this different from `pqc-roadmap`?**
pqc-scan finds and inventories what's in the code. Its sibling
[pqc-roadmap](https://github.com/criptografia-app/pqc-roadmap) turns a
declared inventory into a phased Discover → Assess → Pilot → Migrate →
Complete plan against the 2030/2035 deadlines.

## Pricing & working with CRIPTOGRAFIA

| | Price | What you get |
|---|---|---|
| **pqc-scan (this repo)** | **Free, MIT** | The scanner, the Action, the reports. Forever. |
| **PQC / agent-security diagnosis** | **from US$400** | A reviewed inventory of your estate, a real CBOM, prioritised findings and a phased migration roadmap — the human pass a heuristic scanner can't do. Entry point, scoped before you commit to more. |
| **Migration & agent-security support** | Talk to us | Hands-on help executing the roadmap: hybrid key exchange, signature migration, agent permission hardening. |

**CRIPTOGRAFIA is a Sec/AI-first company** — security for AI agents and
post-quantum migration. Cryptography is our wedge, inside the security
budget. We are pre-revenue and honest about it: the diagnosis is how we earn
the first clients, and the open-source tools are how you verify we know the
territory before paying anything.

| | |
|---|---|
| 🌐 Site | [criptografia.app](https://criptografia.app) |
| ✉️ Email | [marco@criptografia.app](mailto:marco@criptografia.app) |
| 🔎 Diagnosis | PQC / agent-security diagnosis from **US$400** — email us with your repo size and stack |

## The Sec/AI-first family

Ten small, sharp tools from CRIPTOGRAFIA. Each is beta, MIT, and honest about
its limits:

| Repo | What it does | |
|---|---|---|
| [pqc-scan](https://github.com/criptografia-app/pqc-scan) | Post-quantum crypto inventory for your repo — CBOM-style JSON + risk report vs 2030/2035 | ← **you are here** |
| [agent-guardrails](https://github.com/criptografia-app/agent-guardrails) | Scan AI-agent & MCP configs for wildcard permissions, shell tools, approval bypasses, egress and secrets | |
| [mcp-audit](https://github.com/criptografia-app/mcp-audit) | Per-server MCP blast radius: filesystem, network, env names, auto-approved tools — scored locally | |
| [agent-pentest](https://github.com/criptografia-app/agent-pentest) | Authorized, scoped, benign-canary pentest harness for agents you own | |
| [token-usage](https://github.com/criptografia-app/token-usage) | LLM cost by model, agent, feature and PR — with a CI budget gate | |
| [prompt-injection-suite](https://github.com/criptografia-app/prompt-injection-suite) | Benign canary cases for direct/indirect injection, tool abuse and exfiltration, with a scoring runner | |
| [private-desk-lite](https://github.com/criptografia-app/private-desk-lite) | Fail-closed policy engine between "the agent proposes" and "a human approves" | |
| [pqc-roadmap](https://github.com/criptografia-app/pqc-roadmap) | Turn a crypto inventory into a phased PQC migration plan vs 2030/2035 | |
| [secops-panel](https://github.com/criptografia-app/secops-panel) | Static SecOps dashboard demo: logs, token costs, anomalies, API keys | |
| [genesis-card-kit](https://github.com/criptografia-app/genesis-card-kit) | Genesis Card EVM cold-storage onboarding kit (EN + PT), no real keys in repo | |

## Contributing & tests

Issues and PRs welcome — especially new detection rules with a fixture that
proves them. Run the suite (7 tests, stdlib `unittest`, no installs):

```bash
python3 -m unittest discover -s tests -v
```

## License

MIT — see [LICENSE](LICENSE). Copyright © 2026 CRIPTOGRAFIA.

<p align="center">
  <a href="https://criptografia.app"><img src="https://raw.githubusercontent.com/criptografia-app/www.criptografia.app/main/assets/img/logo-turing.png" alt="CRIPTOGRAFIA" width="44"></a><br>
  <sub><strong>CRIPTOGRAFIA</strong> · Sec/AI-first · security that can't lose your sats</sub>
</p>
