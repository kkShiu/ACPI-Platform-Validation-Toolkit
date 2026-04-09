#!/usr/bin/env python3
"""ACPI artifact toolkit for macOS/Linux offline analysis.

Primary workflow:
1. Obtain `acpidump.out` from a target system.
2. Import it into this repo with `import-dump`.
3. Review generated logs and summary files.
4. Compare runs with `compare`.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
from collections import Counter
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable, Sequence

IASL_TOTALS_RE = re.compile(
    r"(?P<lines>\d+)\s+lines,\s+"
    r"(?P<errors>\d+)\s+Errors?,\s+"
    r"(?P<warnings>\d+)\s+Warnings?,\s+"
    r"(?P<remarks>\d+)\s+Remarks?",
    re.IGNORECASE,
)
AE_CODE_RE = re.compile(r"\b(AE_[A-Z0-9_]+)\b")


@dataclass
class RunSummary:
    run_path: str
    generated_at: str
    iasl_compile_log: str
    runtime_log: str | None
    total_lines: int
    errors: int
    warnings: int
    remarks: int
    ae_codes: dict[str, int]


def _timestamp() -> str:
    """Return a filesystem-friendly timestamp for run folder names."""
    return datetime.now().strftime("%Y%m%d-%H%M%S")


def _read_text(path: Path) -> str:
    """Read UTF-8 text and return empty string if file does not exist."""
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except FileNotFoundError:
        return ""


def _write_text(path: Path, content: str) -> None:
    """Write text to disk, creating parent directories when needed."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def _require_cmd(name: str) -> str:
    """Resolve a required external command from PATH or exit."""
    cmd = shutil.which(name)
    if not cmd:
        raise SystemExit(f"ERROR: required command not found in PATH: {name}")
    return cmd


def _run_command(command: Sequence[str], cwd: Path, output_path: Path) -> int:
    """Run a subprocess, persist stdout/stderr log, and return exit code."""
    proc = subprocess.run(
        list(command),
        cwd=str(cwd),
        text=True,
        capture_output=True,
        check=False,
    )
    content = []
    content.append(f"$ {' '.join(command)}\n")
    if proc.stdout:
        content.append(proc.stdout)
    if proc.stderr:
        if proc.stdout and not proc.stdout.endswith("\n"):
            content.append("\n")
        content.append(proc.stderr)
    content.append(f"\n[exit_code={proc.returncode}]\n")
    _write_text(output_path, "".join(content))
    return proc.returncode


def _parse_iasl_totals(text: str) -> tuple[int, int, int, int]:
    """Parse iasl totals; fallback to keyword counting if summary is missing."""
    matches = list(IASL_TOTALS_RE.finditer(text))
    if matches:
        match = matches[-1]
        return (
            int(match.group("lines")),
            int(match.group("errors")),
            int(match.group("warnings")),
            int(match.group("remarks")),
        )

    lines = len(text.splitlines())
    errors = len(re.findall(r"\berror\b", text, flags=re.IGNORECASE))
    warnings = len(re.findall(r"\bwarning\b", text, flags=re.IGNORECASE))
    remarks = len(re.findall(r"\bremark\b", text, flags=re.IGNORECASE))
    return lines, errors, warnings, remarks


def _collect_ae_codes(texts: Iterable[str]) -> Counter[str]:
    """Count AE_* error tokens across one or more text blobs."""
    counter: Counter[str] = Counter()
    for text in texts:
        counter.update(AE_CODE_RE.findall(text))
    return counter


def summarize_run(run_path: Path) -> RunSummary:
    """Build a normalized run summary from compile/runtime logs."""
    iasl_log = run_path / "iasl-compile.log"
    runtime_log = run_path / "acpi-runtime.log"

    iasl_text = _read_text(iasl_log)
    runtime_text = _read_text(runtime_log)

    lines, errors, warnings, remarks = _parse_iasl_totals(iasl_text)
    ae_codes = _collect_ae_codes([iasl_text, runtime_text])

    return RunSummary(
        run_path=str(run_path),
        generated_at=datetime.now().isoformat(timespec="seconds"),
        iasl_compile_log=str(iasl_log),
        runtime_log=str(runtime_log) if runtime_log.exists() else None,
        total_lines=lines,
        errors=errors,
        warnings=warnings,
        remarks=remarks,
        ae_codes=dict(sorted(ae_codes.items(), key=lambda item: (-item[1], item[0]))),
    )


