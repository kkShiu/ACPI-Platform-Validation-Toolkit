# ACPI Platform Validation Toolkit

This project is now a Python 3, macOS-friendly toolkit for offline ACPI analysis.

It does not dump live ACPI tables from macOS. Instead, it imports an existing `acpidump.out` collected elsewhere, runs ACPICA tooling locally, and generates summaries that are easy to review and compare.

## What this project does

- Imports a previously captured `acpidump.out`
- Extracts ACPI tables with `acpixtract`
- Disassembles AML with `iasl -d`
- Runs a compile-quality check with `iasl -tc`
- Generates Markdown and JSON summaries
- Compares two runs for regression tracking

## What you need on macOS

- `python3`
- `acpixtract`
- `iasl`

Install ACPICA tools with Homebrew:

```bash
brew install acpica
```

Verify:

```bash
which python3 acpixtract iasl
```

## What you need from the target platform

Bring one or both of these artifacts into this repo:

- `acpidump.out` (required)
- runtime ACPI log such as `dmesg | grep -i acpi` (optional)

## Main Python tool

- [scripts/acpi_toolkit.py](scripts/acpi_toolkit.py)

Commands:

- `import-dump`
- `summarize`
- `compare`

## Full Command Reference

### Show help

```bash
python3 ./scripts/acpi_toolkit.py --help
python3 ./scripts/acpi_toolkit.py import-dump --help
python3 ./scripts/acpi_toolkit.py summarize --help
python3 ./scripts/acpi_toolkit.py compare --help
```

### Import and analyze (required first step)

```bash
python3 ./scripts/acpi_toolkit.py import-dump \
  --acpidump /path/to/acpidump.out
```

With optional runtime log:

```bash
python3 ./scripts/acpi_toolkit.py import-dump \
  --acpidump /path/to/acpidump.out \
  --runtime-log /path/to/acpi-runtime.log
```

With custom logs root and run name:

```bash
python3 ./scripts/acpi_toolkit.py import-dump \
  --acpidump /path/to/acpidump.out \
  --logs-root logs \
  --run-name run-import-mytest
```

### Rebuild summary for an existing run

```bash
python3 ./scripts/acpi_toolkit.py summarize \
  --run logs/run-import-YYYYMMDD-HHMMSS
```

With explicit output files:

```bash
python3 ./scripts/acpi_toolkit.py summarize \
  --run logs/run-import-YYYYMMDD-HHMMSS \
  --output logs/run-import-YYYYMMDD-HHMMSS/acpi-summary.md \
  --json logs/run-import-YYYYMMDD-HHMMSS/acpi-summary.json
```

### Compare two runs

```bash
python3 ./scripts/acpi_toolkit.py compare \
  --base logs/run-import-old \
  --new logs/run-import-new
```

Save comparison report:

```bash
python3 ./scripts/acpi_toolkit.py compare \
  --base logs/run-import-old \
  --new logs/run-import-new \
  --output report/acpi-run-comparison.md
```

### Useful helper commands

Newest run folder:

```bash
ls -td logs/run-import-* | head -1
```

Print newest summary:

```bash
RUN=$(ls -td logs/run-import-* | head -1)
cat "$RUN/acpi-summary.md"
```

Run tests:

```bash
python3 -m unittest discover -s tests -v
```

## Quick Start on macOS

### 1) Import an existing dump

```bash
cd /Users/jimmyshiu/Desktop/acpi-platform-validation-toolkit
python3 ./scripts/acpi_toolkit.py import-dump \
  --acpidump /path/to/acpidump.out
```

Optional runtime log:

```bash
python3 ./scripts/acpi_toolkit.py import-dump \
  --acpidump /path/to/acpidump.out \
  --runtime-log /path/to/acpi-runtime.log
```

This creates a new folder under `logs/` with:

