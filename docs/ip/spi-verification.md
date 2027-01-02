# SPI Verification and Evidence Ledger

This ledger accompanies [spi.md](spi.md), targeting TINY/IHP130 and the
approved `SPI-P0..P5` roadmap dated 2026-10-04. It records required evidence,
not existing hardware capability. At freeze, SPI RTL, DMA V2.2, native routing,
HAL/display software and physical qualification are not delivered. Historical
Tiny, SPI-SD, XPI, DMA and PIO evidence does not automatically cover this IP.

## SPI-P4 human acceptance (2026-10-28)

The maintainer explicitly confirmed human acceptance of SPI-P4 (sub-stages A
and B, SPI-V21/V22) in the development session. The accepted checkpoint is
`31e386143fa3bc95bbf2a69f1fb4748db0ed0b2c` on `dev`, including the live
SPI/DMA admission repair, the sub-stage B implementation and the evidence
documentation. All seven CI workflows for that commit completed successfully
(quality 40621707384, development-environment 40621707312, smoke 40621707417,
gf180 40621707326, sky130 40621707335, ics55 40621707415, ihp130 40621707485).

Sub-stage A remains as recorded below. Sub-stage B passed the full A+B
workload on both profiles with Verilator (94425948 cycles) and Icarus QUICK-A
(53810943 cycles), zero forbidden markers and independent checker
problems=[]: 76800 pixels/153600 bytes, SD 150 chunks/300 blocks with
readback FNV 0xc198adc5, and the exact 143-pixel legal abort (A abort 544).
The live-admission repair changes no register ABI or Mini behavior; SPI-V12
dynamic admission and Mini formal prove/cover pass. V22 measurements record
PSRAM versus SRAM sourcing (3434872 vs 7394659 frame cycles, utilization
715485/332347 ppm, measured SCK 12000000 Hz) as measurements only.

The independent review findings are closed: exact 544/143-pixel abort
enforcement with wrong-prefix rejection, and new panel-oracle negative
fixtures on both simulators. Full host Pytest: 2124 passed, 1 skipped. P3
acceptance passes on both profiles (1050629 cycles). ICS55 standalone SPI
block synthesis passes (7439 cells). The rejected 14:51 run remains rejected.

Remaining gaps are unchanged: Icarus full-A geometry is covered only by
Verilator; no dedicated legacy-LCD/LVGL executable gate exists;
check-rtl-lint remains blocked by the absent ICS55 Tiny warning baseline
(actual lint passes, no baseline edited); IHP130 block synthesis, netlist
simulation, STA and physical/Pad/board/silicon qualification remain deferred
to SPI-P5 and the final complete-product campaign. Generated records keep
phase_accepted=false; human acceptance is recorded here.

## SPI-P1 review-closure checkpoint (2026-10-19)

The approved eight-file repair closes two missing verification obligations
(independent SCK timing and complete-core FIFO stall/resume) and strengthens
tool-component provenance. It does not modify production RTL, profiles,
register ABI, product integration or dependency versions. The existing
implementation remains based on `dev@e62ccdad87e1fd412eff70cc2527ad3090f16a55`.
See the [runbook](spi-p1.md) for the exact workload and checker contracts.

The new campaign completed successfully. Matching evidence roots are:

- `build/ics55-tiny-2026-10-19-07-00-bbe722dc382e/meta/spi-p1/`.
- `build/ihp130-tiny-2026-10-19-07-00-439583e27401/meta/spi-p1/`.

Tool-input schema2 rejects older incomplete inventories rather than filling
them retrospectively. The fresh formal campaign retains depth192 BMC and
the complete-window cover witness; unchanged proof depth does not cover the
new large FIFO-pressure workloads, which are checked by RTL/netlist fixtures.
Original evidence below remains historical, including the old full-Pytest
count. No human SPI-P1 acceptance, P2 implementation or product qualification
is implied. Final combined-regression/physical obligations remain open.

| Review-closure gate | Result / evidence boundary |
| --- | --- |
| Independent checker | Both simulators pass 28 synthetic traces: 17 legal cases and 11 exactly classified waveform/payload violations |
| Complete-core behavior | Both simulators pass all five fixtures; each core run retains 305 original segments plus 48 pressure completions, 16 pressure aborts and 112 phase-offset aborts |
| Mapped behavior | Both PDK netlists pass 48 original pin cases plus the same 48 pressure completions, 16 pressure aborts and 112 phase-offset aborts |
| Inventory/parity negatives | 44 pure tests pass; the focused run also includes both checker fixtures (46 passed, 8 deselected) |
| Formal, fresh execution | Phase/register induction pass; depth192 BMC passes in 769.397 s; cover passes in 193.824 s with 195 witness steps; no historical proof reuse |
| Quality / regression definitions | Ruff, formatting, owned RTL style/readiness and whitespace pass; TINY/ICS55 and TINY/IHP130 PR/nightly dry-runs pass |
| Full Pytest, one execution | 2085 passed, 1 skipped in 4980.22 s; the optional PDF retrieval test still lacks `pypdf` |
| Final integrity audit | All stage records match current implementation hashes and schema2 tool inventories; exactly the approved eight paths differ from the repair-start snapshot |

Each RTL/netlist pressure campaign records 80 observed waits, with stable
CPOL/CS/edge counts and advancing stall counters. The standalone core runtime
is 0.996 s in Verilator and 18.812 s in Icarus (excluding compilation). These
host runtimes are not hardware performance measurements.

Fresh mapping remains 7431 cells / Liberty area 19240.76 for ICS55 and 7949 /
126612.7254 for IHP130, with two 256-bit payload FIFOs and zero block SRAM
macros. Both STA executions report internal setup/hold WNS/TNS 0.00 and retain
319 missing input delays, 41 missing output delays and 42 unconstrained
endpoints. These are the same observational timing limitations, not closure.

Exact commands, stdout/result JSON, before/after source maps, JUnit and
`final-audit.json` are in the new ICS55 root's `validation/`. All test-run
source snapshots were stable; only this ledger and the runbook were updated
after full Pytest to record final results. Producer records are immutable.
The repair-start source map is retained under
`build/ics55-tiny-2026-10-19-06-48-bbe722dc382e/meta/spi-p1/validation/start-source.json`.

No firmware build was repeated: firmware inputs, product profiles and
interfaces are unchanged, and their original 23:25 results remain historical
compatibility evidence. Full product regressions, long firmware Icarus,
commercial/physical/Pad/board/silicon qualification remain unrun/deferred as
previously authorized. No warning baseline, metric policy, MISRA deviation,
dependency version, Git index or branch was changed. Independent read-only
review and explicit human acceptance remain required; readiness is still
`prototype` and all phase-acceptance flags remain false.

## SPI-P2 implementation checkpoint (2026-10-19)

The current `dev` commits implement the first shared-DMA V2.2 boundary:
five-bit request constants, TCD bit25 decode, parameterized IP version and
32-bit support/request status, plus the standalone SPI credit pacing block.
Committed Tiny and Mini instances retain V2.0/default-disabled SPI support;
this is deliberate compatibility evidence, not integrated SPI capability.

Focused P2 checks pass: DMA register/native tests, the SPI-P1 standalone
fixtures and six P2 checks covering request encoding, five-bit channel state,
default-disable policy, stream-status disable policy and credit admission/
commit/retirement. Descriptor
fetch/parse cancellation is guarded in the source and covered by the current
DMA abort assertions; descriptor-specific dynamic coverage remains unrun. Real SPI request ports,
source-origin transport through Tiny bridges, firmware discovery and product
routing remain later integration work. `phase_accepted` stays false and no
later phase is authorized.

Current focused evidence: 53 SPI/DMA/parity checks, DMA register/native tests,
SPI-P1 pure checks, P2 pacing lint and RTL fixtures, DMA formal prove/BMC/cover
and host C all pass. A prior pre-cancellation-fix full Pytest campaign passed
2089 tests with one optional PDF retrieval skip (`pypdf` unavailable); the full
campaign is intentionally unrun again after the latest shared-DMA source edits.
Publication programming validation now deliberately publishes only executable
DMA requests 0..15; SPI16/17 remain future V2.2 ABI constants and are not
treated as current product routes. The prior full-suite test log and JUnit are under
`build/ics55-tiny-2026-10-19-23-20-5f3eb7711d42/meta/spi-p2/validation-final/`.
The latest source-bound P2 lint/RTL records are under
`build/ics55-tiny-2026-10-20-22-23-5f3eb7711d42/meta/spi-p2/`; the compatibility
Tiny lint is under
`build/ihp130-tiny-2026-10-20-09-20-b00f46e87763/lint/verilator/`, and the
post-edit Mini DMA formal record is under
`build/ihp130-2026-10-20-09-13-c30fb9412aa3/formal/dma/`.

