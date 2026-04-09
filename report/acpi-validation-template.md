# ACPI Validation Report Template

## Run Metadata

- Date:
- Engineer:
- Platform/Board:
- BIOS/UEFI Version:
- Source OS + Kernel:
- Run ID (logs folder):

## Scope

- [ ] Imported `acpidump.out`
- [ ] AML disassembly
- [ ] AML compile check
- [ ] Runtime log review (optional)
- [ ] Run-to-run comparison (optional)

## Tooling

- `python3` version:
- `acpixtract` version:
- `iasl` version:

## Artifact Paths

- `acpidump.out`:
- Extracted tables (`*.dat`):
- Disassembly (`*.dsl`):
- Compile output (`iasl-compile.log`):
- Summary markdown (`acpi-summary.md`):
- Summary JSON (`acpi-summary.json`):
- Runtime ACPI log (`acpi-runtime.log`, optional):

## Compile Summary (`iasl`)

- Errors:
- Warnings:
- Remarks:

Top issues:

1.
2.
3.

## Runtime Log Findings

- Recurring ACPI errors observed:
- GPE/interrupt anomalies:
- Device init failures:

## Imported Run Assessment

| Check                   | Result (Pass/Fail) | Notes |
| ----------------------- | ------------------ | ----- |
| `acpidump.out` imported |                    |       |
| Tables extracted        |                    |       |
| DSL generated           |                    |       |
| Compile log reviewed    |                    |       |
| Summary reviewed        |                    |       |

## Regression Assessment

- Compared to previous run:
- New failures:
- Resolved issues:

## Recommended Actions

- Firmware changes:
- ACPI method/table fixes:
- Re-test plan:

## Final Decision

- Overall status: [ ] Pass [ ] Conditional Pass [ ] Fail
- Reviewer:
- Approval date:
