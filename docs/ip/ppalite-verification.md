# PPALite Verification and Evidence Ledger

This ledger accompanies [ppalite.md](ppalite.md), approved on 2026-10-05 for
TINY/IHP130. PPALITE-P0 records the contract only. No pixel core, source
repair, route/DMA integration, firmware, performance or physical result below
is passed by documentation approval. Preserve historical Tiny/R2/PIO/SPI
evidence under its original scope.

## PPALITE-P4 human acceptance (2026-11-17)

The maintainer's standing development goal explicitly authorizes automatic
acceptance recording when independent review is clean and CI is green. The
accepted checkpoint is `40a6bd740f29321f02b48db3b2586d744f6e30a6` on `dev`,
the merge commit of PR #241. All 29 checks for the final head
`729c782d75a4e1de4181135d06a3cfc400c99311` completed successfully. The final
full host Pytest passed 3041 tests with one optional `pypdf` skip, and the fast
control suite passed 300 tests. Final independent evidence and integration
reviews returned MERGE with no P0-P3 findings.

PPALITE-P4 functional implementation is `a46543a2ed87e3a153285581e9dfec46bbf6ee35`;
the clean reviewed-source and compiled-image revision is
`f209ca91a59a25a48075dc8bbd0690e8b3e960cc`. Later flow-tool fixes and the
Mini behavioral/diagnostic run bind to `9b99113ecaf668ef61f1d241add604e2019fa93c`.
The P4 functional evidence remains bound to `a46543a2`, while the current
publication source snapshot is recorded separately in
[`tiny.json`](../../publications/datasheets/tiny/tiny.json) for the TINY-056
rule and its hashed publication inputs. These identities are not interchangeable.

Both committed Tiny profiles complete the full source-bound P4 Verilator and
Icarus images. Every run reports `PPALITE_P4_RESULT code=0 frames=7 recovered=1`
and one `SIM_TEST_PASS Tiny cycles=171050021`, with exit 0 and no forbidden
marker. The image covers capture/layout/canary checks, recovery, SD readback,
stride-aware preview and RAW transport. The 192000000-cycle limit and terminal
TEST_STATUS verdict are unchanged; UART is diagnostic only. Both Icarus
checkers report `status=passed`, `problems=[]`, `missing_markers=[]` and
`rejected_matches=[]`; their firmware SHA-256 is
`c23ec3a246985b2fb08e3cf462e9a58ad792ac2332492e6a6f6b62c61f0a80b2`.
Evidence roots below `build/agent-worktrees/tiny-ppalite-p4-acceptance/build/`
are `ics55-tiny-2026-11-12-13-09-984999ff2355/` and
`ihp130-tiny-2026-11-12-13-09-e07d20c332cb/` for Verilator, and
`ics55-tiny-2026-11-12-11-49-984999ff2355/` and
`ihp130-tiny-2026-11-12-11-49-e07d20c332cb/` for Icarus. Generated collector
records retain `phase_accepted=false`.

The same acceptance worktree retains Tiny PR/nightly behavioral regressions,
synthesis, boot-netlist simulation and observational OpenSTA evidence. The
synthesis/netlist roots are `ics55-tiny-2026-11-12-11-49-8d025610711f/` and
`ihp130-tiny-2026-11-12-11-49-6879efac2bd8/`. Their metrics report 504287
cells/area 2819466.384705 for ICS55 and 533502 cells/area 15585342.939643 for
IHP130. Setup timing remains negative (worst reported WNS -157.57 ps and
-317.29 ps respectively); this is not timing closure or a qualified operating
frequency. Standalone nightly `check-warnings` also retains failed new-signature
observations under the repository's non-blocking regression policy; the final
PR-root warning checks pass. No warning baseline was edited and metrics remain
in observe mode.

