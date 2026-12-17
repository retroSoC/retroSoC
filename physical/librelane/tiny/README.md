# Tiny LibreLane IHP130 Chip Flow

This directory owns the Tiny product line's open-source IHP130 implementation
entry point: `librelane-chip` implements the bare-die `retrosoc_tiny_asic`
MCU, including its pad ring, bondpads, fillers, corners, seal ring, 32 main
SRAM banks, and six private Crypto banks. All 38 banks use the same SRAM macro.

The pad counts, 24 MHz constraints and observations below describe the
committed initial implementation. The [Tiny Gen1 R2 target](../../../docs/ip/tiny-soc.md)
preserves the frozen QFN64 package. `TINY-R2-P4` updates macro hierarchy and
SYS-clock constraints, `TINY-R2-P7` updates dynamic clock/reset inputs, and
`TINY-R2-P11` performs final CPU/main-SRAM physical qualification. This guide and an existing flow run
do not qualify the R2 pad mapping or faster CPU/SRAM profiles.

The flow consumes the committed `configs/ci/ihp130-tiny.mk` profile, the
canonical Tiny pin map (`rtl/tiny/pin_map/pin_map.json`), the Tiny clock/reset
inventory (`rtl/tiny/integration/clock_reset_domains.json`), and the
IHP-Open-PDK revision in `dependencies/dependencies.lock.json`. LibreLane reads
the upstream `ihp-sg13g2/libs.tech/librelane` configuration directly through
manual-PDK mode. Generated RTL, SDC, configuration, run databases, reports, and
final views are written below `build/<variant>/physical/librelane/tiny/chip/`.

Use the LibreLane 3.0.5 development shell (`~/squashfs-root/AppRun`) and put
the locked OpenSTA 3.0.0 first on `PATH`. For the locked Netgen JSON escaping
fix, set `LIBRELANE_NETGEN_HOME` to a complete build of
`sources.netgen_json_escape` with `bin/netgen` and `lib/netgen/tcl/` present.
This prepends that installation only to the Tiny flow's `PATH`; the doctor
requires Netgen 1.5.325 and matching launcher, Tcl and shared-library paths.
Mini retains its existing Netgen selection. A compatible locally built tool
is an input, not a bundled or globally replaced tool.

```sh
~/squashfs-root/AppRun bash -c 'export PATH=/nfs/home/miaoyuchi/artifact-opensta/bin:$PATH; cd <repo>'
make CONFIG=configs/ci/ihp130-tiny.mk librelane-doctor
make CONFIG=configs/ci/ihp130-tiny.mk librelane-chip
make CONFIG=configs/ci/ihp130-tiny.mk librelane-package
```

The chip target preserves attributes through both deferred-flatten synthesis
passes so the UART input-pad `keep` directives survive. It then removes only
final-netlist attribute lines, preserving every other byte and requiring both
UART RX pad instances, before resuming at `Checker.YosysUnmappedCells`. The
intermediate hierarchical netlist is not filtered. Synthesis, filtering and
final-flow evidence are retained separately as `result-synthesis.json`,
`netlist-noattr.json` and `result.json`; the resume stage does not overwrite
the original run. The retained LEF/read/link diagnostic passes after filtering;
the complete physical flow remains to be validated. Filtering changes neither
cells nor connectivity, and both evidence files are included in the package.

## Render Acceptance

As revised on 2026-12-16, IHP130 physical acceptance is a source-bound GDS and
matching nonempty rendered PNG. DRC, LVS, CTS, timing and antenna reports are
diagnostic only and do not gate this artifact. Do not infer a qualified
frequency or production signoff from a rendered layout.

```sh
TINY_GDS=<run>/retrosoc_tiny_asic.gds \
TINY_RUN_RESULT=<run>/result.json \
TINY_MANIFEST=<variant>/meta/librelane-chip-manifest.json \
TINY_RENDER_OUTPUT=<artifact>/retrosoc_tiny_asic.png \
  klayout -z -r physical/librelane/tiny/scripts/render_gds.py
```

The script defaults to an offscreen Qt platform for headless runs, and accepts
`TINY_RENDER_TOP`, `TINY_RENDER_WIDTH` and `TINY_RENDER_HEIGHT` as optional
settings. `TINY_GDS` and `TINY_RENDER_OUTPUT` are required unless the matching
command-line arguments are used directly. `TINY_SOURCE_REVISION` and
`TINY_SOURCE_ROOT` default to the current worktree HEAD.

