# 14-Day Interview Preparation Plan (System Software Application Engineer)

## Target Focus

- Python coding
- Linux/OS basics: virtual memory, scheduling, interrupts
- Debugging methodology: intermittent failures, logs, root cause
- Cross-layer reasoning: firmware → kernel/driver → user space

## Daily Time Split (Recommended: 3 hours)

- 60 min: OS/fundamentals
- 60 min: debugging/case practice
- 45 min: coding practice
- 15 min: verbal explanation practice

---

## Day 1

- Virtual memory basics: VA/PA, page table, page fault
- Python: 2 easy array/hash problems
- 10-minute verbal summary practice

## Day 2

- TLB, locality, swap, `mmap` concept
- Build a Python script to parse logs for keyword/`AE_*` counts
- Mock answer: "How page fault works"

## Day 3

- Scheduling basics: run queue, timeslice, context switch
- Priority inversion and mitigation ideas
- Python medium problem (heap or interval)

## Day 4

- Interrupt flow: IRQ, ISR, deferred work
- Interrupt storm symptoms and triage approach
- Mock answer: "How to debug random latency spike"

## Day 5

- Debugging framework: symptom → repro → hypothesis → experiment
- Build an incident response template in notes
- 1 timed coding medium

## Day 6

- Log-based triage practice (sample logs)
- Extract top errors and timeline evidence
- Mock case: intermittent resume failure

## Day 7

- Cross-layer map: firmware → kernel → driver → app
- 2 case studies:
  - device not enumerated
  - sleep/wake failure
- 30-minute review and recap

## Day 8

- ACPI basics: `DSDT` / `SSDT` / `FADT`, `_STA`, `_CRS`, `_HID`
- Common `AE_*` failures and first-fix directions
- Python medium (graph/DFS)

## Day 9

- Driver lifecycle: probe/init/suspend/resume/remove
- Resource concepts: IRQ/MMIO/IO
- Mock debug round #1 (45 minutes)

## Day 10

- Performance debugging: isolate bottlenecks
- Measurement-first debugging approach
- Python medium (binary search variant)

## Day 11

- System design lite: validation pipeline / log analyzer
- Explain tradeoffs and failure handling
- Mock debug round #2

## Day 12

- Behavioral prep (STAR): failure, conflict, ownership, speed
- Write 6 stories, each under 2 minutes
- Mock manager-style round

## Day 13

- Full technical mock (coding + systems)
- Identify weak areas
- Targeted review and fixes

## Day 14

- Final rehearsal:
  - 60-second self intro
  - 5 core OS answers
  - 3 debugging stories
  - 3 "why this role/company" points
- Light review only; prioritize sleep

---

## Daily Completion Checklist

- [ ] Fundamentals studied
- [ ] 1 debugging scenario practiced
- [ ] Coding practice completed
- [ ] Verbal explanation recorded/practiced
- [ ] Notes updated with mistakes and takeaways

## Weekly Success Criteria

### End of Week 1 (Day 1-7)

- Can explain virtual memory, scheduling, interrupts clearly
- Can run a structured intermittent-failure triage flow
- Can solve medium Python problems with reasonable speed

### End of Week 2 (Day 8-14)

- Can reason across firmware/kernel/user-space layers
- Can answer ACPI and systems-debugging questions crisply
- Can complete a full mock interview confidently
