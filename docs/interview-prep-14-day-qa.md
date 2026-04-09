# 14-Day Interview Prep: Exact Questions + Model Answers (+ Sample Code)

## Day 1 — Virtual Memory Basics

### Q1. What is the difference between virtual address and physical address?

**Answer:** A virtual address is the per-process address used by software. A physical address is the real RAM location. The MMU translates virtual addresses to physical addresses using page tables.

### Q2. What is a page fault?

**Answer:** A page fault occurs when a process accesses a virtual page not currently mapped in RAM. The kernel handles it by mapping the page (or rejecting access if invalid).

### Sample code (Python): inspect process memory map

```python
import os
pid = os.getpid()
with open(f"/proc/{pid}/maps", "r") as f:
    print("".join(f.readlines()[:10]))
```

---

## Day 2 — TLB, locality, mmap

### Q1. What is the TLB and why does it matter?

**Answer:** TLB is a cache of recent virtual→physical translations. High TLB hit rate reduces memory access overhead.

### Q2. Why use `mmap`?

**Answer:** `mmap` maps files/memory directly into address space, reducing copy overhead and supporting efficient random access.

### Sample code (Python): file mapping

```python
import mmap
with open("sample.bin", "wb") as f:
    f.write(b"hello world")
with open("sample.bin", "r+b") as f:
    m = mmap.mmap(f.fileno(), 0)
    print(m[:5])
    m.close()
```

---

## Day 3 — Scheduling

### Q1. What is context switching?

**Answer:** Context switching is the scheduler saving one task’s CPU state and restoring another task’s state.

### Q2. What is priority inversion?

**Answer:** A high-priority task waits on a lock held by low-priority task, while medium-priority tasks run. Mitigation: priority inheritance.

### Sample code (Python): thread scheduling demo

```python
import threading, time

def worker(name):
    for i in range(3):
        print(name, i)
        time.sleep(0.01)

threads = [threading.Thread(target=worker, args=("A",)), threading.Thread(target=worker, args=("B",))]
[t.start() for t in threads]
[t.join() for t in threads]
```

---

## Day 4 — Interrupts

### Q1. What is an interrupt?

**Answer:** An interrupt is an asynchronous signal to CPU that immediate handling is needed.

### Q2. Why should ISR be short?

**Answer:** ISR runs in critical context; long ISR increases latency. Heavy work should be deferred.

### Sample pseudo-code

```text
ISR():
  acknowledge_interrupt()
  queue_deferred_work()
  return
```

---

## Day 5 — Debugging Framework

### Q1. How do you debug an intermittent failure?

**Answer:** Define symptom → reproduce conditions → collect logs/metrics → isolate variable changes → test hypotheses → verify fix → add regression guard.

### Q2. What makes a good repro?

**Answer:** Deterministic steps, environment details, expected/actual behavior, frequency data.

### Sample code (Python): timestamped logging

```python
from datetime import datetime

def log(msg):
    print(f"[{datetime.now().isoformat(timespec='seconds')}] {msg}")

log("start repro")
```

---

## Day 6 — Log Triage

### Q1. How do you quickly triage huge logs?

**Answer:** Filter by error patterns, rank frequency, build timeline around first failure.

### Q2. Why track `AE_*`?

**Answer:** `AE_*` codes are strong ACPI failure signals for quick classification and regression comparison.

### Sample code (Python): count AE codes

```python
import re
from collections import Counter
text = open("iasl-compile.log", encoding="utf-8", errors="replace").read()
codes = Counter(re.findall(r"\bAE_[A-Z0-9_]+\b", text))
print(codes.most_common())
```

---

## Day 7 — Cross-layer Reasoning

### Q1. Give a cross-layer bug example.

**Answer:** Bad `_CRS` in ACPI table (firmware) causes resource conflict (kernel/driver), resulting in device missing in user app.

### Q2. How do you prove cross-layer root cause?

**Answer:** Show consistent evidence chain: firmware table field → kernel log/resource assignment → driver failure → app symptom.