Mini remains a shared-IP behavioral consumer. Its Verilator compatibility run
passes at 12443276 cycles and the native Icarus assembly self-test passes with
its configured verdict. Under [TINY-056](tiny-soc.md#ics55-default-platform-and-final-timing-gate-2026-10-07),
Mini Yosys is not part of Tiny development, acceptance or delivery. The retained
`9b99113e` diagnostic was stopped by the maintainer during ABC and records
`status=interrupted`, `exit_code=130`, not a timeout or PASS. Mini netlist
simulation, OpenSTA and synthesis-dependent reports are `NOT_RUN` under this
boundary and are not claimed as Tiny evidence. Mini's standalone product
qualification is unchanged.

At `9b99113e`, full host Pytest passed 2774 tests with one optional `pypdf`
skip; Ruff, embedded-C checks, regression definitions and `make check-fast`
passed. The standard PDF `check --pdf` was not run because optional PDF Python
packages were unavailable; visual review was sampled, not exhaustive. Prior
independent source/integration reviews found no P0-P3 issue. Final integration
validation and independent evidence review are recorded separately before
merge. No board/sensor, continuous-video/FPS, CDC/RDC-signoff or silicon claim
is made. Complete-product physical and mandatory timing qualification remains
the joint P5 campaign.

## PPALITE-P3 human acceptance (2026-11-02)

The maintainer's standing development goal explicitly authorizes automatic
acceptance recording when independent review is clean and CI is green. The
accepted checkpoint is `07cde48e11ed504e0b939d286bf0e0dfcdb924d6` on `dev`.
All seven CI workflows for that revision completed successfully (quality run
41392640690, development-environment 41392640659, smoke 41392640732, gf180
41392640716, sky130 41392640801, ics55 41392640714, ihp130 41392640723).
The final independent reviews of the phase and the CI isolation fix found no
actionable issues.

PPALITE-P3 delivers Tiny PPALite APB/IRQ27/RCU17 integration, exclusive
request-11/DMA2 PROCESS admission, complete-job drain and lifecycle handling,
and bounded SDK operations without adding a DMA encoding, master or channel.
P3-focused ICS55/IHP130 Verilator and ICS55 Icarus acceptance reports
`PPALITE_P3_RESULT code=0 valid=1 transport=32` and `SIM_TEST_PASS Tiny
cycles=1915584`. Final evidence roots are
`build/ics55-tiny-2026-11-01-14-32-8d025610711f/` and
`build/ihp130-tiny-2026-11-01-14-43-6879efac2bd8/`. Both final PR regressions
pass Verilator and Icarus at 4124615 cycles for ICS55 and 3880463 cycles for
IHP130; their boot netlist simulations pass at 36449 and 36069 cycles
respectively. The final IHP130 nightly regression also passes. Mini evidence
is limited to shared-IP behavioral compatibility, not a PPALite rollout.

The IHP130 CI regression completes its main job 125107168300 and isolated
Tiny-P7 Icarus job 125107168472 successfully. The isolated job preserves the
6000000-cycle limit and forbidden-marker verdicts, and reports `SIM_TEST_PASS
Tiny cycles=3880463` with `P7_LIFECYCLE_PASS gated_cycles=71619
dma_responses_while_gated=64 warm_resets=1`. Its evidence is artifact
`pr-regression-41392640723-1-tiny-p7-iverilog` (artifact 13123579921); the main
artifact is `pr-regression-41392640723-1` (artifact 13119804781).

Full host Pytest passed 2496 tests with one optional `pypdf` skip. The focused
script-tool suite passed 90 tests; Ruff, YAML, Actionlint and affected
regression dry-runs pass. Final `check-warnings` passes on both PDKs; RTL lint
also records non-blocking warning observations, and metrics remain in observe
mode. The metrics records report top area 2820068.104705 with 503770 top cells
for ICS55, and 15568735.963242 with 531677 top cells for IHP130.
`phase_accepted=false` remains in generated collector records while acceptance
is recorded here.

Observational SAFE24 STA retains negative WNS/TNS. No timing-closure, physical
signoff, qualified operating-frequency or silicon-validation claim is made.
This acceptance is limited to frozen P3 integration: camera/memory/display
application qualification remains P4, and complete-product timing and physical
qualification remains the joint P5 campaign.

## PPALITE-P2 human acceptance (2026-10-31)

The maintainer's standing development goal explicitly authorizes automatic
acceptance recording when independent review is clean and CI is green. The
accepted checkpoint is `b04d90d76ae768c06f218b862487118c4a3244fc` on `dev`.
All seven CI workflows for that revision completed successfully (quality run
41183829421, development-environment 41183829423, smoke 41183829425, gf180
41183829462, sky130 41183829432, ics55 41183829440, ihp130 41183829416).

PPALITE-P2 delivers DVP source qualification, RAW bypass and RAW/PROCESS
routing, requested source-enable gating, APB direction/strobe guards, and
non-flushing close/abort/fault cleanup. Final standalone evidence roots are
`build/ics55-tiny-2026-10-31-12-23-c524d3273238/meta/ppalite-p2/` and
`build/ihp130-tiny-2026-10-31-12-23-b09f17c85292/meta/ppalite-p2/`. The 80
recorded source inputs in each aggregate report match the accepted revision or
its locked managed sources. Both Verilator and Icarus execute all 18 ordered
route/source cases; both final mapped netlists execute the same 18 cases.
Formal evidence includes 21 BMC assertions at bound 24, five cover witnesses at
bound 32, and a deleted-assertion negative self-check. Lint, formal, synthesis,
mapped-netlist simulation and aggregate reports pass on both PDKs. Mapping
reports 44798 cells and area 139325.2 for ICS55, and 45071 cells and area
863635.0086 for IHP130. Only the 66-bit and 272-bit PPALite FIFO memories are
inferred, alongside the existing 128x42 DVP FIFO; no line/frame RAM is added
and packing uses a 32-bit register.

Full host Pytest passed 2488 tests with one optional `pypdf` skip; the focused
P2/DVP/model/Tiny suite passed 161 tests. Ruff, RTL format/style/readiness, C
format/policy/host, both Tiny firmware builds and whitespace checks pass. The
final Mini behavioral compatibility regression passes Verilator at 12443276
cycles and Icarus with its configured verdict. The final Tiny/IHP130 PR
regression passes Verilator and Icarus at 3859487 cycles, and its boot netlist
simulation passes at 36069 cycles. The final independent review returned MERGE
with no P0-P3 findings. `phase_accepted=false` remains in generated records
while acceptance is recorded here.

Observational standalone STA retains missing I/O delays and unconstrained
endpoints. Setup WNS/TNS are -144.57/-794308.88 ps for ICS55 and
-135.47/-744834.88 ps for IHP130; hold WNS/TNS are zero. No timing-closure or
qualified operating-frequency claim is made. This acceptance is limited to the
frozen P2 scope: it does not deliver real central-DMA/RCU/SDK integration,
camera/memory/display application qualification, or complete-product
physical/timing qualification; those remain P3-P5 work.

## PPALITE-P1 human acceptance (2026-10-30)

The maintainer's standing development goal explicitly authorizes automatic
acceptance recording when independent review is clean and CI is green. The
accepted checkpoint is `b51b3ccfc2fc3127e8802f7a559821fca254a974` on `dev`.
All seven CI workflows for that revision completed successfully (quality run
41040983032, development-environment 41040983170, smoke 41040983389, gf180
41040983302, sky130 41040983472, ics55 41040983028, ihp130 41040983326).

PPALITE-P1 delivers the standalone stream pixel core, APB/register behavior,
SVH/C register mirror, scalar and stream reference models, deterministic vectors
and negative/lifecycle/error coverage. Final evidence roots are
`build/ics55-tiny-2026-10-30-17-17-c524d3273238/meta/ppalite-p1/` and
`build/ihp130-tiny-2026-10-30-17-17-b09f17c85292/meta/ppalite-p1/`. Both
simulators and both final mapped netlists execute all 97 ordered vectors and
the associated negative, lifecycle and error cases. Formal evidence includes
13 FIFO assertions, 21 top-level BMC assertions, four cover witnesses and
negative self-checks on both PDKs. Synthesis, mapped-netlist simulation and
aggregate reports pass on both. Mapping reports 12603 cells and area 31022.88
for ICS55, and 13150 cells and area 192112.263 for IHP130. Only the 66-bit input
and 272-bit output FIFO memories are inferred, with no line/frame RAM and a
32-bit packing register. Observational STA retains missing I/O delays and
unconstrained endpoints; no timing-closure claim is made.

Full host Pytest passed 2452 tests with one optional `pypdf` skip. Ruff, RTL
format/style/readiness, C format/policy/host, both Tiny firmware builds,
regression dry-runs and whitespace checks pass. Independent review rounds 1-8
and the final test-driver review found no remaining actionable issue.
`phase_accepted=false` remains in generated records while acceptance is
recorded here.

This acceptance is limited to the frozen standalone P1 scope. It does not imply
DVP source repair, Tiny route/DMA/RCU integration, a complete HAL, camera or
application qualification, or complete-product physical/timing qualification;
those remain P2-P5 work.

## Configuration and Evidence Identity

- Current normative default: TINY/ICS55, `HAVE_PLL=YES`, SAFE24 boot under the
  [2026-10-07 Tiny policy](tiny-soc.md#ics55-default-platform-and-final-timing-gate-2026-10-07).
  `configs/ci/ics55-tiny.mk` now exists with a parked PLL; platform acceptance
  belongs to the Tiny ledger. Existing IHP130 commands and historical records
  are compatibility evidence only; no PPALite integration is delivered.
- Pre-final post-synthesis timing is observational; failed/missing timing does
  not become a PASS or a hardware-frequency claim. Source correctness,
  functionality, synthesis/mapping and netlist-function requirements remain.
  PPALITE-P5 joins R2-P11/SPI-P5/PIOLITE-P5 after all functional phases on the
  same complete-product source/config/PDK/netlist. For IHP130, a renderable
  GDS and matching PNG are required; final timing signoff is diagnostic only.
  Production operating-point qualification remains separate. Preserve every
  phase ID/title and prior evidence attribution.

- Starting profile: `configs/ci/ihp130-tiny.mk`, TINY, IHP130, 24 MHz/no PLL,
  four-channel current DMA and no PPALite integration.
- Future target: APB `0x1001E000`, IRQ27, RCU17, PCLK pixel processing after
  the existing DVP CDC; RAW/PROCESS exclusively share request 11/DMA2.
- Preserve 512 B DVP payload FIFO, every Pad/pinmux assignment, 128 KiB user
  SRAM at CPU SYS frequency, eight DMA channels and three external AXI owners.
- Record source SHA, lock/configuration digests, variant, tool versions,
  commands/logs/results, PCLK/SYS/MEM/PIXCLK, source/crop/active geometry,
  format/order/step/phase, output pitch, logical/physical lengths, destination
  extent, burst limits, source/target models and known limitations.
- Artifacts belong below the existing timestamped configuration-hash build
  root. Missing or skipped cases are not passing evidence. Mini is a shared
  consumer compatibility target with RAW behavior, not a PPALite rollout.

## Requirement Matrix

All implementation cases have status **required, not run** at freeze.

| Case | Requirements | Evidence / phase |
| --- | --- | --- |
| PPL-V01 | PPL-01/03 | Independent scalar and stream models for RGB565_BE/LE, input R/B exchange, four YUV orders, raw Y and exact gray RGB565; reject RGB-to-GRAY8 and illegal flags; P1 |
| PPL-V02 | PPL-03/04 | Every step 1/2/4 and legal phase pair, post-crop coordinates, 1-pixel geometry, odd dimensions and rejected empty selection; exact output dimensions; P1 |
| PPL-V03 | PPL-04 | DVP chronological byte mapping, low-pixel/lane-first output, RGB565 byte exchange, valid halfword input tail, ignored unused input lanes, zero per-row padding and no cross-row packing; P1 |
| PPL-V04 | PPL-04/08 | Checked 64-bit products, rounding, destination overflow, capacity/alignment and maximum DMA length; guard canaries and invalid ARM no-side-effect; P1/P3 |
| PPL-V05 | PPL-01/04 | Independent SOF/EOL/KEEP/STRB/ID/DEST checks, early/late/duplicate/missing markers, extra source data, exact input/output counts and late source errors; P1/P2 |
| PPL-V06 | PPL-04/06 | Dropped leading rows relocate output SOF; dropped trailing pixels/rows still drain and validate after output DMA completion, including downstream TREADY low; P1/P2 |
| PPL-V07 | PPL-01/04 | Random input gaps/output backpressure, pre-edge FIFO full/empty rules, simultaneous push/pop, stable stalled output and no overflow/data duplication; P1 |
| PPL-V08 | PPL-02/05 | Reset RAW exact data/sideband/backpressure parity, raw odd-width rejection, unchanged Mini and legacy direct/TCD behavior, processed single direct job on 2 only; P2/P3 |
| PPL-V09 | PPL-02/05/07 | Route change waits for DVP/CDC/FIFO and all DMA jobs/admissions/descriptors/responses; START wins route race, no change on failed barrier, retained PROCESS between frames without global stop; P2/P3 |
| PPL-V10 | PPL-05/06 | Exact request 11/channel 2/type/count/destination admission; stale DONE and repeat START rejection, wrong channels and processed TCD rejection before payload, unaffected other requests and unchanged capability count; P3 |
| PPL-V11 | PPL-06/10 | Source SYNC/SIZE/PARTIAL detection, malformed data outside crop, repeated frame/event/error epochs, raw counts above 65535 words and coherent source status; P2 |
| PPL-V12 | PPL-06/07 | DVP non-flushing snapshot stop, queued last word and delayed B response, late source failure after PIPE_DONE, no unintended next snapshot; FINALIZE only with complete matching evidence; P2/P3 |
| PPL-V13 | PPL-07 | Abort/fault with held output VALID, DMA drain before source flush, isolation acknowledgement, descriptor cancellation, lost PIXCLK and timeout retain ownership; no filler/global DMA reset; P2/P3 |
| PPL-V14 | PPL-07/09 | Source/processor/DMA reset and clock-change guards, multi-target lifecycle requests, RAW route independent of core reset, WFI/debug/hart reset and explicit recovery of old epochs; P3 |
| PPL-V15 | PPL-08 | Every CSR reset/access/field/state, bounded APB errors, simultaneous event/W1C priority, SVH/C parity, current versus latched result metadata, capability absent until wired; P1/P3 |
| PPL-V16 | PPL-08/09 | HAL timeout/error/resource handling, RAW helper rejecting PROCESS, no heap, source config lock/readback/CDC acknowledgement, release retaining route and immutable result context; P3 |
| PPL-V17 | PPL-09/10 | QVGA reductions below, small SRAM and qualified PSRAM, exact pixel/padding/canary checks, stride-aware SD/SPI output and no hidden whole-frame SRAM copy; P4 |
| PPL-V18 | PPL-10 | Raw-rate DVP FIFO budget, pipeline initiation/row overhead, actual bytes/CPU work/longest stalls, current-source Tiny/Mini regressions, both simulators; P4 |
| PPL-V19 | PPL-09/10 | Complete source/netlist identity, storage mapping, block/full synthesis, netlist simulation, reset/CDC/RDC/PVT/Pad/memory/physical evidence; P5 |

Formal/assertion coverage includes stable source/payload under backpressure,
excess input VALID after the accepted quota even with TREADY low, recovery
with persistent source-abort flags, preserved JOB_SEQUENCE across RECOVER,
and an acknowledged clean source error epoch before the next ARM. Include
DMA2 preparation before ARM, pending START beating ARM, and rejection of a
different request/configuration on channel 2 after payload DONE but before
capture release. Also check illegal command states without partial effects.
Also cover exact consumption/production, no state advance on rejected commands, no stale
route/descriptor activation, ownership conservation and legal cleanup order.
Record proof bounds and external response/clock assumptions. Digital proof
does not establish arbitrary sensor liveness, analog timing or silicon safety.

## Source Qualification Gate

The current source visibly leaves SYNC/SIZE/PARTIAL detection reserved and
uses a 16-bit word statistic in `dvp_core.sv`/`dvp_reg.sv`. These are known gaps,
not accepted limitations that PPALite output counts can hide. P2 must close
them with minimal shared correctness changes or identify current-revision
accepted R2 evidence that already does so. Preserve the DVP V2 register ABI,
512 B FIFO and payload contract; regress Mini consumers.

Test a valid odd-pixel line ending with KEEP/STRB=0x3 separately from an invalid
incomplete 16-bit sensor pixel. Include an extra dangling byte even when the
expected downstream words look correct, short/long raw lines/frames, crop
boundary faults, repeated snapshots/events and VGA's153600 input words.
Source counters and error/EOF/configuration handshakes must be coherent in
PCLK, with late faults retained until finalization. Do not repair a failed
frame by padding or ignoring an unimplemented source error bit.

The success path must stop capture without flushing queued data and wait for
the final DMA writes. DVP ABORT currently triggers FIFO flush: exercise drain
and isolation first on failed captures, and do not use that command as normal
completion. Missing PIXCLK may prevent cleanup acknowledgements; preserve
closed ownership until a real recovery barrier completes.

## Arithmetic and Application Cases

The following exact examples are expectations, not performance measurements:

| Case | Output | Logical row / stride | Valid bytes / DMA bytes / words |
| --- | --- | --- | --- |
| 320x240 raw 16-bit reference | 320x240 | 640 / 640 | 153600 / 153600 / 38400 |
| Y to GRAY8, step 1 | 320x240 | 320 / 320 | 76800 / 76800 / 19200 |
| Y to GRAY8, step 2/2 | 160x120 | 160 / 160 | 19200 / 19200 / 4800 |
| Y to gray RGB565, step 2/2 | 160x120 | 320 / 320 | 38400 / 38400 / 9600 |
| 319x239 active input, step 2/2, phaseX1/phaseY0, GRAY8 | 159x120 | 159 / 160 | 19080 / 19200 / 4800 |
| 5x3 active input, step 2/2, phase 0/0, GRAY8 | 3x2 | 3 / 4 | 6 / 8 / 2 |

Exercise Y values 0/16/235/255 without range expansion, and known R/G/B primary
pixels to catch byte/channel swaps. Layout and sample selection must agree
with a scalar oracle, not merely another implementation of the stream packer.
Check all row padding and pre/post allocation canaries after memory responses.

Application progression is capture known patterns -> pixel/layout verification
in SRAM/PSRAM -> SD export or SPI gray preview. Use immutable completed frames.
For odd-width RGB565, send one exact-width SPI segment per row so each row's
padding is discarded rather than emitted as pixels. Do not DMA a padded frame
as one contiguous unpadded image. GRAY8 preview uses measured bounded CPU
conversion or a separate gray-RGB565 capture, never fictional PPA memory replay.
Keep the legacy XPI LCD and existing SPI/PIO behavior unchanged.

Measure raw input rate, output bytes, core service/row cycles, FIFO occupancy,
CPU cost, longest admitted memory stalls and whole-frame time. The 512 B FIFO
budget uses raw sensor bytes, not reduced output bytes. Qualify additional
buffer credit explicitly. PCLK48/60 and physical camera rates require their
own enabled profile and timing evidence; no target becomes a measured FPS.

## Commands and Verdicts

P0 checks documentation only:

```sh
git diff --check
python3 scripts/regress.py --root . --suite pr --pdk IHP130 --soc TINY --dry-run
python3 scripts/regress.py --root . --suite nightly --soc TINY --dry-run
python3 scripts/regress.py --root . --suite pr --pdk IHP130 --soc MINI --dry-run
```

Also verify local links/anchors, new-file formatting, command/profile existence,
unchanged frozen phases/package/pinmux and the unchanged DMA request/descriptor
allocation. Dry-runs verify command definitions, not PPALite implementation.

P1-P4 add focused tests using the main specification's normal host, SDK,
firmware, simulator and regression entrypoints. Both Verilator and Icarus
exercise the relevant stream/camera/memory paths. Tiny success requires exit 0,
TEST_STATUS/`SIM_TEST_PASS` and no `FAILED`, `FATAL`, `assertion failed`,
`%Error`, `SIM_TEST_FAIL` or `SIM_TEST_TIMEOUT`. UART is diagnostic only.
Preserve each Mini test's own configured verdict. P5 joins the source-bound
selected-PDK complete-product physical campaign. The ICS55 Tiny full-chip
adapter and qualification remain pending; IHP130 results retain their own PDK.

## Freeze Record and Remaining Gaps

| Phase | Status at freeze |
| --- | --- |
| PPALITE-P0 | Documentation freeze complete; link, command, arithmetic, structural and whitespace checks passed on 2026-10-05 |
| PPALITE-P1 | Not started; pixel core, model, ABI parity and standalone evidence absent |
| PPALITE-P2 | Not started; source correctness, RAW/PROCESS route and cleanup qualification absent |
| PPALITE-P3 | Not started; real Tiny admission/RCU/SDK integration and affected consumer evidence absent |
| PPALITE-P4 | Not started; camera/memory/save/display and measured performance evidence absent |
| PPALITE-P5 | Not started; full PPALite-inclusive physical, Pad and silicon evidence absent |

Executed P0 checks: `git diff --check`; 178 local Markdown links and one anchor; new-file
ASCII/fence/whitespace checks; 25 existing Tiny/R2 phase headings and six SPI
phase titles preserved; QFN64 package section and all 32 GPIO rows unchanged;
PIO-lite/SPI specifications and ledgers unchanged; only 12 Markdown files
changed/added. The three documented regression dry-runs passed using local
`python`. In-memory formula checks covered 28224 small geometry/step/phase/
pixel-width combinations and four gray-RGB565 reference values. These checks
validate documentation arithmetic, not RTL, firmware or measured performance.

No firmware, simulator, formal, synthesis, STA or physical flow was run for
this documentation-only change. Source correctness remains a pending gate.

No hardware/software phase, MISRA deviation, new dependency/PDK, warning
baseline or metrics promotion is approved by P0. Retain missing tools/models,
macro/Pad/clock views, board access and source-correctness gaps as named limits
on the corresponding claim. Documentation is not RTL or physical signoff.


## IHP130 render acceptance refreeze (2026-12-16)

IHP130 physical acceptance is limited to a source-bound GDS and a matching
nonempty PNG rendered by KLayout. DRC, LVS, CTS, STA, antenna and other
signoff stages are diagnostic only and are not PPALITE-P5 acceptance gates.
Historical failures and configuration gaps remain diagnostic evidence, not
passes or qualified operating points. Final GDS and PNG: NOT_RUN.