def build_markdown(summary: RunSummary) -> str:
    """Render a human-readable markdown report for one run summary."""
    ae_section = "\n".join(
        f"- {name}: {count}" for name, count in summary.ae_codes.items()
    ) or "- None detected"

    return f"""# ACPI Run Summary

- Generated at: {summary.generated_at}
- Run path: {summary.run_path}
- Compile log: {summary.iasl_compile_log}
- Runtime log: {summary.runtime_log or 'Not found'}

## iasl Compile Totals
- Total lines scanned: {summary.total_lines}
- Errors: {summary.errors}
- Warnings: {summary.warnings}
- Remarks: {summary.remarks}

## AE_* Pattern Counts
{ae_section}
"""


def compare_summaries(base: RunSummary, new: RunSummary) -> str:
    """Render markdown-style delta report between two run summaries."""
    base_codes = Counter(base.ae_codes)
    new_codes = Counter(new.ae_codes)

    newly_appeared = {key: value for key, value in new_codes.items() if base_codes[key] == 0}
    resolved = {key: value for key, value in base_codes.items() if new_codes[key] == 0}

    lines = [
        "# ACPI Run Comparison",
        "",
        f"- Base: {base.run_path}",
        f"- New: {new.run_path}",
        "",
        "## Totals Delta (new - base)",
        f"- Errors: {new.errors - base.errors:+d}",
        f"- Warnings: {new.warnings - base.warnings:+d}",
        f"- Remarks: {new.remarks - base.remarks:+d}",
        "",
        "## Newly Appeared AE_*",
    ]

    if newly_appeared:
        lines.extend(f"- {key}: {value}" for key, value in sorted(newly_appeared.items()))
    else:
        lines.append("- None")

    lines.extend(["", "## Resolved AE_*"])
    if resolved:
        lines.extend(f"- {key}: {value}" for key, value in sorted(resolved.items()))
    else:
        lines.append("- None")

    return "\n".join(lines) + "\n"


def _write_summary_outputs(run_path: Path) -> RunSummary:
    """Generate and persist both markdown/json summary outputs for a run."""
    summary = summarize_run(run_path)
    _write_text(run_path / "acpi-summary.md", build_markdown(summary))
    _write_text(run_path / "acpi-summary.json", json.dumps(asdict(summary), indent=2))
    return summary


def _write_tool_versions(run_path: Path) -> None:
    """Capture tool metadata and versions into tool-versions.log."""
    lines = [
        f"Generated at: {datetime.now().isoformat(timespec='seconds')}",
        f"Host: {shutil.which('python3') or 'python3 not found'}",
        f"acpixtract: {_require_cmd('acpixtract')}",
        f"iasl: {_require_cmd('iasl')}",
        "",
    ]

    for cmd in (["acpixtract", "-v"], ["iasl", "-v"]):
        proc = subprocess.run(cmd, text=True, capture_output=True, check=False)
        lines.append(f"$ {' '.join(cmd)}")
        output = (proc.stdout or "") + (proc.stderr or "")
        lines.append(output.strip() or "<no output>")
        lines.append("")

    _write_text(run_path / "tool-versions.log", "\n".join(lines).strip() + "\n")