---

## Day 8 — ACPI Essentials

### Q1. Difference between `DSDT`, `SSDT`, `FADT`?

**Answer:** `DSDT` is main AML table, `SSDT` adds modular AML fragments, `FADT` contains fixed ACPI platform metadata.

### Q2. What do `_STA` and `_CRS` do?

**Answer:** `_STA` reports device presence/status; `_CRS` reports device resource requirements.

### Sample command set

```bash
acpixtract -a acpidump.out
iasl -d dsdt.dat ssdt*.dat
iasl -tc dsdt.dsl ssdt*.dsl
```

---

## Day 9 — Driver Lifecycle

### Q1. What are probe/suspend/resume responsibilities?

**Answer:** Probe initializes device; suspend saves/parks state; resume restores and re-enables operation.

### Q2. What are IRQ/MMIO/IO?

**Answer:** IRQ is interrupt line, MMIO is memory-mapped registers, IO is legacy port-mapped registers.

### Sample pseudo-code

```text
probe(): map MMIO, request IRQ, init hw
suspend(): disable IRQ, save state, low power
resume(): restore state, enable IRQ
```

---

## Day 10 — Performance Debugging

### Q1. How do you find bottlenecks?

**Answer:** Measure first (latency, CPU, IO, lock time), identify top contributors, optimize one hotspot at a time.

### Q2. Why avoid guessing fixes?

**Answer:** Guessing causes regressions and wasted time; data-driven changes are reliable.

### Sample code (Python): lightweight timing

```python
import time
start = time.perf_counter()
# workload
end = time.perf_counter()
print(f"elapsed_ms={(end-start)*1000:.3f}")
```

---

## Day 11 — System Design (Validation Pipeline)

### Q1. Design a simple ACPI validation pipeline.

**Answer:** Ingest dump → extract/disassemble/compile → parse findings → summarize JSON/Markdown → compare to baseline.

### Q2. What failure handling is needed?

**Answer:** Early input validation, command exit-code checks, partial artifact preservation, clear error messages.

### Sample pseudo-flow

```text
import-dump -> acpixtract -> iasl -d -> iasl -tc -> summarize -> compare
```

---

## Day 12 — Behavioral (STAR)

### Q1. Tell me about a difficult bug you solved.

**Answer template:** Situation, Task, Action (instrument + isolate + test), Result (fix + prevention).

### Q2. Tell me about conflict across teams.

**Answer template:** Clarified interface contract, aligned evidence, assigned owners, delivered phased fix.

---

## Day 13 — Full Mock (Coding + Systems)

### Q1. Coding: Two Sum

**Answer:** Hash map complement lookup in O(n).

### Q2. Systems: Resume fails 1/20 boots. How debug?

**Answer:** Repro matrix, pass/fail log diff, isolate layer, hypothesis test, mitigation + permanent fix + regression gate.

### Sample code (Two Sum)

```python
def two_sum(nums, target):
    seen = {}
    for i, x in enumerate(nums):
        y = target - x
        if y in seen:
            return [seen[y], i]
        seen[x] = i
    return []
```

---

## Day 14 — Final Rehearsal Questions

### Q1. 60-second intro (what to say)

**Answer:** Role fit, systems debugging strengths, cross-layer mindset, impact examples.

### Q2. Why this role?

**Answer:** Preference for low-level correctness + high product impact; strong fit in Python tooling and OS/debugging fundamentals.

### Sample checklist

```text
[ ] 60s intro
[ ] 5 OS answers
[ ] 3 debugging stories
[ ] 3 role-fit points
```

---

## Bonus: Quick Commands to Practice Daily

```bash
python3 ./scripts/acpi_toolkit.py --help
python3 -m unittest discover -s tests -v
```

If you have a real dump:

```bash
python3 ./scripts/acpi_toolkit.py import-dump --acpidump /real/path/acpidump.out
python3 ./scripts/acpi_toolkit.py summarize --run logs/run-import-YYYYMMDD-HHMMSS
```