- `acpidump.out`
- `*.dat`
- `*.dsl`
- `acpixtract.log`
- `iasl-disassemble.log`
- `iasl-compile.log`
- `acpi-summary.md`
- `acpi-summary.json`

### 2) Re-summarize an existing run

```bash
python3 ./scripts/acpi_toolkit.py summarize \
  --run logs/run-import-YYYYMMDD-HHMMSS
```

### 3) Compare two runs

```bash
python3 ./scripts/acpi_toolkit.py compare \
  --base logs/run-import-old \
  --new logs/run-import-new \
  --output report/acpi-run-comparison.md
```

## Workflow

### Step 1: Record run context

Use [docs/pre-flight-checklist.md](docs/pre-flight-checklist.md) and duplicate it per import if needed.

Example:

- `docs/pre-flight-checklist-2026-04-08.md`

### Step 2: Import the artifact

Run `import-dump` with the path to `acpidump.out`.

### Step 3: Review key outputs

Look at:

- `iasl-compile.log`
- `acpi-summary.md`
- `acpi-summary.json`
- optional `acpi-runtime.log`

### Step 4: Fill the report

Use [report/acpi-validation-template.md](report/acpi-validation-template.md).

## Flow Figures

### System / ACPI lifecycle

```text
Power On / Reset
  |
  v
+------------------------------+
|  SEC/PEI/DXE (UEFI phases)   |
|  - DRAM/CPU/chipset init     |
|  - Discover devices          |
+---------------+--------------+
           |
           v
+------------------------------+
| ACPI table build in firmware |
| RSDP -> XSDT/RSDT            |
| FADT, DSDT, SSDT, MADT, ...  |
| AML methods (_STA/_CRS/_PSx) |
+---------------+--------------+
           |
           v
+------------------------------+
| Bootloader hands off to OS   |
| OS finds RSDP and maps tables|
+---------------+--------------+
           |
           v
+------------------------------+
| Kernel ACPI core init        |
| - Parse namespace            |
| - Build ACPI device tree     |
| - Register EC/GPE/SCI paths  |
+---------------+--------------+
           |
           +----------------------------+
           |                            |
           v                            v
+------------------------------+   +------------------------------+
| Driver enumeration path      |   | Power management path        |
| _STA/_HID/_CID/_CRS evaluate |   | S0ix/S3/S4 transitions       |
| IRQ/MMIO/DMA resources bind  |   | _PTS/_GTS/_WAK/_PSx methods  |
+---------------+--------------+   +---------------+--------------+
           |                                  |
           +--------------------+-------------+
                         |
                         v
                 +--------------------------+
                 | Runtime events           |
                 | - Hotplug (dock/PCIe)    |
                 | - Thermal/fan changes    |
                 | - Battery/AC adapter     |
                 | - Wake source handling   |
                 +------------+-------------+
                          |
                          v
                 +--------------------------+
                 | User-visible symptoms    |
                 | Missing device, suspend  |
                 | fail, wake fail, timeout |
                 +------------+-------------+
                          |
                          v
                 +--------------------------+
                 | Validation loop          |
                 | acpidump/iasl logs +     |
                 | runtime logs correlation |
                 +--------------------------+
```

Lifecycle checkpoints (what to validate at each phase):

1. **Firmware table construction**

- Tables exist and are internally consistent (`RSDP`, `XSDT`, `FADT`, `DSDT`, required `SSDT*`).
- No severe `iasl` compile errors for extracted AML.

2. **OS handoff and namespace parse**

- OS can parse AML namespace without fatal `AE_*` failures.
- Device objects are present with expected `_HID/_CID/_UID` identity.

3. **Enumeration and resource assignment**

- `_CRS` resources are valid (IRQ/MMIO/IO ranges not conflicting).
- Device status (`_STA`) aligns with expected platform SKU configuration.

4. **Power/sleep/wake methods**

- Sleep entry/exit methods (`_PTS`, `_GTS`, `_WAK`) complete without runtime ACPI errors.
- Resume latency and wake source behavior are within target expectations.