The latest Mini DMA formal prove/cover build is under
`build/ihp130-2026-10-20-22-44-c30fb9412aa3/formal/dma/`; the extended prove
command passed with the current stream-status RTL and TCD cancellation
assertions. The standard 120-second wrapper timed out; the dedicated TCD
cancellation cover remains passing under the retained formal root.

P2 remains incomplete for phase acceptance: full V2.2 block synthesis/netlist/
STA, Tiny/Mini firmware integration, real source-origin CDC/fabric wiring,
SPI request allocation, the full post-fix Pytest campaign and product
regressions are unrun. Product instances
retain V2.0/default-disabled SPI.

## SPI-P4 sub-stage A checkpoint (2026-10-23)

The approved staged preflight (display-first, camera/PSRAM cases deferred to
sub-stage B pending R2-P8/R2-P9 acceptance) is implemented on the committed
SPI-P3 base. New content: the project-owned ST7789VI four-wire adapter
(`app/board/st7789vi.c`, pure pattern/window math in `st7789vi_math.c`), the
`TINY_SPI_P4_ACCEPTANCE` image (`app/apps/ci_smoke/tiny_spi_p4.c`), the
pin-independent panel oracle (`rtl/tiny/dv/tiny_st7789_panel.sv`), the
golden checker and focused contracts (`scripts/spi_p4.py`,
`tests/test_spi_p4.py`) and host tests (`test_st7789vi_patterns` in
`tests/c/test_runtime.c`). The [runbook](spi-p4.md) records the contract.

Three defects found by the bring-up and fixed with evidence: (1) the
committed integration wired the SPI `gpio_ready_i` to the GPIO APB bridge's
transaction-level ready, which drops on every GPIO access and faulted any
mid-session D/C change required by the frozen contract; it now uses
GPIO-clock/reset-level availability (`retrosoc_tiny.sv`). (2) The adapter
issued `END` after non-held segments, which only HELD permits. (3) HAL
lifecycle gaps: `rs_spi_acquire` now also waits `BUS_IDLE` before returning a
usable session, `rs_spi_recover` waits wire-state Disabled (RECOVER retains
the session), and `rs_spi_release` skips the DISABLE step when the session is
already Disabled. SPI-P3 acceptance remains passing after the HAL changes
(`SIM_TEST_PASS Tiny cycles=1037899`).

Sub-stage A acceptance, all with the independent panel oracle and golden
geometry/pixel/FNV-1a checks passing (`spi_p4.py check`, zero problems,
violations=0, 8/8 windows, 21 commands): Verilator passes on both profiles at
`SIM_TEST_PASS Tiny cycles=43019427`
(`build/ics55-tiny-2026-10-23-01-37-106e35060a8e/`,
`build/ihp130-tiny-2026-10-23-01-38-616e0604657d/`); Icarus behavioral passes
on both profiles with the QUICK delay/geometry variant at
`SIM_TEST_PASS Tiny cycles=2710932`
(`build/ics55-tiny-2026-10-23-01-34-106e35060a8e/`,
`build/ihp130-tiny-2026-10-23-01-39-616e0604657d/`). The image covers
discovery/configuration, panel init ordering (SLPOUT/DISPON checked),
full-screen color bars and gradient, odd rectangles, a rotation variant, an
abort/recover/release/reacquire case with a clean final window, and
cycle/payload measurements. Full Pytest: 2102 passed, 1 skipped (optional
`pypdf`), 0 failed in 4442.19 s.