def cmd_import_dump(args: argparse.Namespace) -> int:
    """CLI handler: import an existing acpidump and run offline analysis pipeline."""
    acpidump_path = Path(args.acpidump).expanduser().resolve()
    if not acpidump_path.is_file():
        print(f"ERROR: acpidump file not found: {acpidump_path}")
        return 1

    logs_root = Path(args.logs_root).expanduser().resolve()
    run_name = args.run_name or f"run-import-{_timestamp()}"
    run_path = logs_root / run_name
    run_path.mkdir(parents=True, exist_ok=False)

    shutil.copy2(acpidump_path, run_path / "acpidump.out")
    if args.runtime_log:
        runtime_log = Path(args.runtime_log).expanduser().resolve()
        if runtime_log.is_file():
            shutil.copy2(runtime_log, run_path / "acpi-runtime.log")
        else:
            print(f"ERROR: runtime log not found: {runtime_log}")
            return 1

    _write_tool_versions(run_path)

    extract_rc = _run_command(
        ["acpixtract", "-a", "acpidump.out"],
        cwd=run_path,
        output_path=run_path / "acpixtract.log",
    )
    if extract_rc != 0:
        print(f"ERROR: extraction failed. See {run_path / 'acpixtract.log'}")
        return extract_rc

    # ACPI table extraction output (binary AML tables).
    dat_files = sorted(run_path.glob("*.dat"))
    if not dat_files:
        print(f"ERROR: no .dat files were extracted in {run_path}")
        return 1

    dsdt = run_path / "dsdt.dat"
    ssdts = sorted(run_path.glob("ssdt*.dat"))
    if dsdt.exists() and ssdts:
        disassemble_cmd = ["iasl", "-d", dsdt.name, *[path.name for path in ssdts]]
    elif dsdt.exists():
        disassemble_cmd = ["iasl", "-d", dsdt.name]
    else:
        disassemble_cmd = ["iasl", "-d", *[path.name for path in dat_files]]

    _run_command(disassemble_cmd, cwd=run_path, output_path=run_path / "iasl-disassemble.log")

    # Disassembly output (human-readable DSL source).
    dsl_files = sorted(run_path.glob("*.dsl"))
    if not dsl_files:
        print(f"ERROR: no .dsl files were generated. See {run_path / 'iasl-disassemble.log'}")
        return 1

    dsdt_dsl = run_path / "dsdt.dsl"
    ssdt_dsls = sorted(run_path.glob("ssdt*.dsl"))
    if dsdt_dsl.exists() and ssdt_dsls:
        compile_cmd = ["iasl", "-tc", dsdt_dsl.name, *[path.name for path in ssdt_dsls]]
    elif dsdt_dsl.exists():
        compile_cmd = ["iasl", "-tc", dsdt_dsl.name]
    else:
        compile_cmd = ["iasl", "-tc", *[path.name for path in dsl_files]]

    _run_command(compile_cmd, cwd=run_path, output_path=run_path / "iasl-compile.log")
    summary = _write_summary_outputs(run_path)

    print(build_markdown(summary))
    print(f"Saved run artifacts under: {run_path}")
    return 0


def cmd_summarize(args: argparse.Namespace) -> int:
    """CLI handler: regenerate summary artifacts for an existing run folder."""
    run_path = Path(args.run).expanduser().resolve()
    if not run_path.is_dir():
        print(f"ERROR: run path not found: {run_path}")
        return 1

    summary = _write_summary_outputs(run_path)
    markdown = build_markdown(summary)
    print(markdown)

    if args.output:
        _write_text(Path(args.output).expanduser().resolve(), markdown)
    if args.json:
        _write_text(
            Path(args.json).expanduser().resolve(),
            json.dumps(asdict(summary), indent=2),
        )
    return 0


def cmd_compare(args: argparse.Namespace) -> int:
    """CLI handler: compare two run folders and optionally write a report file."""
    base = Path(args.base).expanduser().resolve()
    new = Path(args.new).expanduser().resolve()
    if not base.is_dir():
        print(f"ERROR: base run path not found: {base}")
        return 1
    if not new.is_dir():
        print(f"ERROR: new run path not found: {new}")
        return 1

    report = compare_summaries(summarize_run(base), summarize_run(new))
    print(report)
    if args.output:
        _write_text(Path(args.output).expanduser().resolve(), report)
    return 0


def build_parser() -> argparse.ArgumentParser:
    """Create the top-level CLI parser and subcommands."""
    parser = argparse.ArgumentParser(description="ACPI offline toolkit for imported dump analysis")
    sub = parser.add_subparsers(dest="command", required=True)

    p_import = sub.add_parser("import-dump", help="Import acpidump.out and analyze it")
    p_import.add_argument("--acpidump", required=True, help="Path to an existing acpidump.out")
    p_import.add_argument("--runtime-log", help="Optional ACPI runtime log from the target system")
    p_import.add_argument("--logs-root", default="logs", help="Logs root directory")
    p_import.add_argument("--run-name", help="Optional explicit run folder name")
    p_import.set_defaults(func=cmd_import_dump)

    p_sum = sub.add_parser("summarize", help="Summarize an existing run folder")
    p_sum.add_argument("--run", required=True, help="Run folder path")
    p_sum.add_argument("--output", help="Optional markdown output path")
    p_sum.add_argument("--json", help="Optional JSON output path")
    p_sum.set_defaults(func=cmd_summarize)

    p_cmp = sub.add_parser("compare", help="Compare two run folders")
    p_cmp.add_argument("--base", required=True, help="Base run folder")
    p_cmp.add_argument("--new", required=True, help="New run folder")
    p_cmp.add_argument("--output", help="Optional markdown output path")
    p_cmp.set_defaults(func=cmd_compare)

    return parser


def main() -> int:
    """Program entry point."""
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())