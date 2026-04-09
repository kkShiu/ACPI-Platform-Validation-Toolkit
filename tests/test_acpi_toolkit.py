import argparse
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = REPO_ROOT / "scripts" / "acpi_toolkit.py"

spec = importlib.util.spec_from_file_location("acpi_toolkit", MODULE_PATH)
acpi_toolkit = importlib.util.module_from_spec(spec)
assert spec is not None and spec.loader is not None
sys.modules[spec.name] = acpi_toolkit
spec.loader.exec_module(acpi_toolkit)


class AcpiToolkitTests(unittest.TestCase):
    def test_parse_iasl_totals_prefers_summary_line(self):
        text = """
DefinitionBlock (...)\n
1234 lines, 2 Errors, 5 Warnings, 7 Remarks\n
"""

        totals = acpi_toolkit._parse_iasl_totals(text)

        self.assertEqual((1234, 2, 5, 7), totals)

    def test_parse_iasl_totals_falls_back_to_keyword_counting(self):
        text = "error\nwarning\nremark\nwarning\n"

        totals = acpi_toolkit._parse_iasl_totals(text)

        self.assertEqual(4, totals[0])
        self.assertEqual(1, totals[1])
        self.assertEqual(2, totals[2])
        self.assertEqual(1, totals[3])

    def test_summarize_run_collects_ae_codes(self):
        with tempfile.TemporaryDirectory() as tmp:
            run_dir = Path(tmp)
            (run_dir / "iasl-compile.log").write_text(
                "50 lines, 1 Errors, 2 Warnings, 0 Remarks\nAE_NOT_FOUND\nAE_ALREADY_EXISTS\n",
                encoding="utf-8",
            )
            (run_dir / "acpi-runtime.log").write_text(
                "kernel: AE_NOT_FOUND while evaluating method\n",
                encoding="utf-8",
            )

            summary = acpi_toolkit.summarize_run(run_dir)

            self.assertEqual(50, summary.total_lines)
            self.assertEqual(1, summary.errors)
            self.assertEqual(2, summary.warnings)
            self.assertEqual(0, summary.remarks)
            self.assertEqual(2, summary.ae_codes["AE_NOT_FOUND"])
            self.assertEqual(1, summary.ae_codes["AE_ALREADY_EXISTS"])

    def test_compare_summaries_reports_delta_and_new_codes(self):
        base = acpi_toolkit.RunSummary(
            run_path="base-run",
            generated_at="2026-04-08T09:00:00",
            iasl_compile_log="base/iasl-compile.log",
            runtime_log=None,
            total_lines=10,
            errors=1,
            warnings=2,
            remarks=0,
            ae_codes={"AE_NOT_FOUND": 1},
        )
        new = acpi_toolkit.RunSummary(
            run_path="new-run",
            generated_at="2026-04-08T09:10:00",
            iasl_compile_log="new/iasl-compile.log",
            runtime_log=None,
            total_lines=20,
            errors=3,
            warnings=1,
            remarks=4,
            ae_codes={"AE_ALREADY_EXISTS": 2},
        )

        report = acpi_toolkit.compare_summaries(base, new)

        self.assertIn("- Errors: +2", report)
        self.assertIn("- Warnings: -1", report)
        self.assertIn("- Remarks: +4", report)
        self.assertIn("- AE_ALREADY_EXISTS: 2", report)
        self.assertIn("- AE_NOT_FOUND: 1", report)

    def test_cmd_summarize_writes_markdown_and_json_outputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            run_dir = Path(tmp) / "run-import-test"
            run_dir.mkdir()
            (run_dir / "iasl-compile.log").write_text(
                "20 lines, 0 Errors, 1 Warnings, 1 Remarks\n",
                encoding="utf-8",
            )

            markdown_out = Path(tmp) / "summary.md"
            json_out = Path(tmp) / "summary.json"
            args = argparse.Namespace(
                run=str(run_dir),
                output=str(markdown_out),
                json=str(json_out),
            )

            rc = acpi_toolkit.cmd_summarize(args)

            self.assertEqual(0, rc)
            self.assertTrue(markdown_out.exists())
            self.assertTrue(json_out.exists())
            self.assertIn("ACPI Run Summary", markdown_out.read_text(encoding="utf-8"))

            payload = json.loads(json_out.read_text(encoding="utf-8"))
            self.assertEqual(0, payload["errors"])
            self.assertEqual(1, payload["warnings"])
            self.assertEqual(1, payload["remarks"])


if __name__ == "__main__":
    unittest.main()