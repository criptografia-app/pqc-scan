import contextlib
import io
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import pqc_scan  # noqa: E402

FIXTURES = Path(__file__).resolve().parent.parent / "fixtures"


class TestPqcScan(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = pqc_scan.scan(FIXTURES)
        cls.algos = {f["algorithm"] for f in cls.report["findings"]}

    def test_detects_quantum_vulnerable_algorithms(self):
        for algo in ("RSA", "ECDSA", "EdDSA", "ECDH", "DH"):
            self.assertIn(algo, self.algos)

    def test_detects_weak_hash_and_legacy_tls(self):
        self.assertIn("MD5", self.algos)
        self.assertIn("SHA1", self.algos)
        self.assertIn("TLS-legacy", self.algos)

    def test_detects_key_size_and_cert_file(self):
        self.assertIn("key-size-2048", self.algos)
        self.assertIn("certificate/key-material", self.algos)

    def test_clean_file_has_no_findings(self):
        clean = [f for f in self.report["findings"] if f["file"].endswith("clean.py")]
        self.assertEqual(clean, [])

    def test_report_is_json_serialisable_cbom_style(self):
        payload = json.loads(json.dumps(self.report))
        self.assertIn("CBOM", payload["bomFormat"])
        self.assertIn("2030", payload["nist_timeline"])
        self.assertIn("2035", payload["nist_timeline"])
        self.assertGreater(payload["summary"]["total_findings"], 0)

    def test_markdown_report(self):
        md = pqc_scan.to_markdown(self.report)
        self.assertIn("# pqc-scan report", md)
        self.assertIn("criptografia.app", md)

    @staticmethod
    def _quiet(fn, *args):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return fn(args[0])

    def test_fail_on_exit_code(self):
        self.assertEqual(self._quiet(pqc_scan.main, [str(FIXTURES), "--fail-on", "critical"]), 1)
        self.assertEqual(self._quiet(pqc_scan.main, [str(FIXTURES / "clean.py"), "--fail-on", "low"]), 0)
        self.assertEqual(self._quiet(pqc_scan.main, ["/nonexistent-pqc-scan-path"]), 2)


if __name__ == "__main__":
    unittest.main()