5. **Runtime event handling**

- Hotplug/thermal/battery events trigger expected AML paths.
- No repeated GPE/SCI storms or persistent `AE_*` bursts in runtime logs.

Interview framing tip:

- If asked where ACPI bugs usually happen, answer by phase:
  - **Build-time** (bad table content),
  - **Parse-time** (namespace/method resolution),
  - **Runtime** (sleep/wake/hotplug event handling).
- Then explain which artifact proves each phase (`acpidump.out`, `iasl-compile.log`, runtime log).

### Toolkit analysis pipeline

```text
acpidump.out
  |
  v
acpixtract -a
  |
  v
*.dat (AML binaries)
  |
  v
iasl -d
  |
  v
*.dsl (readable source)
  |
  v
iasl -tc
  |
  v
iasl-compile.log + AE_* patterns
  |
  v
acpi-summary.md / acpi-summary.json
```

## Crash Course for the local commands

### `acpixtract -a acpidump.out`

- `acpixtract`: extracts individual ACPI tables from the dump
- `-a`: extract all available tables

If it fails:

- wrong path to `acpidump.out`
- invalid or truncated dump file
- ACPICA tools not installed

### `iasl -d ...`

- `iasl`: ACPI compiler/disassembler
- `-d`: disassemble binary AML into readable DSL

If it fails:

- `.dat` files were not extracted
- more SSDTs must be included together

### `iasl -tc ...`

- `-t`: create AML table output
- `-c`: compile for validation

Interpretation:

- `Error` = must-fix issue
- `Warning` = important review item
- `Remark` = lower-priority cleanup

## Common failure patterns

- `AE_NOT_FOUND`: unresolved namespace reference
- `AE_ALREADY_EXISTS`: duplicate namespace object
- `AE_AML_OPERAND_TYPE`: invalid AML type usage
- missing `*.dsl`: disassembly did not complete correctly

## Recommended outputs per run

- imported dump folder in `logs/`
- summary markdown in `logs/.../acpi-summary.md`
- summary json in `logs/.../acpi-summary.json`
- final report in [report/acpi-validation-template.md](report/acpi-validation-template.md)

## Interview Playbook: Bottleneck and Optimization Answers

Use this structure when asked: "Where is the bottleneck?" and "How would you optimize?"

### Quick terms (must know)

- **SLO (Service Level Objective)**: target reliability/performance goal.
  - Example: p95 latency < 200 ms, availability 99.9%, error rate < 0.1%.
- **SLI (Service Level Indicator)**: measured metric used to evaluate SLO.
  - Example: request latency, success rate, queue lag.
- **SLA (Service Level Agreement)**: external contract commitment (often with penalties).
- **p50 / p95 / p99 latency**:
  - `p50`: median latency (50% requests are faster).
  - `p95`: tail latency where 95% requests are faster.
  - `p99`: deeper tail latency where 99% requests are faster.

### Interview learning flow (beginner -> advanced)

1. **Layer map first**

- Hardware → Firmware/ACPI → Kernel/Driver → User-space symptoms.

2. **Core OS fundamentals**

- Virtual memory, scheduling, interrupts, resource contention.

3. **Debugging methodology**

- Symptom → repro → instrumentation → isolate variable → fix → regression guard.

4. **Metrics and SLO thinking**

- Always discuss p50/p95/p99, throughput, error rate, queue lag.

5. **Optimization strategy**

- Choose optimization by bottleneck type (CPU/I/O/lock/dependency).

6. **Communication quality**

- State assumptions, tradeoffs, validation and rollback plan.

Suggested practice order for each answer:

- Clarify requirement/SLO
- Locate bottleneck with evidence
- Propose smallest high-impact optimization
- Explain tradeoff
- Define validation metrics

### 1) Answer structure (high scoring)

