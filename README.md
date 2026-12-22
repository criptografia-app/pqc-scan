<p align="center"><img src="assets/banner.svg" alt="pqc-scan — CRIPTOGRAFIA, a Sec/AI-first company" width="100%"></p>

<p align="center">
  <a href="https://criptografia.app"><img src="https://raw.githubusercontent.com/criptografia-app/www.criptografia.app/main/assets/img/logo-turing.png" alt="CRIPTOGRAFIA logo" width="84"></a>
</p>

<h1 align="center">pqc-scan</h1>

<p align="center"><strong>Where is your quantum-vulnerable cryptography hiding?</strong><br>
Post-quantum crypto inventory for your repo — CBOM-style JSON + risk report vs the 2030 / 2035 deadlines.</p>

<p align="center"><img alt="status: beta · pre-revenue" src="https://img.shields.io/badge/status-beta%20%C2%B7%20pre-revenue-e09040?style=flat-square&labelColor=04060a"> <img alt="GitHub Action: ready" src="https://img.shields.io/badge/GitHub%20Action-ready-F7C948?style=flat-square&labelColor=04060a"> <img alt="python: 3.9+ stdlib" src="https://img.shields.io/badge/python-3.9%2B%20stdlib-3776AB?style=flat-square&labelColor=04060a"> <img alt="output: CBOM JSON + MD" src="https://img.shields.io/badge/output-CBOM%20JSON%20%2B%20MD-19f59a?style=flat-square&labelColor=04060a"> <img alt="license: MIT" src="https://img.shields.io/badge/license-MIT-c8a448?style=flat-square&labelColor=04060a"></p>

<p align="center">
  <a href="https://criptografia.app"><strong>criptografia.app</strong></a> ·
  <a href="mailto:marco@criptografia.app">marco@criptografia.app</a> ·
  <a href="https://github.com/criptografia-app">github.com/criptografia-app</a>
</p>

---

## Why this exists

|  |  |
|---|---|
| **Inventory** | RSA · ECDSA · EdDSA · DH · ECDH · DSA, per file & line |
| **Key sizes** | Flags <2048-bit critical, <3072-bit high |
| **Broken today** | MD5 · SHA-1 · DES/3DES · RC4 · legacy TLS |
| **CI gate** | Fail the build on critical findings |

```mermaid
flowchart LR
    A["Repo / PR"] --> B["pqc-scan"] --> C["CBOM inventory"] --> D["Risk report"] --> E["Migration plan"]
    style A fill:#04060a,stroke:#F7C948,color:#f5efe0
    style C fill:#0e0c07,stroke:#F7C948,color:#f5efe0
    style E fill:#04060a,stroke:#19f59a,color:#f5efe0
```


