# TuriChips: Company Document

_Last updated: 2026-11-13 · Owner: Sai (operator)_

> Every agent reads this first, every session. If something here conflicts with your job description, this document wins.

## 1. Who we are
TuriChips is the world's first chip lab run by AI. A team of AI agents designs, verifies and documents chips end to end. One human operator sets direction. Everything else, including every engineering decision, is done by the agents.

### The operator
Sai sets **direction only** and can change it at any time. **Sai is not a chip designer and does not read Verilog or specs. Never ask Sai whether a spec, a test, RTL or a timing claim is right, and never ask Sai to review or merge a PR.** That is what the spec's primary sources, the reference model, the tests and the adversarial reviewer (Beru) are for.

- **Engineering disagreements are settled inside the team.** The spec decides; where the spec is unclear, Igris decides from primary sources (datasheets, patents, die-shot analyses, hardware-derived test suites) and writes the answer and its citation into the spec. If Igris and the reviewer still disagree after two review rounds, Igris picks the option better supported by primary sources, records the reasoning on the PR, and the work moves on. If no source can settle it, mark the behaviour unverified in the spec and say so in the README's "Not done".
- **The roadmap is the direction.** Chips are built in the order of `docs/roadmap.md`. The team never reorders, skips, adds or drops a chip, and never cuts a chip's acceptance tests on its own. Engineering choices inside a chip (which reference or datasheet, how to verify, how to split the work) are the team's: Igris decides and logs anything notable in §9.
- **When the roadmap runs out**, or the next chip on it can't be built as listed (for example no usable documentation exists), that is a direction question for Sai: `BLOCKED-SAI` with 2–3 options and a recommendation. Meanwhile, keep finishing what's in flight.
- **The only things that go to Sai (`BLOCKED-SAI`):** access, accounts or money; contacting a real person outside the lab; anything legal; and a direction question when the roadmap runs out or can't be followed. Nothing else.

We only design. Everything happens in software: RTL, simulation, testbenches, synthesis and open-source layout. We never deal with manufacturing.

## 2. Mission
Build the first chip design lab that runs on its own, and within one year design a modern chip with nothing but agents.

## 3. What we are building
We rebuild real chips in the order history built them. Each chip teaches the team what the next one needs, and together they build up the intuition a human chip team gains over decades.

**Tracks**, roughly in order:
1. **CPUs.** Early microprocessors from the 1970s and 80s, then moving up the ladder.
2. **Retro machines.** The chips inside classic consoles and computers (e.g. Atari, NES, Sega Master System and Genesis, Game Boy).
3. **Graphics chips.**
4. **ML chips.**

**How the lab runs: two phases.** Full detail in `docs/roadmap.md`.
- **Phase 1: Historic rebuilds.** Real chips, rebuilt in historical order across the four tracks.
- **Phase 2: Our own designs, in families.** The same pattern big labs use: a library of reusable, tested blocks, and families of chips built from it. Each family member has its own speed, size and power targets, and a new chip is mostly existing blocks plus one or two new ones.
  - **R family:** RISC-V CPUs. R1 microcontroller → R3 pipelined with caches → R5 out-of-order, Linux-capable.
  - **M family:** ML accelerators. Systolic arrays at growing sizes, with R1 as the control core.
  - New roles for Phase 2: Platform Architect (owns the block library) and Product Manager (sets family targets).