1. **Define objective/SLO first**
   - Example: p95 latency < 200 ms, error rate < 0.1%, queue lag < 5 s.
2. **State bottleneck hypothesis**
   - Example: CPU saturation in parser workers causing queue growth.
3. **Show evidence you would collect**
   - Latency breakdown, CPU/memory, disk/network, queue depth, retry rate.
4. **Propose optimization with tradeoff**
   - Example: batching + async workers; tradeoff is higher per-event tail risk.
5. **Validation and rollback plan**
   - Compare p50/p95/p99 before/after, canary rollout, fallback path.

### 2) Bottleneck identification checklist

- **CPU-bound**: sustained high CPU, run queue growth, low I/O wait.
- **I/O-bound**: high disk wait, fsync stalls, network RTT spikes.
- **Lock/contention-bound**: high blocked time, lock wait hotspots.
- **Queue/backpressure-bound**: input rate > processing rate, lag increases.
- **Dependency-bound**: downstream latency/errors dominate end-to-end time.

### 3) Optimization playbook by bottleneck type

- **CPU-bound**
  - Improve algorithmic complexity.
  - Add parallel workers (within data consistency limits).
  - Reduce parsing/conversion overhead; avoid repeated serialization.

- **I/O-bound**
  - Batch writes and use async I/O.
  - Reuse connections; tune pool size.
  - Compress payloads when network is dominant.

- **Lock/contention-bound**
  - Reduce critical section scope.
  - Use sharded locks or lock-free queue where safe.
  - Separate hot path from non-critical bookkeeping.

- **Queue/dependency-bound**
  - Increase consumer concurrency.
  - Apply rate limiting and backpressure.
  - Add circuit breaker and retry with jitter.

### 4) Technical metrics to mention in interview

- Throughput (events/s, req/s)
- Latency (p50, p95, p99)
- Error and retry rate
- Queue depth / consumer lag
- CPU utilization and run queue length
- Disk/network utilization

### 5) ACPI-specific examples (role-aligned)

- If `iasl-compile.log` is large and slow to triage:
  - Parse once into structured counters (`Errors`, `Warnings`, `Remarks`, `AE_*`).
  - Cache summary artifacts (`acpi-summary.json`) for fast compare.

- If intermittent ACPI runtime failures appear:
  - Correlate failure windows by timestamp.
  - Cluster by `AE_*` code frequency.
  - Compare failing vs passing runs to identify newly appeared codes.

### 6) Minimal code snippets for interview discussion

High-resolution timing:

```python
import time
start = time.perf_counter()
# workload
elapsed_ms = (time.perf_counter() - start) * 1000
print(f"elapsed_ms={elapsed_ms:.3f}")
```

AE code clustering:

```python
import re
from collections import Counter

codes = Counter(re.findall(r"\bAE_[A-Z0-9_]+\b", text))
print(codes.most_common(10))
```

### 7) One strong sample answer (verbatim style)

"I start by defining the SLO and building a latency budget per stage. Then I identify the dominant cost using p95/p99 breakdown, queue lag, and dependency timing. If the bottleneck is CPU in parsing, I move to batched processing and async workers, and validate with canary rollout. I compare throughput, p95 latency, retry rate, and error budget before full rollout, with a rollback switch if regression appears."

---

## Bottleneck Deep Dive: Sample Code by Type

Every production flow can break at five layers. Below is a concrete example for each layer showing **the bug**, **what symptom it produces**, and **the fix**.

---

### CPU-bound — O(n²) duplicate scan

**Symptom**: CPU pegged at 100%, latency grows as `n` grows, I/O and network idle.

```python
# ── BAD: O(n²) — nested scan for duplicates ──────────────────────────────────
def find_duplicates_slow(items: list) -> list:
    dupes = []
    for i, a in enumerate(items):
        for j, b in enumerate(items):          # inner loop = n × n comparisons
            if i != j and a == b and a not in dupes:
                dupes.append(a)
    return dupes
# n=10_000 → 100_000_000 comparisons → visibly hangs
```