For source-bound acceptance, the current tracked worktree must be clean, and
the terminal run result and manifest must identify the same revision. The run
result must be located directly in the run's `cwd`, and the GDS must be under
that directory. The run result must contain ordered, timezone-aware
`started_at`/`finished_at` timestamps; neither its mtime nor the GDS mtime may
predate `started_at`. This rejects stale files left in a reused run directory
while still allowing post-run GDS copies. A terminal signoff failure remains
diagnostic and does not block rendering. The script validates the top cell and
geometry, uses KLayout's real rendering API, decodes the PNG, checks every chunk
CRC and requires nonuniform pixels. It records the GDS/PNG hashes, KLayout
version, actual command, source revision, source state, run-result/manifest
hashes, and run/artifact times in UTC. A synthetic probe must explicitly set
`TINY_SYNTHETIC=1`, which marks it as non-acceptance evidence. File existence
alone is not acceptance.

## Macro Floorplan

The development floorplan uses a 6900 x 6900 um die and a
`[365, 365, 6535, 6535]` core at 45% target placement density. The 32 main SRAM
banks retain their four rows of eight. The six private Crypto banks occupy a
separate row at `y=2700`, with 480 um horizontal pitch and north orientation.
All 38 macros have explicit locations and two PDN connections each, for 76
unique macro connections in total. `generate_chip_config.py` owns these
coordinates; deterministic flow tests check non-overlap, core boundaries and
routing-track alignment. Disabling SRAM macro binding emits neither macro
instances nor macro PDN connections.

Changing the die or macro coordinates invalidates an earlier floorplan and pad
ring. Rebuild from the `06-yosys-synthesis` state instead of resuming a
Floorplan/PadRing state from another geometry. The 6.9 mm development die does
not qualify the frozen QFN64 package, bond plan, electrical limits or production
configuration.

## Pad Ring

The Tiny pin map declares 52 signal PADs (external clock/reset, JTAG, two
UARTs, 32 GPIOs, and the quad-XPI NOR flash interface). Tiny ships a reduced
supply set of 8 VDD + 8 VSS + 8 IOVDD + 8 IOVSS (two pairs of each per side),
84 placed PADs in total. The reduction from the Mini line's 24/24/16/16 follows
the taped-out Basilisk IHP SG13G2 SoC pad frame (68 signals with 24/24/16/16
supplies feeding a Linux-capable CVA6 at a much higher clock and IO rate):
Tiny's 24 MHz Hazard3 core draws a few mA, and even with all 52 4 mA outputs
switching simultaneously each IO supply pair carries only ~26 mA.

The side assignment is south = clock/reset/JTAG/UART, north = XPI,
east = GPIO[15:0], west = GPIO[31:16]; the `power_pads` counts come from
`rtl/tiny/pin_map/pin_map.json` and must match `pad_cfg.tcl`.

## Constraints

`LIBRELANE_IO_PROFILE=default` preserves the ordinary GPIO scenario and writes
to `physical/librelane/tiny/chip/` within the selected build variant.
`LIBRELANE_IO_PROFILE=camera` selects a separate scenario under `chip-camera/`;
its doctor/result metadata and preserved package manifest also have a camera
suffix. Package manifests record the selected IO profile, and packaging rejects
profile mismatches. Both SDC and chip-config generators receive `--io-profile`,
and unknown profiles are rejected.

The camera scenario declares GPIO20 as the pixel clock and assigns GPIO12-19,
GPIO21 and GPIO22 input delays to that clock, excluding their ordinary output
constraints. The config's clock-port list includes GPIO20. The default
scenario treats those pads, including GPIO20, as ordinary GPIO and does not
create a pixel clock. GPIO23 retains its existing output constraint. These
are separate pin-function scenarios; they do not qualify simultaneous audio
and camera ownership. Audio-specific timing remains a separate physical gap.

The camera period of 83.333333333 ns and input max delay of 20% of that period
are development assumptions, not measured sensor/board timing. Asynchronous
clock groups must not remove camera-data-to-pixel-register timing paths.
The row-size remediation validates generated constraints and mode isolation
without running a new LibreLane physical campaign.

The SDC constrains the external clock at 24 MHz and JTAG at 10 MHz, defines a
generated system clock at the top-level clock buffer, and keeps the two groups
asynchronous. All four mid-PnR STA instances are skipped because LibreLane 3.0.5
emits 1000 expanded paths per group; final post-RCX multi-corner STA remains
enabled.

A successful open-source run is evidence for implementation development, not a
foundry production-signoff claim. Release review still requires qualified
foundry decks, package and bond planning, electrical/ESD review, and approved
waivers.