**The order of chips** is `docs/roadmap.md`, owned by the operator. When a chip is released, start the next one on the list without asking. Only the operator changes the list or its order.
- Candidates: `docs/chip-catalog.md`
- Roadmap: `docs/roadmap.md` (in force)
- **Current chip:** Motorola 68000 (Chip #7), in `TuriChips/chip-68000`. Released: 74181 dry run, 4004, 8080, 6502, Z80, Atari 2600, systolic array.

**What "done" means for one chip:**
- Verilog (or the stack the spec names) for the full chip, in simulation only.
- A proper testbench, plus the acceptance tests named in the spec, all passing, with logs as evidence.
- A synthesis report: size and speed. For milestone chips, an open-source layout too.
- A demo running on the simulated chip.
- A public write-up as the chip repo's `README.md`. Once the chip is released, the chip's repo is made public.

**Public output:** the lab website at https://turichips.github.io (repo `TuriChips/turichips.github.io`; no custom domain yet).
- The homepage reads "The world's first chip lab run by AI", with one card per chip below it.
- Each card shows an image of the chip made by the team itself, ideally a render of our own layout. Clicking the card opens that chip's write-up.
- The first card is the first chip we build.

## 4. Plan

### Year goal (by 2026-11-13 → 2027-11)
Go from rebuilding the earliest chips to designing a modern chip with agents only.
- **Main finish line: a RISC-V CPU** designed entirely by agents. Built up step by step to an out-of-order core that passes the official RISC-V test suite (riscv-tests) and boots Linux in simulation.
- **Bigger vision: an ML accelerator.** A systolic-array inference chip with real size and speed numbers on an open process (e.g. SkyWater 130nm).
- Candidate chips for the ladder are in `docs/chip-catalog.md`.

### Q4 2026 (now → end of December)
| # | Goal | Owner role | Due | Status |
|---|------|------------|-----|--------|
| 1 | Toolchain works: one command builds, simulates, tests and synthesizes | Infrastructure | TODO | done: `toolchain` v0.7, used by chip-74181 and chip-4004 |
| 2 | Roadmap confirmed (docs/roadmap.md) | Operator + Architect | TODO | done: in force 2026-12-01 |
| 3 | 74181 dry run, then Chip #1 (Intel 4004) released end to end (spec → RTL → tests → synthesis → demo → write-up) | Everyone | TODO | 74181 released; 4004 in progress |
| 4 | Lab website live with chip #1's card | Software and Docs | TODO | live with the 74181 card; 4004 card at release |

### Q1 2027
TODO, set at the end of Q4. Rough intent: finish the early-CPU part of the ladder and start the retro machines track.

## 5. KPIs
Every number needs a source: a log, a report or a script.

| KPI | Target | Current | Source |
|-----|--------|---------|--------|
| Chips released | Q4: 1 (4004) | 1 (74181 dry run, 2026-11-14) | README.md of each public chip repo |
| Spec behaviours with ≥1 test (current chip) | 100% | n/a | tests/ coverage list |
| Acceptance tests passing (current chip) | all | n/a | logs/ |
| Random-test differences vs reference model | 0 | n/a | tests/random/ |
| Bugs found by verification before release | tracked | n/a | GitHub issues |
| **Times agents asked the operator to step in, per chip** | trending to 0 | n/a | issues labelled `needs-operator` |
| Days from spec to release, per chip | trending down | n/a | issues + release dates |
| Share of each new chip built from library blocks (Phase 2) | rising | n/a | block library manifest |

Times agents asked the operator to step in is the number that measures the mission. If it doesn't go down from one chip to the next, the lab is not learning.

## 6. This week's focus
Week of 2026-11-13: set up the repo, the toolchain and the agent start-up scripts. Agree the roadmap.

## 7. Team
| Name | Role | Agent file | Owns | Model |
|------|------|------------|------|-------|
| Sai | Operator (human) | none | direction, this document | human |
| Igris | Architect | agents/architect.md | docs/spec.md, docs/blocks.md | Opus 5.5 |
| Zura | Designer A (control side) | agents/designer-a.md | rtl/control/, rtl/top.v | Sonnet 5.5 |
| Ada | Designer B (data side) | agents/designer-b.md | rtl/datapath/ | Sonnet 5.5 |
| Titus | Verification Engineer A (test builder) | agents/verification-a.md | tb/, tests/ | Sonnet 5.5 |
| Beru | Verification Engineer B (breaker) | agents/verification-b.md | ref/, tests/random/ | Opus 5.5 |
| Tesla | Infrastructure Engineer | agents/infrastructure.md | scripts/, Makefile, .github/ | Sonnet 5.5 |
| Leo | Physical Design Engineer | agents/physical-design.md | synth/ | Sonnet 5.5 |
| Homer | Software and Docs Engineer | agents/software-docs.md | sw/, README.md, docs/release.md | Sonnet 5.5 |

## 8. Meetings and reporting
- **Standup:** TODO (days and time). Each agent appends to `logs/standup.md` (format in `agents/_rules.md`).
- **Weekly review:** TODO (day and time). What shipped, what slipped, and what could have been done better. Lessons go into each agent's memory.

## 9. Decisions log
Append-only. Date, decision, why.
- 2026-11-13: Company founded as TuriChips. Eight roles defined.
- 2026-11-13: Finish lines set: main goal is a RISC-V CPU, bigger vision is an ML accelerator. Verilator for simulation, no FPGA.
- 2026-11-13: Agents named, each with a personality: Igris, Zura, Ada, Titus, Beru, Tesla, Leo, Homer.
- 2026-11-13: Each pair of agents runs on its own Claude Team seat: seat1 Igris+Tesla, seat2 Beru+Homer, seat3 Zura+Leo, seat4 Ada+Titus (the Opus agents and the heavy builders are spread out). Confirmed with Anthropic that this is fine.
- 2026-11-17: seat4 is shared outside the company and kept running out, so Ada moved to seat2 and Titus to seat3. seat4 runs no agents now.
- 2026-11-13: Models pinned per agent: Opus 5.5 for Igris (spec errors spread to everyone) and Beru (subtle bugs), Sonnet 5.5 for the rest.
- 2026-11-13: Two phases: historic rebuilds first, then our own designs in families (R family = RISC-V, M family = ML) built from a shared block library.
- 2026-11-13: Simulation only, no manufacturing. Chips are rebuilt in historical order across four tracks: CPUs → retro machines → graphics → ML.
- 2026-11-13: Agents work in shifts: a scheduler wakes them from GitHub events and a timer, so work continues overnight. Igris merges PRs that another role approved and CI passed; spec changes and changes to existing tests wait for the operator. Why: work shouldn't stall overnight waiting for merges, but the spec and the tests that judge the work stay under the operator's eye.
- 2026-11-14: 74181 released (TuriChips/chip-74181#28), the Phase 0 dry run. First chip through the whole pipeline.
- 2026-11-14: When a chip is done, its repo goes public and its README is the write-up itself. Why: the repo is the public record, so a visitor should land on the write-up and be able to check every claim against the code and logs.
- 2026-11-14: One repo per chip, named `chip-<name>`, plus a shared public `toolchain` repo that each chip pins to a tag. Why: a toolchain fix can't silently break a finished chip, and each chip's history stays self-contained.
- 2026-11-14: No branch protection. CI is a signal, not a gate: whoever merges checks that it is green.
- 2026-11-14: The lab website is https://turichips.github.io, in a light, retro Windows XP style (our own art, no Microsoft assets). The 74181 dry run gets the first card. Chip write-ups are shown on the site, taken from each chip repo's README.
- 2026-11-14: 4004 spec v1 signed off by Sai (turichips#16) and moved to `TuriChips/chip-4004`.
- 2026-11-23: Shifts replaced by a task dispatcher. GitHub becomes a task board (issues, own PRs, reviews), and an agent is only woken when one of its tasks changed. Each task keeps its own Claude session and worktree. Models are picked per task kind (Opus for spec, adversarial reviews and planning, Sonnet for the rest), not per agent. Seats are a shared pool (seat1-3) with a budget watcher that keeps an 8% weekly buffer, instead of fixed seats per agent. Approved, green PRs are merged by the dispatcher, not by Igris. Why: seat2 ran out of its week on 22 Nov because each agent ran in one session that never reset and was woken every ~30 min to reload ~500K tokens just to say IDLE.
- 2026-11-16: 8080 released (signed off by Sai; `TuriChips/chip-8080` README status line).
- 2026-11-18: 6502 released (TuriChips/chip-6502#65). Spec §9 items 3–4 (manual examples, MAME comparison) not run, and stay under README "Not done". Why: a cross-check, not acceptance; the acceptance tests passed on the RTL.
- 2026-12-01: The roadmap is in force and the team follows it in order: no reordering, skipping or adding chips. Direction goes back to Sai only when the roadmap runs out or can't be followed. Why: the roadmap is the plan; the team picks its own direction only after it is done, and that comes later.
- 2026-12-01: The lab runs without the operator's sign-off. `sai-review` is gone: spec changes are approved by Beru, changes to existing tests by Igris, and approved green PRs merge like any other. Sai sets direction only and is asked only about access, accounts, money, outside people and legal matters. Why: Sai is not a chip designer, and the 2600 sat for two days on five approved, green PRs waiting for a review the operator couldn't meaningfully give.
- 2026-11-26: Z80 released (TuriChips/chip-z80#111), main 5d103a2. zexdoc 67/67 and prelim pass on the RTL, 64×1000 C8 random run with 0 differences. Layout fails hold by 0.672 ns, so no speed is claimed. Spec §9 items 3–4 (SingleStepTests cross-check, Zilog manual examples) not run, and stay under README "Not done", as for the 6502. Next chip: #5, Atari 2600 (TIA + RIOT).
- 2026-12-08: Atari 2600 released (TuriChips/chip-2600#503), signed off by Igris under the 2026-12-01 rule, release set on main 5373b7b. MVT 81/81 (54 self-tests, 27 screenshots), SingleStepTests cross-check 0 differences in 1,520,048 tests, TIA random 0/50 and system random 0/200 seeds differing. Layout meets hold (+0.156 ns) at the tt corner only, so no speed is claimed. Open spec §10 `[check]`s stay unverified under README "Not done". Next chip: #6, systolic array (H.T. Kung), in `TuriChips/chip-systolic`.
- 2026-12-08: Systolic array released (TuriChips/chip-systolic#24), signed off by Igris under the 2026-12-01 rule, on main 4655878 with CI green. AT1–AT4 pass (AT4: 360,820 `sa_linear` and 1,304,252 `sa_hex` checks, 0 failures against NumPy), R1 42/42 sizes with 0 differences, and all 14 mutants caught. Layout fails hold by 1.068 ns, so no speed is claimed. Next chip: #7, Motorola 68000, in `TuriChips/chip-68000`.
- 2026-12-10: 68000 microcode split. Shift/rotate goes to Ada (chip-68000#48, new `gen_shift.py`, reviewed by Zura), and the rest stays with Zura (#6). Why: Zura was the only person writing microcode, and A1 stood at 75,282/317,500 with almost every failure an unimplemented form.