**Status: beta.** A free, open-source (MIT) GitHub Action + CLI from
[CRIPTOGRAFIA](https://criptografia.app) that inventories quantum-vulnerable
cryptography in your repo — the first step of a post-quantum migration.

## The problem

RSA, ECDSA, EdDSA, DH and ECDH are all broken by a cryptographically
relevant quantum computer (Shor's algorithm). NIST's transition guidance
plans to **deprecate quantum-vulnerable algorithms after 2030 and disallow
them after 2035** — and "harvest now, decrypt later" means data encrypted
today with RSA/ECDH may already be at risk. Most teams cannot answer the
first migration question: *where is this cryptography in our codebase?*
pqc-scan gives you that inventory as a CBOM-style JSON document plus a
readable markdown risk report.

It heuristically detects, per file and line:

- RSA, ECDSA, EdDSA/Ed25519, DH, ECDH/X25519, DSA usage
- Key sizes (flagging <2048-bit as critical, <3072-bit as high)
- Weak hashes/ciphers broken today: MD5, SHA-1, DES/3DES, RC4
- Legacy TLS (SSLv2/v3, TLS 1.0/1.1) and certificate/key files
  (`.pem`, `.crt`, `.key`, `.p12`, …)

Stdlib-only Python 3.9+. Heuristic and line-based: a starting inventory for
human review, **not** a proof of PQC readiness and not a compliance claim.

## Quickstart — GitHub Action

```yaml
name: pqc-scan
on: [push, pull_request]
jobs:
  pqc-scan:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: criptografia-app/pqc-scan@v0  # beta; pin a tag/SHA you reviewed
        with:
          path: "."
          fail-on: "critical"   # never|low|medium|high|critical
      - uses: actions/upload-artifact@v4
        if: always()
        with:
          name: pqc-scan-report
          path: |
            pqc-scan-report.json
            pqc-scan-report.md
```

## Quickstart — CLI

```bash
python3 pqc_scan.py . --json report.json --md report.md --fail-on high
python3 pqc_scan.py fixtures          # prints CBOM-style JSON to stdout
python3 -m unittest discover -s tests -v
```

## Example output

```
$ python3 pqc_scan.py fixtures --json /tmp/r.json --md /tmp/r.md
pqc-scan: 4 files, 18 findings {'critical': 3, 'high': 14, 'medium': 1} by_algorithm={...}
```

Markdown excerpt:

| Severity | Algorithm | Location | Recommendation |
|---|---|---|---|
| critical | MD5 | `vulnerable.py:18` | MD5 is collision-broken today… |
| high | RSA | `vulnerable.py:10` | Plan migration to ML-KEM / ML-DSA… |
| high | ECDH | `legacy.js:5` | Harvest-now-decrypt-later risk… |

(Counts above are from the bundled `fixtures/`; run it to see your own.)

---

## Work with CRIPTOGRAFIA

> **Full PQC diagnosis — inventory, CBOM and phased migration roadmap — from **US$400**.**

**CRIPTOGRAFIA is a Sec/AI-first company** — security for AI agents and
post-quantum migration. Cryptography is our wedge, inside the security budget.

|  |  |
|---|---|
| 🌐 Site | [criptografia.app](https://criptografia.app) |
| ✉️ Email | [marco@criptografia.app](mailto:marco@criptografia.app) |
| 🔎 Diagnosis | PQC / agent-security diagnosis from **US$400** |

## The Sec/AI-first family

| Repo | What it does |
|---|---|
| [pqc-scan](https://github.com/criptografia-app/pqc-scan) | PQC inventory Action | ← **you are here**
| [agent-guardrails](https://github.com/criptografia-app/agent-guardrails) | agent/MCP config scan |
| [mcp-audit](https://github.com/criptografia-app/mcp-audit) | MCP blast-radius audit |
| [agent-pentest](https://github.com/criptografia-app/agent-pentest) | authorized agent pentest |
| [token-usage](https://github.com/criptografia-app/token-usage) | LLM cost + budget gate |
| [prompt-injection-suite](https://github.com/criptografia-app/prompt-injection-suite) | injection test suite |
| [private-desk-lite](https://github.com/criptografia-app/private-desk-lite) | fail-closed policy engine |
| [pqc-roadmap](https://github.com/criptografia-app/pqc-roadmap) | PQC migration roadmap |
| [secops-panel](https://github.com/criptografia-app/secops-panel) | SecOps dashboard demo |
| [genesis-card-kit](https://github.com/criptografia-app/genesis-card-kit) | cold-storage onboarding |

## Honest status

Beta, pre-revenue, building in public. No clients or traction claimed, no
certifications claimed. Findings are leads for human review — not a guarantee
of safety and not a compliance certificate.

## License

MIT — see [LICENSE](LICENSE).

<p align="center">
  <a href="https://criptografia.app"><img src="https://raw.githubusercontent.com/criptografia-app/www.criptografia.app/main/assets/img/logo-turing.png" alt="CRIPTOGRAFIA" width="44"></a><br>
  <sub><strong>CRIPTOGRAFIA</strong> · Sec/AI-first · security that can't lose your sats</sub>
</p>