```python
# ── GOOD: O(n) — hash-count in one pass ──────────────────────────────────────
from collections import Counter

def find_duplicates_fast(items: list) -> list:
    counts = Counter(items)                    # single pass, O(n)
    return [item for item, cnt in counts.items() if cnt > 1]
# n=10_000 → 10_000 ops → instant
```

**Interview talking point**: always state algorithmic complexity before proposing a fix.
Profile first with `cProfile` or `time.perf_counter()` to confirm CPU is the dominant cost.

```python
import time, cProfile

cProfile.run("find_duplicates_slow(list(range(5000)) * 2)", sort="cumulative")

start = time.perf_counter()
find_duplicates_fast(list(range(5000)) * 2)
print(f"fast path: {(time.perf_counter()-start)*1000:.2f} ms")
```

---

### I/O-bound — fsync stall per record

**Symptom**: disk write throughput << hardware capability, high `iowait`, CPU idle.

```python
# ── BAD: fsync every single record → disk stall per iteration ────────────────
import os

def write_records_slow(records: list[str], path: str) -> None:
    with open(path, "a") as f:
        for record in records:
            f.write(record + "\n")
            f.flush()
            os.fsync(f.fileno())   # ← kernel flushes disk buffer EACH TIME
                                   #   100 records = 100 stalls (~5 ms each on HDD)
```

```python
# ── GOOD: buffer all writes, single flush + fsync ────────────────────────────
import os

def write_records_fast(records: list[str], path: str) -> None:
    with open(path, "a") as f:
        f.writelines(record + "\n" for record in records)  # userspace buffer
        f.flush()          # one kernel syscall
        os.fsync(f.fileno())  # one disk stall for the entire batch
```

**Async variant** (when caller is already async):

```python
import asyncio, aiofiles   # pip install aiofiles

async def write_records_async(records: list[str], path: str) -> None:
    async with aiofiles.open(path, "a") as f:
        await f.writelines(record + "\n" for record in records)
    # no explicit fsync — let OS flush; use only when durability guarantee not needed
```

**Interview talking point**: distinguish `flush()` (moves from Python buffer to kernel) vs `fsync()` (moves from kernel to disk). Only `fsync()` is durable. Batch + single `fsync` is the standard high-throughput pattern.

#### `flush()`, `fileno()`, `fsync()` quick explanation

Write path model:

- `f.write(...)`: Python userspace buffer (RAM)
- `f.flush()`: userspace buffer -> kernel page cache (RAM)
- `os.fsync(f.fileno())`: kernel page cache -> physical storage

Why `fileno()`?

- `f` is a Python file object.
- `f.fileno()` returns the OS-level file descriptor integer (for example `3`).
- `os.fsync()` needs that integer because the kernel syscall interface is `fsync(int fd)`.

Why fsync stalls happen:

- `fsync()` is synchronous and blocks the caller until storage confirms persistence.
- Calling it per record turns one batch into many disk waits.
- Example: if one `fsync` is about `5 ms` on HDD, then `1000` calls can cost about `5000 ms` total wait.

Practical rules:

- Need durability (DB commit, critical checkpoint): use `flush() + fsync()` at controlled boundaries.
- Need throughput (logs/telemetry): batch writes, avoid per-record `fsync()`, and rely on periodic flush/close.

---

### Lock contention — coarse global mutex

**Symptom**: high blocked/wait time, throughput does not scale with thread count, profiler shows lock hotspot.

```python
# ── BAD: one lock for entire cache → serialises every thread ─────────────────
import threading

_lock  = threading.Lock()
_cache: dict = {}

def cache_get(key: str):
    with _lock:               # ALL threads queue here on every read
        return _cache.get(key)

def cache_put(key: str, value) -> None:
    with _lock:               # ALL threads queue here on every write
        _cache[key] = value
```