Sub-stage B (V21/V22: PSRAM-source display, sequential capture/verify/SD,
SRAM-vs-PSRAM performance) is authorized by the R2-P8/R2-P9/P10 human
acceptance recorded on 2026-10-25 in
[tiny-soc-verification.md](tiny-soc-verification.md#tiny-r2-p8p9p10-human-acceptance-2026-10-25).
Its implementation and fresh evidence remain a separate work item; this note
does not relabel the accepted sub-stage A results as B coverage. Initial B
bring-up on `dev@76901df4` passed A, QVGA capture/readback and PSRAM display,
then failed the first SRAM chunk with result code 14 after 13054.528 s
(`build/ics55-tiny-2026-10-25-07-52-35b6184dae5c/`). A QUICK-A diagnostic
reproduced the failure after 5318.140 s
(`build/ics55-tiny-2026-10-25-11-43-35b6184dae5c/`): SPI fault 4, TX FIFO
level 8, and a write error at `0x1001d054`. The integrated DMA statically
enabled the SPI request-ready inputs and had no SPI-to-DMA backpressure path,
so fast SRAM jobs overflowed the frozen credit contract. This was a P2/P3
integration omission, not a firmware-data failure or an architecture
contradiction; no smaller-job workaround or verdict relaxation is accepted.

The repair exposes live TX/RX admission from `apb4_spi`, passes it through
`apb4_dma`, and uses it only for SPI request readiness. Admission requires the
corresponding enabled binding, FIFO data/capacity, and no pending credit or
response. `spi_start_pending_o` follows registered busy SPI jobs rather than
readiness-filtered arbiter candidates, preserving binding/drain coverage without
a combinational readiness loop. The DMA scheduler, bursts, credit reservation/
retirement, and register ABI are unchanged. Mini ties the new input to zero and
keeps SPI disabled; the SPI-enabled P9 fixture ties both bits to preserve its
prior standalone behavior.

The production-IP dynamic fixture proves TX-full and RX-empty stalls, delayed
R/B retirement, an in-flight B response across both abort commands, drain and
RECOVER, release/reacquire, clean TX pixels, and RX data/tail integrity on both
Verilator and Icarus. Each final focused stage passes 19 tests, including this
fixture and the panel-oracle cases
(`build/ics55-tiny-2026-10-25-20-05-35b6184dae5c/meta/spi-p4/`). Tiny lint has
no `UNOPTFLAT`; Mini lint and DMA prove/cover also pass, in 131.497 s and
67.543 s respectively (`build/ihp130-2026-10-25-14-51-f1560e642e06/`). Eleven
affected DMA/WS2812/P9 consumer tests and the RTL formatter/owned-style checks
also pass. The separate `check-rtl-lint` command still fails because the
committed ICS55 Tiny warning baseline is absent, not because of a
repair-specific diagnostic; no baseline was edited.

An intermediate full A+B run reached `SIM_TEST_PASS Tiny cycles=94360540` but
was correctly rejected by the independent checker
(`build/ics55-tiny-2026-10-25-14-51-35b6184dae5c/`): code 1 marked CS rising
with residual bits during the legal B partial-frame abort, and the 128-cycle
done delay ended before `SPI_P4_RESULT` could be transmitted. The frozen SPI-P1
contract explicitly includes a valid partial-frame abort. The panel model now
distinguishes that case from an invalid complete-window truncation, while
unexpected aborts and residual bits after a complete window remain rejected.
The new oracle fixture passes both simulators with two legal partial aborts and
one invalid residual-bit case. The P4 done limit is now 65536 cycles, allowing
the required UART result without changing TEST_STATUS ordering or checker
expectations.

Final ICS55 Verilator A+B evidence passes both required gates
(`build/ics55-tiny-2026-10-25-20-05-35b6184dae5c/`): `SIM_TEST_PASS Tiny
cycles=94425948`, no forbidden markers, and `spi_p4.py check` exits zero with an
empty problem list (`meta/spi-p4/check/record.json`). The panel reports 42
commands, 11 windows, FNV-1a `0x85007c9e`, and zero violations. SD save/readback
passes 150 chunks/300 blocks/153600 bytes with FNV `0xc198adc5`; the B abort
prefix is 143 pixels with `aborted=1`. `SPI_P4_RESULT` reports code 0 and the
simulator wall time is 17936.478 s.

V22 measurements at SCK 12000000 Hz are:

- PSRAM: 3434872 frame/CPU cycles, 572592 instructions, 143119666 ns,
  715485 ppm utilization, TX stalls 885796, longest TX wait 235, DMA stalls
  3264041, FIFO min/max/final 0/0/0, one chunk.
- SRAM: 7394659 frame/CPU cycles, 895851 instructions, 308110791 ns,
  332347 ppm utilization, TX stalls 380250, longest TX wait 0, DMA stalls
  2266350, FIFO min/max/final 2/8/0, 150 chunks.

Each display window has exactly 38400 central-DMA reads and writes and 153600 B
in each direction. Passive maximum read/write latency is 77/18 cycles for PSRAM
and 5/18 for SRAM. P9 accepted/delivered words are both 38400. Icarus, the full
simulator matrix, and physical qualification remain separate obligations;
SPI-P5 stays deferred and `phase_accepted` stays false.

## SPI-P4 sub-stage B matrix checkpoint (2026-10-26)

The matrix uses the dirty `dev@76901df4400b9a92918a8a8ed49cf849f751f423`
worktree containing the admission repair and the partial-abort/done-limit
corrections above. No commit, warning-baseline or verdict-rule change was made.
The 14:51 run remains rejected; its TEST_STATUS marker is not acceptance.

### Simulation commands and verdicts

ICS55 Verilator A+B:

```sh
make CONFIG=configs/ci/ics55-tiny.mk APP=ci_smoke TINY_SPI_P4_ACCEPTANCE=YES \
  BUILD_TIMESTAMP=2026-10-25-20-05 TINY_SIM_TIMEOUT=300000000 SOC_SIM_TIME=28800 \
  TINY_SIM_ARGS='+tiny_spi_p4 +tiny_psram +tiny_p9_camera +tiny_p9_half_ns=500 +tiny_p10_camera' \
  firmware sim > build/spi_p4_full_2005.log 2>&1
python3 scripts/spi_p4.py check \
  --variant-root build/ics55-tiny-2026-10-25-20-05-35b6184dae5c --pdk ICS55 \
  --log build/ics55-tiny-2026-10-25-20-05-35b6184dae5c/sim/verilator/sim.log
```

PASS: exit 0, no forbidden markers, 94425948 cycles, checker `problems=[]`, and
`phase_accepted=false`. The root is
`build/ics55-tiny-2026-10-25-20-05-35b6184dae5c/`; simulator wall time is
17936.478 s.

IHP130 Verilator A+B:

```sh
make CONFIG=configs/ci/ihp130-tiny.mk APP=ci_smoke TINY_SPI_P4_ACCEPTANCE=YES \
  BUILD_TIMESTAMP=2026-10-26-01-16 TINY_SIM_TIMEOUT=300000000 SOC_SIM_TIME=28800 \
  TINY_SIM_ARGS='+tiny_spi_p4 +tiny_psram +tiny_p9_camera +tiny_p9_half_ns=500 +tiny_p10_camera' \
  firmware sim > build/spi_p4_ihp130_verilator_0116.log 2>&1
python3 scripts/spi_p4.py check \
  --variant-root build/ihp130-tiny-2026-10-26-01-16-995377fb20d0 --pdk IHP130 \
  --log build/ihp130-tiny-2026-10-26-01-16-995377fb20d0/sim/verilator/sim.log
```

PASS: exit 0, no forbidden markers, 94425948 cycles, checker `problems=[]`, and
`phase_accepted=false`. The root is
`build/ihp130-tiny-2026-10-26-01-16-995377fb20d0/`; simulator wall time is
12303.707 s. Capture is 76800 pixels/153600 bytes/38400 words, SD is 150
chunks/300 blocks with readback=1, and the B abort prefix is 143 pixels, all
matching the ICS55 accepted run. Both logs carry the same V22 measurements
above.

The active ICS55 Icarus command is:

```sh
make CONFIG=configs/ci/ics55-tiny.mk APP=ci_smoke SIMU=IVERILOG \
  TINY_SPI_P4_ACCEPTANCE=YES BUILD_TIMESTAMP=2026-10-26-11-19 \
  TINY_SIM_TIMEOUT=300000000 SOC_SIM_TIME=288000 \
  TINY_SIM_ARGS='+tiny_spi_p4 +tiny_psram +tiny_p9_camera +tiny_p9_half_ns=500 +tiny_p10_camera +tiny_p9_progress' \
  firmware sim > build/spi_p4_ics55_iverilog_1119.log 2>&1
```

The active IHP130 Icarus replacement, explicitly authorized after its previous
attempt hit the outer timeout, is:

```sh
make CONFIG=configs/ci/ihp130-tiny.mk APP=ci_smoke SIMU=IVERILOG \
  TINY_SPI_P4_ACCEPTANCE=YES BUILD_TIMESTAMP=2026-10-26-15-20 \
  TINY_SIM_TIMEOUT=300000000 SOC_SIM_TIME=288000 \
  TINY_SIM_ARGS='+tiny_spi_p4 +tiny_psram +tiny_p9_camera +tiny_p9_half_ns=500 +tiny_p10_camera +tiny_p9_progress' \
  firmware sim > build/spi_p4_ihp130_iverilog_1520.log 2>&1
```

Both were launched with Bash background execution and `disable_timeout=true`;
their result commands invoke `vvp` directly with `+max_cycles=300000000`, not a
wall-timeout wrapper. Roots are
`build/ics55-tiny-2026-10-26-11-19-35b6184dae5c/` and
`build/ihp130-tiny-2026-10-26-15-20-995377fb20d0/`. Both have completed
naturally with `status=passed`, exit 0, `SIM_TEST_PASS Tiny cycles=53810943` and
zero forbidden markers. Wall times are 121321.334 s for ICS55 and 114295.959 s
for IHP130. Applying the accepted QUICK-A reduction (2710932 versus 43019427 A
cycles) to the 94425948-cycle full-A+B result gave a planning estimate of
54117453 cycles, not a measured verdict; the actual common Icarus cycle count is
53810943.

The ICS55 progress observer produced concrete log contamination, including
`sim.log` lines 639-645 (`SPI_P4_MEASURE`), the V22 records and the required
`SPI_P4_SD` record at lines 5433-5439. This is an observer/stream defect, not a
design-behavior verdict. The run finished naturally with zero forbidden markers,
panel `violations=0`, P9 38400/38400 words and raw full-size capture/SD values:
76800 pixels, 153600 bytes, 38400 words, 150 chunks/300 blocks, readback=1, FNV
`0xc198adc5`, a 143-pixel abort and result code 0. Those values occur in a mixed
progress/UART stream and are not intact line-oriented acceptance records.

The initial checker exited 1 with `ValueError` in `records()` while parsing the
split `SPI_P4_SD` record. Its traceback is retained at
`build/ics55-tiny-2026-10-26-11-19-35b6184dae5c/sim/iverilog/checker-stdout.log`.
The frozen contract constrains record content and independent oracle behavior,
not atomic stdout framing. The checker now consumes only complete, well-formed
`P9_TB_PROGRESS` records, including their newline, and preserves every other
character in order. Malformed progress is rejected before parsing, and malformed
SPI records produce checker problems rather than an uncaught exception. No raw
log text was edited or filtered, and every existing content/count/checksum check
remains active. Positive, corruption, malformed-observer and truncated-record
tests pass (13 P4 tests; 21 focused tests). Both full QUICK checkers exit 0 with
`problems=[]` and `status=passed`; records are under
`build/ics55-tiny-2026-10-26-11-19-35b6184dae5c/meta/spi-p4/check/record.json`
and `build/ihp130-tiny-2026-10-26-15-20-995377fb20d0/meta/spi-p4/check/record.json`.
IHP130 has the same observer interleaving and complete full-size B evidence.
Both legs are SIM PASS / CHECKER PASS; `phase_accepted` remains false. Future
progress-enabled acceptance should still prefer `+tiny_p9_monitor` with a
dedicated `+tiny_p9_monitor_log=` path to avoid the hazard at its source. The
executed checker commands are:

```sh
python3 scripts/spi_p4.py check \
  --variant-root build/ics55-tiny-2026-10-26-11-19-35b6184dae5c --pdk ICS55 \
  --quick --log build/ics55-tiny-2026-10-26-11-19-35b6184dae5c/sim/iverilog/sim.log
python3 scripts/spi_p4.py check \
  --variant-root build/ihp130-tiny-2026-10-26-15-20-995377fb20d0 --pdk IHP130 \
  --quick --log build/ihp130-tiny-2026-10-26-15-20-995377fb20d0/sim/iverilog/sim.log
```

The interrupted Icarus attempts are retained, not relabeled as hangs or failed
firmware:

| Profile / root | Result and boundary |
| --- | --- |
| ICS55 `build/ics55-tiny-2026-10-26-01-17-35b6184dae5c/` | `interrupted`, exit 130, 32376.440 s after the 32400 s outer launch/task timeout; empty buffered log, no hang proof |
| ICS55 `build/ics55-tiny-2026-10-26-10-19-35b6184dae5c/` | `interrupted`, exit 130, 3552.792 s; manually stopped to add progress visibility although healthy, an unnecessary interruption and not a design failure |
| IHP130 `build/ihp130-tiny-2026-10-26-04-43-995377fb20d0/` | `interrupted`, exit 130, 32378.289 s after the 32400 s outer launch/task timeout; empty buffered log, no hang proof; replaced by the authorized detached 15:20 run |

P3 compatibility was rerun with the standard 20000000-cycle budget:

```sh
make CONFIG=configs/ci/ics55-tiny.mk APP=ci_smoke TINY_SPI_P3_ACCEPTANCE=YES \
  BUILD_TIMESTAMP=2026-10-26-01-19 TINY_SIM_TIMEOUT=20000000 \
  firmware sim > build/spi_p4_p3_ics55_verilator_0119.log 2>&1
make CONFIG=configs/ci/ihp130-tiny.mk APP=ci_smoke TINY_SPI_P3_ACCEPTANCE=YES \
  BUILD_TIMESTAMP=2026-10-26-01-20 TINY_SIM_TIMEOUT=20000000 \
  firmware sim > build/spi_p4_p3_ihp130_verilator_0120.log 2>&1
```

Both PASS with `SIM_TEST_PASS Tiny cycles=1050629`, exit 0, and
`result-sim-check.json` passed with no rejected matches. Roots are
`build/ics55-tiny-2026-10-26-01-19-d1eafd9db70e/` and
`build/ihp130-tiny-2026-10-26-01-20-e29716f7754c/`. The measured increase from
the older 1037899-cycle reference is 12730 cycles; it is reported rather than
normalized away.

### Host, consumer and quality regressions

The full host suite was first run with `python3 -m pytest -q`: 2121 passed, 1
skipped in 4731.77 s (`build/spi_p4_full_host_pytest_recheck.log`). After the
lossless progress-reassembly repair, the complete suite was rerun: 2123 passed,
1 skipped in 5494.46 s
(`build/spi_p4_full_host_pytest_progress_reassembly.log`). After exact-abort and
panel-review closure, the final complete run reports 2124 passed, 1 skipped in
4771.54 s (`build/spi_p4_full_host_pytest_exact_abort.log`). The skip in each run
is the optional `pypdf` retrieval test. An earlier run had three failures caused
by the missing explicit block-top admission-output connection in
`tests/rtl/spi_test_body.svh`; that fixture repair preceded the passing rerun.
SPI-P1 recheck passed 52 tests in 59.65 s
(`build/spi_p1_recheck_0239.pytest.log`).

The final focused command and result are:

```sh
python3 -m pytest -q tests/test_spi_dma_admit.py tests/test_spi_p4.py \
  tests/test_spi_p3.py tests/test_spi_register_parity.py \
  --basetemp=build/spi-p4-exact-abort-focused
```

PASS: 22 tests in 42.81 s (`build/spi_p4_exact_abort_focused.pytest.log`). This
includes SPI-V12 admission/recovery, panel-oracle cases, positive/negative
progress reassembly, and exact abort-prefix coverage. The earlier 21-test result
is retained at `build/spi_p4_focused_progress_reassembly.pytest.log`, and the
20:05 focused-stage records remain under
`build/ics55-tiny-2026-10-25-20-05-35b6184dae5c/meta/spi-p4/`.

Affected-consumer commands and results:

```sh
python3 -m pytest -q tests/test_dma.py tests/test_ws2812.py \
  tests/test_tiny_r2_p9.py::test_p9_dvp_dma_drain \
  --basetemp=build/spi-dma-consumers-final
python3 -m pytest -q tests/test_xpi_io.py tests/test_dvp.py tests/test_gpio.py \
  tests/test_tiny_r2_p6.py::test_dma_sdk_request_matrix \
  tests/test_tiny_r2_p7.py::test_tiny_xpi_cdc_has_split_reset_endpoints \
  tests/test_tiny_r2_p8.py --basetemp=build/spi-p4-consumers-0121
```

The first passes 11 tests in 127.01 s
(`build/spi_dma_consumers_final.pytest.log`); the second passes 22 in 26.86 s
(`build/spi_p4_consumers_0121.pytest.log`). Mini lint and DMA formal prove/cover
also pass in 131.497 s and 67.543 s under
`build/ihp130-2026-10-25-14-51-f1560e642e06/`. No dedicated executable
legacy-LCD/LVGL acceptance gate was found, so that compatibility remains a
residual gap; the XPI/DVP/GPIO tests are not relabeled as an LVGL acceptance run.

Final source rechecks pass: `ruff check .`,
`make BUILD_TIMESTAMP=2026-10-26-15-12 sw-host-test sw-format-check sw-policy-check`,
`make BUILD_TIMESTAMP=2026-10-26-15-13 rtl-format-check rtl-style-check`, and
`git diff --check`. The post-reassembly Ruff, focused 21-test and full host
results are listed above. These are mechanical checks, not complete MISRA
certification; no new MISRA deviation was needed. `check-rtl-lint` still fails
only because
`quality/warnings/ics55-tiny/rtl-lint.json` is absent. Actual Tiny lint has no
`UNOPTFLAT`, and no baseline was created or edited.

### Standalone synthesis and remaining gates

The fast block-level smoke used:

```sh
make CONFIG=configs/ci/ics55-tiny.mk SOC=TINY PDK=ICS55 HAVE_SVA=YES \
  SIMU=VERILATOR SYNTH=YOSYS STA=OPENSTA JOBS=4 \
  BUILD_TIMESTAMP=2026-10-26-02-39 spi-p1-synth
```

PASS under `build/ics55-tiny-2026-10-26-02-39-6a9ffe98980c/meta/spi-p1/synth/`:
`status=passed`, `phase_accepted=false`, balanced mapping at 41667 ps, 7439
cells, Liberty area 19286.12, two 256-bit payload FIFOs and zero SRAM macros.
The same synthesis command with `BUILD_TIMESTAMP=2026-10-26-01-18` also passed
under `build/ics55-tiny-2026-10-26-01-18-6a9ffe98980c/meta/spi-p1/synth/`.
These are standalone ICS55 block-synthesis results only. IHP130 block synthesis,
netlist simulation and STA were not run in this campaign; full synthesis,
netlist/STA and physical qualification remain deferred to SPI-P5.

Both Icarus A+B legs pass simulation and the full checker after lossless
progress-interruption reassembly, completing the four-simulator A+B matrix.
Icarus uses QUICK only for A geometry/delays, never for the 153600-byte B
workload. The observer hazard and separate-stream preference remain documented.
The other remaining gaps are full-A Icarus geometry, dedicated legacy-LCD/LVGL
acceptance, complete physical/timing/vendor/board/silicon qualification and human
review. `phase_accepted` remains false.

### Independent review closure (2026-10-28)

The read-only finalize review found one P1 and one P3 in verification
collateral. The P1 checker accepted any nonempty aborted prefix. It now requires
exactly 544 pixels for A window 7 and 143 for B window 11; zero and every other
nonzero prefix are rejected with explicit actual/expected messages. The positive
B fixture uses 143 rather than 1024, and new negative cases cover 0, 1, 400 and
1024 on both abort windows plus a cleared abort flag. A synthetic accepted-log
variant with 1024 B pixels fails with `window 11: abort pixels 1024 != 143`
(`build/spi_p4_wrong_abort_prefix.check.log`). All four original accepted logs
pass again with exact-length enforcement active.

The P3 fixture now covers complete-window odd pixel-byte count (violation 4)
and non-pixel-mode residual bits at CS rise (violation 1). Both simulators pass
`SIM_TEST_PASS ST7789_ORACLE partial_abort=2 residual_rejected=2
odd_pixel_rejected=1`; the production panel model is unchanged. The focused
suite passes 22 tests in 42.81 s (`build/spi_p4_exact_abort_focused.pytest.log`).
These fixes close the review findings without a long simulation rerun or any
verdict relaxation. `phase_accepted` remains false.

## SPI-P3 implementation checkpoint (2026-10-21)

The current authorized worktree integrates SPI-P2 into Tiny with APB4
`0x1001D000..0x1001DFFF`, IRQ25, RCU target16, the four frozen Gen1 ALT
routes and the ICS55 default/Tiny-IHP130 compatibility profiles. Tiny fabric
source qualification is carried through AXI user metadata and APB CDC; CPU,
DMA and other-owner accesses remain distinguishable at the SPI aliases. Tiny
DMA enables V2.2 requests 16/17 and checks the exact fixed FIFO MMIO addresses.

The GPIO guard uses the existing USER_SELECT/handoff and ALT/electrical state,
with raw GPIO30 input for MISO. GPIO/SPI lifecycle idle vectors include the
latched SPI session, so RCU gate/reset/rate changes cannot strand accepted
SPI work. The bounded `rs_spi_*` HAL is added under the freestanding SDK and
the `TINY_SPI_P3_ACCEPTANCE` image covers discovery, ownership and RCU target
checks.

Focused P3 source checks and Tiny firmware/lint records are retained below
`build/<variant>/meta/spi-p3/`. Full Tiny/Icarus product regression, complete
DMA contention coverage, synthesis/netlist/STA and human phase acceptance
remain required. This checkpoint does not authorize SPI-P4 or SPI-P5.

SPI-P3 Tiny Verilator acceptance (2026-10-21, same worktree): both profiles
pass with the standard `TINY_SIM_TIMEOUT=20000000` budget. Commands:
`make CONFIG=configs/ci/ics55-tiny.mk APP=ci_smoke TINY_SPI_P3_ACCEPTANCE=YES firmware sim`
and `make CONFIG=configs/ci/ihp130-tiny.mk APP=ci_smoke TINY_SPI_P3_ACCEPTANCE=YES firmware sim`.
Each log reports `SIM_TEST_PASS Tiny cycles=1030643` with no forbidden marker;
`result-sim.json` and `result-sim-check.json` both report `passed`. Evidence
roots: `build/ics55-tiny-2026-10-21-16-15-a257f7b03bdb/` (ICS55) and
`build/ihp130-tiny-2026-10-21-16-15-76f15177ba7a/` (IHP130). The cycle count
is dominated by SAFE24 XPI boot copy (~1.015M cycles for the 7212-byte image);
the SPI APB/RCU/TEST_STATUS sequence completes in the final ~15.6k cycles. A
1,000,000-cycle budget times out inside the boot copy loop and is not a valid
acceptance budget for this image. The same change set moves the
`TINY_SPI_P3_ACCEPTANCE` ci_smoke guard to top level in `Makefile` so
`APP=bringup` builds are rejected at parse time. UART output remained
diagnostic only; `phase_accepted` stays false.

SPI-P3 phase-gate campaign (2026-10-21, same worktree), per gate:

| Gate | Result / evidence |
| --- | --- |
| Focused stages, both profiles | PASS: `spi-p3-lint/rtl/report` each report `passed` (13 focused tests per stage); records under `build/ics55-tiny-2026-10-21-16-31-a257f7b03bdb/meta/spi-p3/` and `build/ihp130-tiny-2026-10-21-16-31-76f15177ba7a/meta/spi-p3/` |
| Quality gates | PASS: `ruff check .`, `make sw-format-check sw-policy-check sw-host-test`, `git diff --check` |
| Regression dry-runs | PASS: `--suite pr --soc TINY --pdk IHP130` and `--suite nightly --soc TINY` |
| `make regress-pr` | FAIL (first failing step identified): the Mini IHP130 firmware step emits new self-owned C warnings from `crt/src/hal/spi.c:10` (the non-Tiny fallback `RS_SPI_REG` macro dereferences raw offsets, riscv32-gcc `-Warray-bounds=`); `scripts/regress.py:329` fails the suite by policy. Later matrix steps did not run. Awaiting an implementation fix; not a design-behavior defect |
| Icarus behavioral sims, both profiles | NOT_RUN (blocked, pre-existing): Icarus elaboration of committed `rtl/tiny/dv` observers/tb fails against the sv2v-lowered `converted_soc.v` (struct fields such as `s_req_q[].state`, `s_slow_q.owner`, `u_xpi.apb4.psel`); 29 errors on each profile (`build/ics55-tiny-2026-10-21-16-31-a257f7b03bdb/sim/iverilog/`, `build/ihp130-tiny-2026-10-21-16-36-76f15177ba7a/sim/iverilog/`). Last passing Icarus behavioral run predates the committed R2-P7..P10 observer changes (2026-10-13, `build/ihp130-tiny-2026-10-13-17-06-3f1b609b0b86/`); the sv2v lowering of the referenced structs is byte-identical with and without SPI-P3, so this is not caused by this worktree |
| Full Pytest | FAIL: 16 failed, 2080 passed, 1 skipped in 4035.41 s (`/tmp/pytest_full.log` capture; one execution). All 16 failures trace to this worktree's incomplete follow-through, none pre-existing: (a) `apb4_spi` gained `session_owned_o`/`lifecycle_idle_o` but `physical/smoke/syn/yosys/apb4_spi_block_top.sv` was not updated, breaking all five SPI-P1 standalone Verilator fixture compiles; (b) `rtl/tiny/integration/clock_reset_domains.json` reset `leaf_names` omits the `spi` leaf that `soc_topology.json` lists as an APB target; (c) committed contract tests still encode the pre-P3 state and were not updated to the frozen P3 allocation (IRQ25, RCU16, 29 fabric targets, SPI lifecycle leaf, 4-bit AXI origin): `test_tiny.py::test_tiny_sources_and_abi_are_independent`, `test_tiny_protocol_contracts[fabric-*]`, `test_tiny_r2_p2.py::test_reset_inventory...`, `test_tiny_r2_p5.py::test_concurrent_fabric`, `test_target_reset_isolation`, `test_tiny_r2_p6.py` IRQ/pin and reset-policy contracts; (d) `test_publication_tiny.py` source binding still expects `s_r_data[1]` for the read-terminal condition, legitimately shifted to `s_r_data[4]` by the 4-bit origin widening |

UART output remained diagnostic only; `phase_accepted` stays false. The
`regress-pr` C-warning failure must be fixed before SPI-P3 phase acceptance;
the Icarus observer/sv2v incompatibility belongs to the R2-P7..P10 DV owners
and is routed back as a separate pre-existing defect.

SPI-P3 repair campaign (2026-10-21/22, same worktree): the five routed fixes
are implemented. (1) `crt/src/hal/spi.c` now guards every register-touching
body behind `RS_SPI_TARGET_PRESENT` (Tiny + `RS_SOC_APB4_SPI_BASE`) and
returns `RS_ENOTSUP` otherwise; the absolute-offset fallback macro is removed,
so Mini and host builds emit no self-owned C warnings. (2)
`apb4_spi_block_top.sv` and `tests/rtl/spi_test_body.svh` connect the new
`session_owned_o`/`lifecycle_idle_o` pins, restoring the SPI-P1 standalone
fixtures. (3) `clock_reset_domains.json` lists the `spi` leaf and peripheral
crossing, and `scripts/check_clock_reset_domains.py` expects them. (4) The
fabric/reset testbenches use `USER_WIDTH(4)` interfaces and matching 40/7-bit
scoreboard registers, and the committed contract tests now encode the frozen
P3 allocation (IRQ25, RCU16, 23 reset leaves, SPI lifecycle leaf,
`32'h0003_39ff` request mask). (5) The Tiny publication source contract tracks
the 4-bit origin widening (`s_r_data[4]`, `s_rin_data[6:5]`), the renamed
`decode_target`-based fabric check, the DMA request mask validation and the
uart1 tie-off.

Post-repair gates: all 16 previously failing tests pass; full Pytest reports
2096 passed, 1 skipped (known optional `pypdf`), 0 failed in 4035.08 s;
`ruff check .`, `sw-format-check`, `sw-policy-check`, `sw-host-test` and
`git diff --check` pass; Mini (`configs/ci/ihp130.mk`) and both Tiny
acceptance firmware builds are free of self-owned C warnings; the focused
spi-p3 stages pass on both profiles; the Tiny Verilator acceptance passes
again on both profiles at `SIM_TEST_PASS Tiny cycles=1030643`
(`build/ics55-tiny-2026-10-21-21-12-a257f7b03bdb/`,
`build/ihp130-tiny-2026-10-21-21-12-76f15177ba7a/`). `make regress-pr` then
passed the Mini rtl-lint, firmware, Verilator, debug and Icarus assembly steps
but the Mini Yosys smoke synthesis hit the pre-existing 10800 s host timeout
(`build/ihp130-2026-10-21-21-12-c30fb9412aa3/syn/yosys/result-synth.json`,
continuous OPT-pass progress, identical 10800 s failures on 2026-09-23 and
2026-10-02 with older configurations). Per explicit user decision on
2026-10-22, the Mini Yosys smoke synthesis and its dependent Mini
netlist/STA steps are skipped for this campaign; the recorded Mini steps
(rtl-lint, ci_smoke/shell firmware, Verilator sim, debug-sim, Icarus
assembly) all passed post-repair.

Tiny PR matrix completion (2026-10-22, same worktree): `rtl-lint` and the
R2-P7 Verilator acceptance passed inside the suite
(`SIM_TEST_PASS Tiny cycles=3859487`,
`build/ihp130-tiny-2026-10-22-07-47-3f1b609b0b86/`); the R2-P7 Icarus
behavioral step aborted the suite at the pre-existing observer/sv2v
elaboration defect (29 errors, `build/ihp130-tiny-2026-10-22-07-47-aae2707c2aa5/sim/iverilog/`).
The remaining suite steps were then executed individually with
`BUILD_TIMESTAMP=2026-10-22-07-58` pinned to one variant root: Tiny Yosys
synthesis passed in 2066.0 s with the netlist retained, `netsim-boot` passed
with `SIM_TEST_PASS Tiny cycles=36069`, and OpenSTA completed with per-corner
reports retained (`build/ihp130-tiny-2026-10-22-07-58-8232fa11e7f3/`; timing
remains observational, e.g. timing_metrics `wns min -0.48`, no closure
claimed). `check-rtl-lint` reports failed because no
`quality/warnings/ihp130-tiny/` baseline exists (every signature reads as new);
this pre-dates SPI-P3 and is non-blocking inside the regression runner.
`check-warnings` passed and `check-metrics` ran in observe mode. The Icarus
behavioral defect remains routed to the R2 DV owners; `phase_accepted` stays
false.

Icarus defect resolution (2026-10-22, later commit): the routed dv observer
defect is fixed on top of this worktree with semantics preserved; the R2-P7
Icarus behavioral acceptance passes with `SIM_TEST_PASS Tiny cycles=3859487`
(`build/ihp130-tiny-2026-10-22-12-16-aae2707c2aa5/sim/iverilog/`), matching
the Verilator cycle count exactly. Details are recorded in
[tiny-soc-verification.md](tiny-soc-verification.md#tiny-icarus-behavioral-repair-2026-10-22).

SPI-P3 review-repair round (2026-10-22, same worktree): independent review of
the full worktree delta found three P1 defects, all fixed and re-verified.
(1) `dma_axi4_master` sampled the origin channel from the live arbiter during
the AW/W/AR address phase, after arbitration advanced, so final single-beat
and contended SPI alias bursts were mis-qualified; the origin channel is now
registered at the start handshake alongside addr/beats/fixed. The new focused
`tests/rtl/dma_origin_tb.sv` (via
`tests/test_dma.py::test_dma_origin_qualifier_stays_staged_per_burst`) checks
every AR/AW/W user field per beat for a nonzero channel under idle and
contended arbitration; it fails against a reverted live-origin variant
(ar=49/aw=47 mismatches) and passes on the fix. (2) RCU feedback bit 15 had
no driver; `retrosoc_tiny.sv` now ties off `s_actual_gate[15]`/
`s_reset_held[15]`/`s_reset_ready[15]`, and the generated bridges tie
non-SPI origin/channel constants, eliminating the entire UNDRIVEN lint class
(zero entries in the post-fix lint log). (3) The clock-switch quiescence slice
`.clients_idle_i` is widened to `s_periph_idle_ref[16:1]` so SPI sessions veto
rate changes as the phase contract claims. P2/P3 follow-ups fixed in the same
round: `tiny_r2_p5_fabric_formal.sv` widened to USER_WIDTH(4), five remaining
`dma_axi4_master` instantiations tie off the origin inputs, `rs_spi_acquire`
waits on GPIO_READY alone, host tests added for the SPI divider math and the
Tiny SPI DMA aperture checks, plus comment/dead-branch/magic-number/provenance
cleanups.

Post-repair evidence (2026-10-22): full Pytest 2097 passed, 1 skipped
(optional `pypdf`), 0 failed in 4080.06 s; both SPI-P3 Verilator acceptance
runs pass at `SIM_TEST_PASS Tiny cycles=1030088`
(`build/ics55-tiny-2026-10-22-10-27-a257f7b03bdb/`,
`build/ihp130-tiny-2026-10-22-10-27-76f15177ba7a/`); the R2-P7 Verilator
acceptance still passes at `cycles=3859487`
(`build/ihp130-tiny-2026-10-22-10-27-3f1b609b0b86/`); Mini DMA formal prove
and cover both PASS (`build/ihp130-2026-10-22-10-31-c30fb9412aa3/formal/dma/`);
Mini rtl-lint passes; Tiny Yosys synthesis, `netsim-boot`
(`SIM_TEST_PASS Tiny cycles=36069`) and OpenSTA all pass under
`build/ihp130-tiny-2026-10-22-10-31-8232fa11e7f3/`; `rtl-format-check`,
`ruff check .`, `sw-format-check`, `sw-policy-check`, `sw-host-test` and
`git diff --check` all pass. Remaining gaps are unchanged: the Mini smoke-synthesis host
timeout (skipped per user decision), the missing Tiny warning baseline
(non-blocking observation), human phase acceptance, and the deferred
SPI-P4/P5 obligations. The pre-existing Icarus observer/sv2v defect listed
above was subsequently fixed (see the resolution note in the Tiny PR matrix
paragraph and `tiny-soc-verification.md`); `phase_accepted` stays false.

## SPI-P1 implementation checkpoint (2026-10-18, historical)

The approved standalone implementation starts from clean
`dev@e62ccdad87e1fd412eff70cc2527ad3090f16a55`. The
[SPI-P1 runbook](spi-p1.md) records the implementation, interface contracts,
coverage and commands. Default ICS55/PLL-present and explicit IHP130/no-PLL
compatibility remain SAFE24. Production product filelists, GPIO/RCU/address
maps, DMA V2.2, HAL/application integration and dependency versions are unchanged.
The standalone register header is additive; DMA capability remains clear.

Standalone implementation validation completed on 2026-10-19; no SPI-P1 human
acceptance or later-phase approval is recorded. Tiny P10 remains pending
complete regression closure. Read the
dated implementation results separately from the original P0 freeze record.

Evidence roots for the original candidate were:

- `build/ics55-tiny-2026-10-18-23-58-bbe722dc382e/meta/spi-p1/`.
- `build/ihp130-tiny-2026-10-18-23-58-439583e27401/meta/spi-p1/`.

Earlier attempts remain retained. In particular, initial formal tool PASS
results before `sv2v -E Assert` had no active properties and are invalid as
qualification evidence. Later induction/BMC timeouts, AIG preparation errors,
statistics-parser failures and the Icarus fixture timeout remain attributed
to their original sources. The Icarus timeout was caused by sv2v's lowering
of an early task return into millions of empty loop iterations; moving the
exit condition into the loop preserves its bound and every test case.
The 23:25 cover reached all goals but timed out during optional VCD export;
it remains failed. The 23:53 campaign disables that export, retains compact
witnesses and validates their length. Its induction and depth192 BMC reuse
the successful 23:25 subtasks only after exact model/configuration, proof
input/tool, artifact-integrity and nonvacuity checks. Original producer
identities remain in the reuse records; no historical failure is relabeled.
The 23:53 cover passed with a 195-step witness. The final 23:58 cohort follows
the repository formatter's Makefile EOF convention; its source snapshot is
distinct, and its focused gates are retained separately.

### Completed standalone results (2026-10-19)

The frozen `docs/ip/spi.md` SHA-256 is
`2c6b5c40d88973e34eb5e291c5cee40fa0128f7cc860727283e5b9c5ca32706c`.
The implementation remains an uncommitted worktree delta on the revision
above; each stage retains its actual source map, source archive, external
input hashes and commands. `report/record.json` combines checked stage records
without accepting the phase. `validation/final-audit.json` independently checks
current-source identity, retained artifact hashes, markers and result files.

| Check | Result and boundary |
| --- | --- |
| Verilator and Icarus | All four standalone fixtures pass on each simulator; 305 core segments per simulator, including 48 exhaustive mode/width/order/direction cases, DIV65535 and 256 deterministic random segments |
| Formal | Phase and register induction pass; depth192 session-core BMC passes (original producer 773.96 s); final cover passes with a 195-step witness and active-property checks; compositional scope only |
| ABI/tool negative tests | 29 pass, including all 101 handwritten SVH/C constants and rejection of stale/failed/vacuous proof reuse |
| Quality | Formatting, owned RTL style/readiness, C policy/host tests, Ruff, standalone C header compilation and whitespace checks pass |
| Full Pytest | 2068 passed, 1 skipped in 4860.55 s; optional PDF retrieval test lacks `pypdf`; no dependency was installed or changed |
| Compatibility firmware | TINY/ICS55, TINY/IHP130 and MINI/IHP130 compile successfully in the retained 23:25 campaign; no product SPI or firmware-simulation claim |
| Regression definitions | PR/nightly dry-runs pass for TINY/ICS55, TINY/IHP130 and MINI/IHP130; these are not executed full regressions |

| Block backend | ICS55 | IHP130 |
| --- | --- | --- |
| Balanced mapped cells | 7431 | 7949 |
| Liberty area | 19240.76 | 126612.7254 |
| FIFO payload / block SRAM macros | 2 x 256 bits / 0 | 2 x 256 bits / 0 |
| Standard-cell netlist fixture | PASS | PASS |
| Internal PCLK setup/hold WNS and TNS | all 0.00 | all 0.00 |

Area is the selected library's synthesis statistic, not placed area or a
cross-PDK density claim. PCLK is 41.666666667 ns; synthesis uses rounded
41667 ps. STA uses one slow library per PDK and no external delay model:
each report has 319 inputs missing input delay, 41 outputs missing output
delay and 42 unconstrained endpoints. There is no blanket reset/MISO exception.
This does not qualify serial I/O, reset recovery/removal, board timing, all PVT
corners, higher SYS/PCLK operation or a complete Tiny netlist.

Raw warnings remain retained: ABC reports combinational-network mapping in
both PDKs and six multi-output library cells in ICS55; formal lowering reports
FIFO memory expansion. Make records host/filesystem clock skew. Owned lint
passes with only the explicitly scoped managed-Common suppressions. No warning
baseline was regenerated, no metric was promoted, and no whole-product
warning/metric gate is claimed by these standalone targets.

Unrun/deferred: long full-firmware Icarus and complete supported product
regressions remain deferred to the final combined campaign; no repeated P7/VGA
campaign, full-chip synthesis/netlist/STA, commercial flow, physical/Pad/board
or silicon qualification was run. Actual DMA V2.2, latched fabric origin,
GPIO/RCU integration, CDC/RDC and SDK/display qualification remain P2/P3 or
later obligations. No new MISRA deviation is required. Independent read-only
review and explicit human phase acceptance remain the next gate; the
readiness status stays `prototype` and `phase_accepted` stays false.

## Configuration and Identity

- Current normative default: TINY/ICS55, `HAVE_PLL=YES`, SAFE24 boot under the
  [2026-10-07 Tiny policy](tiny-soc.md#ics55-default-platform-and-final-timing-gate-2026-10-07).
  `configs/ci/ics55-tiny.mk` now exists with a parked PLL; platform acceptance
  belongs to the Tiny ledger. The profile below remains IHP130 compatibility;
  neither platform implements SPI.
- Before final qualification, post-synthesis timing is observational and all
  failures/NOT_RUN cases remain attributed. Functional/source/protocol and
  synthesis/mapping/netlist-function gates remain mandatory. SPI-P5 joins
  R2-P11/PIOLITE-P5/PPALITE-P5 after all functional phases on the identical
  complete-product source/config/PDK/netlist. No intermediate timing closure
  is required to proceed. For IHP130, a renderable GDS and matching PNG are
  required; final timing signoff is diagnostic only. Production timing closure
  remains outside that artifact and is not granted by it.

- Starting profile: `configs/ci/ihp130-tiny.mk`, TINY, IHP130, 24 MHz/no PLL,
  current four-channel DMA and no SPI.
- Target: SPI0 at `0x1001D000`, IRQ25, RCU16; modes 0-3, 8/16-bit frames,
  TX/RX 8x32, PCLK execution, GPIO27/28/30/31, DMA V2.2 requests 16/17.
- Gen1 native routes require the approved R2-P6 migration; higher PCLK and
  lifecycle require R2-P7. Camera/PSRAM application cases require R2-P8/P9.
- Record source SHA, dependency/configuration digests, profile, PDK, variant,
  tools, command/log/result paths, clocks/divider/mode/direction, FIFO owners,
  buffer addresses/capacities/counts, panel/board models and limitations.
- Artifacts belong below the existing timestamped configuration-hash build
  root. A dry-run, tied-off capability or skipped fixture is not evidence.
- Mini tests validate shared-DMA/GPIO compatibility with SPI support disabled.
  Final qualification must use the same SPI/PIO/PPALite-inclusive source and
  netlist as the mandatory R2-P11/PIOLITE-P5/PPALITE-P5 campaign.

## Required Case Matrix

At P0 freeze all cases had status **required, not run**. The dated P1 record
above adds standalone evidence only; later integration and physical obligations
in this matrix remain required.

| Case | Requirements | Required observation / phase |
| --- | --- | --- |
| SPI-V01 | SPI-01/03 | Modes 0-3, 8/16-bit frames, both bit orders, TX-only/full-duplex/RX-only, dummy values; independent pin BFM; P1 |
| SPI-V02 | SPI-03/04 | Exactly 2*FRAME_BITS edges, CPHA=0 final trailing edge, first-bit setup, divider 1/65535, CS delays 1/65535 and rejection of 0; P1 |
| SPI-V03 | SPI-02/04 | Low-lane-first order, counts 1/3/4/5 at 8 bits and 1/2/3 at 16 bits, nonzero TX padding ignored, RX padding zero, no extra wire frames; P1 |
| SPI-V04 | SPI-02/06 | Count 0 and checked round-up overflow, including FRAME_COUNT=0xFFFFFFFF at both widths; no ARM/state/payload effects on rejection; P1/P2 |
| SPI-V05 | SPI-02/04 | FIFO 0/1/7/8, simultaneous push/pop with frozen pre-edge rules, no mid-frame pause, RX capacity reservation and TX-only discard; P1 |
| SPI-V06 | SPI-03/04 | ARM before preload, START without data, HOLD_CS8-bit command to 16-bit pixels, clean/pending distinction, D/C setup/hold and explicit END; P1/P3 |
| SPI-V07 | SPI-02/07 | All CSR access/reset/field/source/owner checks, unsupported strobes/addresses, one-shot FIFO effects, SVH/C mirror and bounded APB responses; P1 |
| SPI-V08 | SPI-03/08 | ABORT at every wire state, bound independent of empty/full FIFO, emergency ownership-loss truncation, no success event for aborted transfer, set-over-W1C; P1/P2 |
| SPI-V09 | SPI-06 | Old selectors/TCDs unchanged, full 5-bit encode/decode and control 25, V2.0/V2.1 rejection before writes, 32-bit support/status and reserved 18..31 rejection; P2 |
| SPI-V10 | SPI-06 | Distinct bound channels, direct/finite TCD jobs, wrong address/kind/increment/count, default-disabled Mini, exact unchanged stream count; P2 |
| SPI-V11 | SPI-02/06 | CPU denied DMA aliases; central DMA denied CPU aliases/control; wrong-request/channel DMA denied its aliases; no credit stealing; P2/P3 |
| SPI-V12 | SPI-06/08 | Latched origin with AW/W and AR, CDC/backpressure, reserve-at-admission through R/B, bounded unavailable/closing FIFO error, CPU abort progress and unaffected DMA writes; P2/P3 |
| SPI-V13 | SPI-06/08 | DMA DONE before wire end, RX final B after wire end, exact quotas/tails, residual pending segment cannot ARM/rebind/change D/C/END; P2/P3 |
| SPI-V14 | SPI-06/08 | Descriptor fetch/parse/activation cancellation, simultaneous abort/start/rebind, suspended jobs, accepted-read/write drain and timeout ownership retention; P2 |
| SPI-V15 | SPI-05 | Exactly four Gen1 ALT additions, legacy PWM migration, other ALT/QFN/power pins unchanged, USER priority, native-ready handoff and raw MISO capture; P3 |
| SPI-V16 | SPI-05/08 | GPIO/ALT switch with old driver OE off, USER_STATUS0 while handoff active, locks/open-drain rejection, D/C ownership/mutable value, external CS bias model; P3 |
| SPI-V17 | SPI-05/08 | Route/readiness loss during prefill/armed/held/closing, RECOVER and DISABLE retain session, verified handback RELEASE, no auto restart or hidden global reset; P3 |
| SPI-V18 | SPI-03/08 | GPIO/SPI gate/reset and PCLK-change veto while session retained, multi-target requests, WFI/debug/hart reset, new clock rediscovery and no stale epoch; P3 |
| SPI-V19 | SPI-07 | HAL64-bit length math, alignment/capacity canaries, timeout/lock/error propagation, CPU full-duplex simultaneous service and no heap; P3/P4 |
| SPI-V20 | SPI-04/09 | Panel color bars/gradients and odd rectangles, command/data timing, 8-to-16-bit packing, cold reset/init/rotation, error injection and exact pixel oracle; P4 |
| SPI-V21 | SPI-09/10 | 153600-byte QVGA frame in initialized PSRAM, DVP validity/final-write drain, data/pixel/save checksums and sequential resource handoff; P4 |
| SPI-V22 | SPI-06/09/10 | SRAM versus PSRAM source timing, CPU cycles, wire utilization, FIFO/longest-service gaps, unrelated channel/PIO and existing XPI LCD regressions; P4 |
| SPI-V23 | SPI-03/05/10 | Block/full synthesis, FIFO mapping, netlist, reset/CDC/RDC, MISO/output PVT timing, Pad/board/package/power qualification; P5 |

The BFM must decode observed pins independently of the DUT shifter/model code.
Directed recovery cases must include initial ENABLE's inactive gap without a
spurious DONE, normal DISABLE revoking both bindings, pending DMA admission
preventing teardown, fault/ABORT versus START/FIFO ordering, and emergency
wire-close plus RECOVER with a persistently invalid route. Verify RECOVER
does not immediately re-fault while performing DISABLED GPIO handback.
Assertions/formal cover finite quota/credit conservation, stable origin and
response ownership, no stolen FIFO word, no next frame after close, legal FSM,
no stale descriptor activation, and source/clock isolation. State proof bounds
and external-response fairness assumptions; formal digital properties do not
establish analog CDC/Pad safety or arbitrary board/device liveness.

## Application Acceptance

Use an ST7789VI-style four-wire display reference in 320x240 landscape RGB565,
not the legacy 240x135/GPIO2/XPI transport. No display MISO, TE, touch or GPIO
backlight control is assumed. A separate general SPI profile covers MISO and
all four modes; the display profile uses GPIO30 D/C and validates its own mode.

1. Independent SPI slave BFM: deterministic/ramp/pseudorandom words, short
   transfers, RX-only dummy clocks, TX-only discard, stalls and held-CS chains.
2. Display-only patterns: color bars, gradients, odd widths/pixel counts,
   window endpoints and byte/pixel order. Framebuffer/pixel capture from the
   panel model must match the reference, not just an APB or DMA byte counter.
3. PSRAM-source display: initialized and capacity-checked NSS1, immutable
   source buffer, explicit aligned/padded extent, measured single-beat cost.
4. Sequential snapshot: DVP capture -> full frame/DMA-write validation ->
   PSRAM readback/optional bounded processing -> SPI display -> SD save and
   data verification. Use 153600 logical bytes for 320x240 RGB565. Keep the
   source owned and immutable until display/save complete; no hidden 150 KiB
   buffer in 128 KiB SRAM and no simultaneous next-frame capture requirement.

Record actual configured/readable SCK, frame time, CPU cycles, DMA stalls,
FIFO high/low watermarks and qualified device limits. Run PCLK 24 first;
PCLK 48/60 functional cases await executable R2 profiles and appropriate
functional device models; their physical timing is a final-campaign gate. Ideal
12/24/30 MHz ceilings and pixel-only timing arithmetic are not measured FPS.
Legacy LCD/LVGL behavior, PIO14/15 and unaffected Tiny/Mini users must remain
separate compatibility checks, not silently moved to SPI.

## Commands and Verdicts

Documentation freeze checks use:

```sh
git diff --check
python3 scripts/regress.py --root . --suite pr --pdk IHP130 --soc TINY --dry-run
python3 scripts/regress.py --root . --suite nightly --soc TINY --dry-run
python3 scripts/regress.py --root . --suite pr --pdk IHP130 --soc MINI --dry-run
```

Verify local links/anchors, newly added files' whitespace, documented profile
and commands, unchanged phase IDs/package, and exactly the four authorized ALT
cell changes. These commands do not compile or simulate SPI.

P1/P2 add focused tests and existing lint/style/formal/synthesis integration;
do not invent working Make targets before those phases land. P3/P4 use the
main specification's SDK, firmware and regression commands plus affected
DMA/GPIO cases. Both Verilator and Icarus exercise pin-level protocol and
recovery. Tiny success requires exit 0, TEST_STATUS/`SIM_TEST_PASS` and no
`FAILED`, `FATAL`, `assertion failed`, `%Error`, `SIM_TEST_FAIL` or
`SIM_TEST_TIMEOUT`. UART output is diagnostic only. Mini retains its own
configured verdict; never substitute Mini coverage for missing Tiny support.

## Freeze Record and Gaps (historical P0)

| Phase | Evidence status |
| --- | --- |
| SPI-P0 | Documentation freeze complete; link/anchor, command dry-run, phase/package/ALT structure and whitespace checks passed on 2026-10-04 |
| SPI-P1 | Not started; standalone RTL/model, CSR mirror, BFM and synthesis evidence absent |
| SPI-P2 | Historical freeze entry; current implementation and evidence are recorded in the SPI-P2 checkpoint above |
| SPI-P3 | Not started; actual routing/source qualification/GPIO/RCU/HAL integration absent |
| SPI-P4 | Not started; panel adapter, pixel oracle, snapshot/save and performance evidence absent |
| SPI-P5 | Not started; SPI/PIO-inclusive physical, Pad/package and silicon qualification absent |

Executed P0 checks: `git diff --check`; 151 local Markdown links and two
anchors; new-file ASCII/fence/whitespace validation; all 25 existing Tiny/R2
phase headings and the complete QFN64 package section unchanged; 32 GPIO rows
with only four approved reserved ALT cells filled; PIO-lite specification and
ledger unchanged; all 11 changed/added files are Markdown. The three regression
dry-runs above passed using the local `python` executable. Independent
specification review closed the completion, credit, binding-release and
emergency-recovery ambiguities; that review is not behavioral validation.

No implementation, full regression, EDA or silicon result is implied by P0.
No MISRA deviation, warning-baseline update, metrics promotion, new dependency,
PDK or security/safety claim is approved. Later records must retain missing
tool/model/Pad/macro/board evidence and the exact claim it prevents.


## IHP130 render acceptance refreeze (2026-12-16)

IHP130 physical acceptance is limited to a source-bound GDS and a matching
nonempty PNG rendered by KLayout. DRC, LVS, CTS, STA, antenna and other
signoff stages are diagnostic only and are not SPI-P5 acceptance gates.
Historical failures and configuration gaps remain diagnostic evidence, not
passes or qualified operating points. Final GDS and PNG: NOT_RUN.