```python
# ── GOOD: sharded locks — 16× less contention ────────────────────────────────
import threading

_SHARD_COUNT = 16
_shards: list[tuple[dict, threading.Lock]] = [
    ({}, threading.Lock()) for _ in range(_SHARD_COUNT)
]

def _shard_index(key: str) -> int:
    return hash(key) % _SHARD_COUNT

def cache_get(key: str):
    cache, lock = _shards[_shard_index(key)]
    with lock:                # only 1/16 of threads contend here
        return cache.get(key)

def cache_put(key: str, value) -> None:
    cache, lock = _shards[_shard_index(key)]
    with lock:
        cache[key] = value
```

**Lock-free upgrade** for read-heavy workloads (copy-on-write):

```python
import threading
from typing import Any

class COWCache:
    """Copy-on-write cache: reads never block, writes snapshot the dict."""
    def __init__(self):
        self._data: dict = {}
        self._write_lock = threading.Lock()

    def get(self, key: str) -> Any:
        return self._data.get(key)          # no lock — reads see atomic reference

    def put(self, key: str, value: Any) -> None:
        with self._write_lock:
            new_data = {**self._data, key: value}   # snapshot
            self._data = new_data                    # atomic reference swap
```

**Interview talking point**: always reduce lock scope to the minimum. Measure `threading.Lock` contention with `py-spy` or Java's JFR equivalent. For ACPI toolkit, a sharded map is used when caching per-table summaries in a multi-threaded validator.

---

### Queue / backpressure — unbounded producer

**Symptom**: memory grows unbounded, eventual OOM kill, consumer lag reported but queue never blocks producer.

```python
# ── BAD: unbounded queue — producer faster than consumer → OOM ───────────────
import queue, threading, time

event_queue: queue.Queue = queue.Queue()   # ← no maxsize, grows forever

def producer():
    while True:
        event_queue.put({"data": "x" * 1024})   # never blocks, 1 KB per event
        time.sleep(0.001)                        # 1000 events/s

def consumer():
    while True:
        item = event_queue.get()
        time.sleep(0.005)                        # 200 events/s — 5× slower
        event_queue.task_done()
# after 60 s: ~48 000 items × 1 KB = ~48 MB in queue, growing forever
```

```python
# ── GOOD: bounded queue + backpressure ───────────────────────────────────────
import queue, threading, time

MAX_QUEUE = 500
event_queue: queue.Queue = queue.Queue(maxsize=MAX_QUEUE)  # ← hard cap

def producer_safe():
    while True:
        try:
            event_queue.put(
                {"data": "x" * 1024},
                block=True,
                timeout=2.0      # backpressure: producer BLOCKS when queue is full
            )
        except queue.Full:
            log_metric("producer.blocked")    # observable signal
        time.sleep(0.001)

def consumer_safe():
    while True:
        item = event_queue.get(block=True)
        process(item)
        event_queue.task_done()
```

**Dead-letter / overflow pattern** (when dropping is safer than blocking):

```python
def producer_drop(event_queue: queue.Queue, event):
    try:
        event_queue.put_nowait(event)
    except queue.Full:
        dead_letter_store(event)   # write to disk / DLQ instead of blocking
        log_metric("producer.dropped")
```

**Interview talking point**: always set `maxsize`. The observable signal is queue depth. A queue that never reports `Full` is either perfectly balanced (unlikely) or unbounded (dangerous). Mention `maxsize` + dead-letter queue as the standard resilient pattern.

---

### Dependency-bound — sequential downstream calls

**Symptom**: end-to-end latency = sum of all downstream latencies; downstream timeouts cause full pipeline stall.

```python
# ── BAD: sequential calls — latency stacks ───────────────────────────────────
import requests

def get_dashboard(user_id: str) -> dict:
    profile  = requests.get(f"http://profile-svc/user/{user_id}",  timeout=1).json()  # 80 ms
    orders   = requests.get(f"http://order-svc/user/{user_id}",   timeout=1).json()  # 120 ms
    payments = requests.get(f"http://payment-svc/user/{user_id}", timeout=1).json()  # 100 ms
    return {**profile, "orders": orders, "payments": payments}
# total: 80 + 120 + 100 = 300 ms minimum, +any retry
```

```python
# ── GOOD: parallel fan-out ────────────────────────────────────────────────────
import requests
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturesTimeout

def get_dashboard_fast(user_id: str) -> dict:
    with ThreadPoolExecutor(max_workers=3) as ex:
        f_profile  = ex.submit(requests.get, f"http://profile-svc/user/{user_id}",  timeout=0.2)
        f_orders   = ex.submit(requests.get, f"http://order-svc/user/{user_id}",    timeout=0.2)
        f_payments = ex.submit(requests.get, f"http://payment-svc/user/{user_id}",  timeout=0.2)

        try:
            profile  = f_profile.result(timeout=0.25).json()
            orders   = f_orders.result(timeout=0.25).json()
            payments = f_payments.result(timeout=0.25).json()
        except FuturesTimeout:
            raise RuntimeError("downstream timeout")   # fail fast, don't hang

    return {**profile, "orders": orders, "payments": payments}
# total: max(80, 120, 100) = 120 ms  ← 2.5× faster
```

**Circuit breaker** (prevent cascade failure):

```python
import time, threading

class CircuitBreaker:
    """
    States: CLOSED (normal) → OPEN (failing) → HALF-OPEN (probe) → CLOSED
    """
    def __init__(self, fail_threshold=5, reset_timeout=30):
        self.fail_count     = 0
        self.fail_threshold = fail_threshold
        self.reset_timeout  = reset_timeout
        self.state          = "CLOSED"
        self.opened_at: float | None = None
        self._lock = threading.Lock()

    def call(self, fn, *args, **kwargs):
        with self._lock:
            if self.state == "OPEN":
                if time.time() - self.opened_at > self.reset_timeout:
                    self.state = "HALF-OPEN"   # probe one request
                else:
                    raise RuntimeError("circuit OPEN — fast fail")

        try:
            result = fn(*args, **kwargs)
        except Exception as exc:
            with self._lock:
                self.fail_count += 1
                if self.fail_count >= self.fail_threshold:
                    self.state     = "OPEN"
                    self.opened_at = time.time()
            raise
        else:
            with self._lock:
                self.fail_count = 0
                self.state      = "CLOSED"
            return result

# Usage
breaker = CircuitBreaker(fail_threshold=5, reset_timeout=30)

def safe_call_profile(user_id: str):
    return breaker.call(requests.get, f"http://profile-svc/user/{user_id}", timeout=0.2)
```

**Interview talking point**: always combine parallel fan-out + per-call timeout + circuit breaker. Without timeout, one slow dependency stalls all threads. Without circuit breaker, all retry traffic amplifies a failing dependency.

---

### Summary table

| Layer          | Root cause                       | Symptom                              | Key fix                                                 |
| -------------- | -------------------------------- | ------------------------------------ | ------------------------------------------------------- |
| **CPU**        | O(n²) algorithm / redundant work | CPU 100%, latency scales with n      | Reduce complexity; use hash/sort instead of nested scan |
| **I/O**        | fsync or syscall per item        | High iowait, low throughput          | Batch + single flush/fsync; async I/O                   |
| **Lock**       | Global coarse mutex              | Threads blocked, no throughput scale | Shard locks; reduce critical section; copy-on-write     |
| **Queue**      | Unbounded producer               | OOM, consumer lag grows              | Set maxsize; block producer; dead-letter overflow       |
| **Dependency** | Sequential downstream calls      | Latency = sum of all calls           | Parallel fan-out; per-call timeout; circuit breaker     |
