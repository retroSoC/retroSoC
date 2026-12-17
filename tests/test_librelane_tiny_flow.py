"""Tests for the Tiny IHP130 LibreLane chip flow."""

from __future__ import annotations

import importlib.util
import json
import os
import re
import struct
import subprocess
import sys
import tarfile
import zlib
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

import pytest


ROOT = Path(__file__).resolve().parents[1]
PIN_MAP = ROOT / "rtl/tiny/pin_map/pin_map.json"
DOMAINS = ROOT / "rtl/tiny/integration/clock_reset_domains.json"
FLOW_ROOT = ROOT / "physical/librelane/tiny"
BONDPAD_LEF = ROOT / "physical/librelane/bondpad/bondpad_70x70.lef"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def chip_arguments(tmp_path: Path) -> SimpleNamespace:
    return SimpleNamespace(
        pin_map=PIN_MAP,
        rtl=tmp_path / "retrosoc_tiny_asic_sources.sv",
        sdc=tmp_path / "retrosoc_tiny_chip.sdc",
        pdn=FLOW_ROOT / "pdn_cfg.tcl",
        bondpad_gds=tmp_path / "bondpad_70x70.gds",
        bondpad_lef=BONDPAD_LEF,
        sram_vh=FLOW_ROOT / "sram_blackboxes.vh",
        ext_clk_hz=24_000_000,
        have_sram_macro=True,
        sram_size_kib=128,
        output=tmp_path / "config.json",
    )


def test_chip_config_places_every_signal_and_power_pad_once(tmp_path: Path) -> None:
    module = load_module(
        "retrosoc_tiny_librelane_config", FLOW_ROOT / "scripts/generate_chip_config.py"
    )
    config = module.build_config(chip_arguments(tmp_path))
    sides = {name: config[f"PAD_{name.upper()}"] for name in module.SIDE_ORDER}
    placed = [instance for side in module.SIDE_ORDER for instance in sides[side]]

    assert len(placed) == 84
    assert len(placed) == len(set(placed))
    assert {side: len(instances) for side, instances in sides.items()} == {
        "south": 19,
        "east": 24,
        "north": 17,
        "west": 24,
    }
    assert sum(item.startswith("vdd_pads[") for item in placed) == 8
    assert sum(item.startswith("vss_pads[") for item in placed) == 8
    assert sum(item.startswith("iovdd_pads[") for item in placed) == 8
    assert sum(item.startswith("iovss_pads[") for item in placed) == 8
    assert "u_extclk_i_pad.u_sg13g2_IOPadIn" in sides["south"]
    assert "u_jtag_tck_i_pad.u_sg13g2_IOPadIn" in sides["south"]
    assert "u_uart0_tx_o_pad.u_sg13g2_IOPadOut4mA" in sides["south"]
    assert "u_uart0_rx_i_pad.u_sg13g2_IOPadIn" in sides["south"]
    assert "u_uart1_rx_i_pad.u_sg13g2_IOPadIn" in sides["south"]
    assert "u_xpi_sck_o_pad.u_sg13g2_IOPadOut4mA" in sides["north"]
    assert "u_gpio_0_io_pad.u_sg13g2_IOPadInOut4mA" in sides["east"]
    assert "u_gpio_15_io_pad.u_sg13g2_IOPadInOut4mA" in sides["east"]
    assert "u_gpio_16_io_pad.u_sg13g2_IOPadInOut4mA" in sides["west"]
    assert "u_gpio_31_io_pad.u_sg13g2_IOPadInOut4mA" in sides["west"]
    assert config["meta"] == {"version": 3, "flow": "Chip"}
    assert config["DESIGN_NAME"] == "retrosoc_tiny_asic"
    assert config["DIE_AREA"] == [0, 0, 6900, 6900]
    assert config["CORE_AREA"] == [365, 365, 6535, 6535]
    assert config["CLOCK_PORT"] == ["extclk_i_pad", "jtag_tck_i_pad"]
    assert config["CLOCK_PERIOD"] == 1_000_000_000 / 24_000_000
    assert config["PL_TARGET_DENSITY_PCT"] == 45
    assert config["USE_SLANG"] is True
    assert config["SLANG_ARGUMENTS"] == ["--keep-hierarchy"]
    assert config["SYNTH_HIERARCHY_MODE"] == "deferred_flatten"
    assert config["SYNTH_WRITE_NOATTR"] is False
    assert config["SYNTH_KEEP_HIERARCHY_MODULES"] == [
        "sg13g2_IOPadVdd",
        "sg13g2_IOPadVss",
        "sg13g2_IOPadIOVdd",
        "sg13g2_IOPadIOVss",
    ]
    assert config["RUN_CTS"] is False
    assert config["ERROR_ON_SYNTH_CHECKS"] is False
    assert config["EXTRA_EXCLUDED_CELLS"] == ["sg13g2_IOPad*"]
    assert config["VDD_NETS"] == ["VDD"]
    assert config["GND_NETS"] == ["VSS"]
    assert config["PAD_CFG"].endswith("physical/librelane/tiny/pad_cfg.tcl")
    assert config["PDN_ENABLE_PINS"] is True
    assert config["ERROR_ON_PDN_VIOLATIONS"] is True
    assert config["STA_EXTRA_CORNER_TCL_FILE"].endswith(
        "physical/librelane/tiny/sta_report_limit.tcl"
    )
    assert config["PAD_BONDPAD_NAME"] == "bondpad_70x70"
    assert set(config["MACROS"]) == {"RM_IHPSG13_1P_1024x32_c2_bm_bist"}


def test_chip_config_covers_every_onchip_sram_and_crypto_bank(tmp_path: Path) -> None:
    module = load_module(
        "retrosoc_tiny_librelane_sram_config", FLOW_ROOT / "scripts/generate_chip_config.py"
    )
    config = module.build_config(chip_arguments(tmp_path))

    macro = config["MACROS"]["RM_IHPSG13_1P_1024x32_c2_bm_bist"]
    instances = macro["instances"]
    assert len(instances) == 38
    main_srams = module.sram_instances(128)
    assert len(main_srams) == 32
    for name, (location, orientation) in main_srams.items():
        assert instances[name] == {"location": location, "orientation": orientation}
    for index in range(6):
        name = f"u_soc.u_crypto.u_storage.gen_bank[{index}].gen_macro.u_sram.u_mem"
        assert instances[name] == {"location": [400 + 480 * index, 2700], "orientation": "N"}

    rectangles = []
    for instance in instances.values():
        x, y = instance["location"]
        assert 365 <= x and 365 <= y
        assert x + 416.64 <= 6535 and y + 336.46 <= 6535
        assert y * 100 % 42 in (0, 24)
        assert instance["orientation"] == "N"
        rectangles.append((x, y, x + 416.64, y + 336.46))
    for index, first in enumerate(rectangles):
        for second in rectangles[index + 1:]:
            assert (
                first[2] <= second[0]
                or second[2] <= first[0]
                or first[3] <= second[1]
                or second[3] <= first[1]
            )

    connections = config["PDN_MACRO_CONNECTIONS"]
    assert len(connections) == 76
    assert len(set(connections)) == 76
    assert sum(connection.endswith("VDDARRAY! VSS!") for connection in connections) == 38
    assert sum(connection.endswith("VDD! VSS!") for connection in connections) == 38
    assert any(
        "gen_bank.*0.*\\.u_ram" in connection
        for connection in connections
    )
    blackboxes = (FLOW_ROOT / "sram_blackboxes.vh").read_text(encoding="utf-8")
    assert "module RM_IHPSG13_1P_1024x32_c2_bm_bist" in blackboxes
    assert "RM_IHPSG13_1P_4096x16_c3_bm_bist" not in blackboxes


def test_chip_config_without_macro_binding_has_no_macro_connections(tmp_path: Path) -> None:
    module = load_module(
        "retrosoc_tiny_librelane_no_macro_config", FLOW_ROOT / "scripts/generate_chip_config.py"
    )
    arguments = chip_arguments(tmp_path)
    arguments.have_sram_macro = False

    config = module.build_config(arguments)

    assert config["MACROS"] == {}
    assert config["PDN_MACRO_CONNECTIONS"] == []


def test_chip_sdc_is_pad_aware_and_does_not_false_path_all_io() -> None:
    module = load_module(
        "retrosoc_tiny_librelane_sdc", FLOW_ROOT / "scripts/generate_sdc.py"
    )
    arguments = SimpleNamespace(
        domains=DOMAINS,
        pin_map=PIN_MAP,
        ext_clk_hz=24_000_000,
    )
    sdc = module.render(arguments)

    assert "u_extclk_i_pad.u_sg13g2_IOPadIn/p2c" in sdc
    assert "u_jtag_tck_i_pad.u_sg13g2_IOPadIn/p2c" in sdc
    assert "u_clock_buffer.u_sg13g2_buf_1/X" in sdc
    assert "create_clock -name clk_external -period 41.6666666667" in sdc
    assert "create_clock -name clk_jtag -period 100" in sdc
    assert "create_generated_clock -name clk_system" in sdc
    assert "set_clock_groups -name retrosoc_async -asynchronous" in sdc
    assert "-group [get_clocks {clk_external clk_system}]" in sdc
    assert "-group [get_clocks {clk_jtag}]" in sdc
    assert "set_input_delay -max" in sdc
    assert "set_output_delay -max" in sdc
    assert "set_false_path -from $reset_ext_rst_n_i_pad" in sdc
    assert "set_false_path -from $reset_jtag_trst_n_i_pad" in sdc
    assert "set_false_path -from [all_inputs]" not in sdc
    assert "set_false_path -to [all_outputs]" not in sdc
    assert "clk_pixel" not in sdc


@pytest.mark.parametrize("profile", ["default", "camera"])
def test_camera_io_clock_scenario(profile: str, tmp_path: Path) -> None:
    module = load_module("tiny_sdc_scenario", FLOW_ROOT / "scripts/generate_sdc.py")
    sdc = module.render(SimpleNamespace(domains=DOMAINS, pin_map=PIN_MAP,
                                       ext_clk_hz=24_000_000, io_profile=profile))
    groups = {name: set(ports.split()) for name, ports in re.findall(
        r"set (\w+_(?:inputs|outputs)) \[get_ports \{([^}]*)\}\]", sdc)}
    camera = {f"gpio_{pin}_io_pad" for pin in (*range(12, 20), 21, 22)}
    config_module = load_module("tiny_config_scenario", FLOW_ROOT / "scripts/generate_chip_config.py")
    arguments = chip_arguments(tmp_path)
    arguments.io_profile = profile
    config = config_module.build_config(arguments)
    if profile == "camera":
        assert groups["pixel_inputs"] == camera
        assert not camera & groups["external_inputs"]
        assert not camera & groups["external_outputs"]
        assert "gpio_20_io_pad" not in groups["external_inputs"]
        assert "gpio_20_io_pad" not in groups["external_outputs"]
        assert "set_input_delay -min 0 -clock clk_pixel $pixel_inputs" in sdc
        assert "set_input_delay -max 16.6666666666 -clock clk_pixel $pixel_inputs" in sdc
        assert "-group [get_clocks {clk_pixel}]" in sdc
        assert config["CLOCK_PORT"] == ["extclk_i_pad", "jtag_tck_i_pad", "gpio_20_io_pad"]
    else:
        assert "pixel_inputs" not in groups
        assert camera | {"gpio_20_io_pad"} <= groups["external_inputs"]
        assert camera | {"gpio_20_io_pad"} <= groups["external_outputs"]
        assert "clk_pixel" not in sdc
        assert config["CLOCK_PORT"] == ["extclk_i_pad", "jtag_tck_i_pad"]
    assert "gpio_23_io_pad" in groups["external_outputs"]


def test_camera_io_profile_rejects_unknown_value(tmp_path: Path) -> None:
    module = load_module("tiny_sdc_bad_scenario", FLOW_ROOT / "scripts/generate_sdc.py")
    with pytest.raises(ValueError, match="IO profile"):
        module.render(SimpleNamespace(io_profile="both"))
    module = load_module("tiny_config_bad_scenario", FLOW_ROOT / "scripts/generate_chip_config.py")
    arguments = chip_arguments(tmp_path)
    arguments.io_profile = "both"
    with pytest.raises(ValueError, match="IO profile"):
        module.build_config(arguments)


@pytest.mark.parametrize("profile", ["default", "camera"])
def test_camera_make_scenario_isolated(profile: str) -> None:
    result = subprocess.run([
        "make", "--no-print-directory", "-n", "CONFIG=configs/ci/ihp130-tiny.mk",
        "SOC=TINY", "PDK=IHP130", "BUILD_TIMESTAMP=1999-12-31-23-59",
        f"LIBRELANE_IO_PROFILE={profile}", "librelane-package",
    ], cwd=ROOT, capture_output=True, text=True, check=False)
    assert result.returncode == 0, result.stdout + result.stderr
    directory = "chip-camera" if profile == "camera" else "chip"
    suffix = "-camera" if profile == "camera" else ""
    assert f"physical/librelane/tiny/{directory}/input/retrosoc_tiny_chip.sdc" in result.stdout
    assert f"librelane-chip{suffix}-manifest.json" in result.stdout
    assert f"--config LIBRELANE_IO_PROFILE={profile}" in result.stdout
    assert result.stdout.count(f"--io-profile {profile}") == 3


def test_tiny_flow_exposes_chip_target_only() -> None:
    makefile = (FLOW_ROOT / "Makefile").read_text(encoding="utf-8")
    top_makefile = (ROOT / "Makefile").read_text(encoding="utf-8")

    assert "librelane-chip:" in makefile
    assert "librelane-core:" not in makefile
    assert "--soc TINY" in makefile
    assert "--source-filelist-dir" in makefile
    assert re.search(r"ifeq \(\$\(SOC\),TINY\)\ninclude physical/librelane/tiny/Makefile", top_makefile)
    assert "include physical/librelane/mini/Makefile" in top_makefile
    doctor = (FLOW_ROOT / "scripts/doctor.py").read_text(encoding="utf-8")
    assert "EXPECTED_SIGNAL_PADS = 52" in doctor
    pad_cfg = (FLOW_ROOT / "pad_cfg.tcl").read_text(encoding="utf-8")
    assert "vdd sg13g2_IOPadVdd 8" in pad_cfg
    assert "iovss sg13g2_IOPadIOVss 8" in pad_cfg
    pdn = (FLOW_ROOT / "pdn_cfg.tcl").read_text(encoding="utf-8")
    assert "RM_IHPSG13_1P_1024x32_c2_bm_bist" in pdn
    assert "RM_IHPSG13_1P_4096x16_c3_bm_bist" not in pdn


def test_pad_cfg_reconciles_escaped_supply_instances_before_creating() -> None:
    pad_cfg = (FLOW_ROOT / "pad_cfg.tcl").read_text(encoding="utf-8")

    assert "set escaped_instance_name [format {%s_pads\\[%d\\].%s_pad} $kind $index $kind]" in pad_cfg
    assert "set escaped_instance \"NULL\"" in pad_cfg
    assert pad_cfg.count("foreach candidate [$db_block getInsts]") == 1
    assert "dict exists $escaped_supply_names $candidate_name" in pad_cfg
    assert "dict set escaped_supply_instances $candidate_name $candidate" in pad_cfg
    assert "dict get $escaped_supply_instances $escaped_instance_name" in pad_cfg
    assert "set canonical_instance [$db_block findInst $instance_name]" in pad_cfg
    assert 'if {$escaped_instance != "NULL" && $canonical_instance != "NULL"} {' in pad_cfg
    assert 'error "duplicate supply pad instances: $escaped_instance_name and $instance_name"' in pad_cfg
    assert "$escaped_instance rename $instance_name" in pad_cfg
    assert 'elseif {$canonical_instance == "NULL"} {' in pad_cfg
    assert "set temporary_name [format {__retrosoc_tiny_%s_supply_%d} $kind $index]" in pad_cfg
    assert "make_instance $temporary_name $master" in pad_cfg
    assert "$created_instance rename $instance_name" in pad_cfg
    assert 'error "failed to create supply pad: $instance_name"' in pad_cfg
    assert "delete_instance $escaped_instance_name" not in pad_cfg


def test_tiny_explicit_netgen_selection_requires_matching_complete_install() -> None:
    makefile = (FLOW_ROOT / "Makefile").read_text(encoding="utf-8")
    mini_makefile = (ROOT / "physical/librelane/mini/Makefile").read_text(encoding="utf-8")
    doctor = (FLOW_ROOT / "scripts/doctor.py").read_text(encoding="utf-8")

    assert "export PATH := $(abspath $(LIBRELANE_NETGEN_HOME))/bin:$(PATH)" in makefile
    assert "--netgen-home $(LIBRELANE_NETGEN_HOME)" in makefile
    assert "--config LIBRELANE_NETGEN_HOME=" in makefile
    assert "LIBRELANE_NETGEN_HOME" not in mini_makefile
    assert 'EXPECTED_NETGEN_VERSION = "1.5.325"' in doctor
    assert 'lock["sources"]["netgen_json_escape"]["revision"]' in doctor
    assert 'tcl_dir / "netgenexec"' in doctor
    assert 'tcl_dir / "tclnetgen.so"' in doctor


def test_netlist_attribute_filter_preserves_logic_and_required_pads(tmp_path: Path) -> None:
    module = load_module(
        "retrosoc_tiny_netlist_filter", FLOW_ROOT / "scripts/strip_netlist_attributes.py"
    )
    netlist = tmp_path / "retrosoc_tiny_asic.nl.v"
    report = tmp_path / "netlist-noattr.json"
    original = (
        "  (* top = 1'b1 *)\n"
        "module retrosoc_tiny_asic;\n"
        "  (* keep = 1'b1 *)\n"
        r"  sg13g2_IOPadIn \u_uart0_rx_i_pad.u_sg13g2_IOPadIn  (" + "\n"
        "    .p2c(s_uart0_rx), .pad(uart0_rx_i_pad)\n"
        "  );\n"
        r"  sg13g2_IOPadIn \u_uart1_rx_i_pad.u_sg13g2_IOPadIn  (" + "\n"
        "    .p2c(s_uart1_rx), .pad(uart1_rx_i_pad)\n"
        "  );\n"
        "endmodule\n"
    )
    netlist.write_text(original, encoding="utf-8")
    expected = "".join(
        line for line in original.splitlines(keepends=True)
        if not line.lstrip().startswith("(*")
    )

    result = module.strip_netlist_attributes(netlist, report)

    assert netlist.read_text(encoding="utf-8") == expected
    assert result["status"] == "passed"
    assert result["attributes_removed"] == 2
    assert result["input_sha256"] != result["output_sha256"]
    assert result["non_attribute_content"] == "preserved byte-for-byte"
    assert set(result["required_instances"]) == set(module.UART_RX_INSTANCES)
    assert report.is_file()


def test_netlist_attribute_filter_rejects_missing_pad_without_overwrite(tmp_path: Path) -> None:
    module = load_module(
        "retrosoc_tiny_netlist_filter_missing", FLOW_ROOT / "scripts/strip_netlist_attributes.py"
    )
    netlist = tmp_path / "retrosoc_tiny_asic.nl.v"
    original = (
        "  (* keep = 1'b1 *)\n"
        r"  sg13g2_IOPadIn \u_uart0_rx_i_pad.u_sg13g2_IOPadIn  (" + "\n"
        "    .p2c(s_uart0_rx), .pad(uart0_rx_i_pad)\n"
        "  );\n"
    )
    netlist.write_text(original, encoding="utf-8")

    with pytest.raises(ValueError, match="u_uart1_rx_i_pad"):
        module.strip_netlist_attributes(netlist, tmp_path / "report.json")

    assert netlist.read_text(encoding="utf-8") == original
    assert not (tmp_path / "report.json").exists()


def test_netlist_attribute_filter_rejects_incomplete_attribute(tmp_path: Path) -> None:
    module = load_module(
        "retrosoc_tiny_netlist_filter_incomplete", FLOW_ROOT / "scripts/strip_netlist_attributes.py"
    )
    netlist = tmp_path / "retrosoc_tiny_asic.nl.v"
    original = "  (* keep =\n    1'b1 *)\n"
    netlist.write_text(original, encoding="utf-8")

    with pytest.raises(ValueError, match="multiline or incomplete"):
        module.strip_netlist_attributes(netlist, tmp_path / "report.json")

    assert netlist.read_text(encoding="utf-8") == original


def test_tiny_flow_filters_only_final_netlist_attributes() -> None:
    makefile = (FLOW_ROOT / "Makefile").read_text(encoding="utf-8")
    synthesis = makefile.index("--to Yosys.Synthesis")
    filtering = makefile.index("strip_netlist_attributes.py")
    resume = makefile.index("--from Checker.YosysUnmappedCells")
    synthesis_recipe = makefile[makefile.index("librelane-chip:"):filtering]
    resume_recipe = makefile[filtering:makefile.index("@mkdir -p $(META_DIR)", filtering)]

    assert synthesis < filtering < resume
    assert "--overwrite" in synthesis_recipe
    assert "--overwrite" not in resume_recipe
    assert "--run-tag $(LIBRELANE_RUN_TAG) --from Checker.YosysUnmappedCells" in makefile
    assert "result-synthesis.json" in makefile
    assert "netlist-noattr.json" in makefile


@pytest.mark.parametrize("bad_line", [
    "  (* keep *) wire a; // (* explanation *)",
    "  (* keep *) wire a; (* dont_touch *)",
    "  (* keep *) (* dont_touch *)",
    "  wire a; (* keep *)",
    "  /* comment */ (* keep *)",
    "  wire a; (* keep *) (* dont_touch *)",
])
def test_netlist_attribute_filter_rejects_mixed_lines(tmp_path: Path, bad_line: str) -> None:
    module = load_module(
        "retrosoc_tiny_netlist_filter_mixed", FLOW_ROOT / "scripts/strip_netlist_attributes.py"
    )
    netlist = tmp_path / "retrosoc_tiny_asic.nl.v"
    original = "  (* top *)\n" + bad_line + "\n"
    netlist.write_text(original, encoding="utf-8")

    with pytest.raises(ValueError, match="mixed, multiline or incomplete"):
        module.strip_netlist_attributes(netlist, tmp_path / "report.json")

    assert netlist.read_text(encoding="utf-8") == original
    assert not (tmp_path / "report.json").exists()


@pytest.mark.parametrize("impostor", [
    r"// sg13g2_IOPadIn \u_uart1_rx_i_pad.u_sg13g2_IOPadIn  (",
    r"  sg13g2_IOPadIn \u_uart1_rx_i_pad.u_sg13g2_IOPadIn_suffix  (",
    r"  sg13g2_IOPadIn \u_uart1_rx_i_pad.u_sg13g2_IOPadIn(evil  (",
    "/*\n" + r"  sg13g2_IOPadIn \u_uart1_rx_i_pad.u_sg13g2_IOPadIn  (" + "\n*/",
])
def test_netlist_attribute_filter_rejects_instance_impostors(tmp_path: Path, impostor: str) -> None:
    module = load_module(
        "retrosoc_tiny_netlist_filter_impostor", FLOW_ROOT / "scripts/strip_netlist_attributes.py"
    )
    netlist = tmp_path / "retrosoc_tiny_asic.nl.v"
    original = (
        "  (* keep = 1'b1 *)\n"
        r"  sg13g2_IOPadIn \u_uart0_rx_i_pad.u_sg13g2_IOPadIn  (" + "\n"
        "    .p2c(s_uart0_rx), .pad(uart0_rx_i_pad)\n"
        "  );\n" + impostor + "\n"
    )
    netlist.write_text(original, encoding="utf-8")

    with pytest.raises(ValueError, match="u_uart1_rx_i_pad"):
        module.strip_netlist_attributes(netlist, tmp_path / "report.json")

    assert netlist.read_text(encoding="utf-8") == original
    assert not (tmp_path / "report.json").exists()


def write_package_config(run_root: Path, profile: str) -> None:
    clock_ports = ["extclk_i_pad", "jtag_tck_i_pad"]
    if profile == "camera":
        clock_ports.append("gpio_20_io_pad")
    (run_root / "config.json").write_text(
        json.dumps({"CLOCK_PORT": clock_ports}) + "\n", encoding="utf-8"
    )


def write_package_inputs(root: Path, profile: str) -> tuple[Path, Path, Path]:
    variant = root / "build/variant"
    suffix = "-camera" if profile == "camera" else ""
    run_root = variant / f"physical/librelane/tiny/chip{suffix}"
    output = run_root / "delivery.tar.gz"
    manifest = variant / f"meta/librelane-chip{suffix}-manifest.json"
    for path in (
        root / "dependencies/dependencies.lock.json",
        manifest,
        variant / f"meta/librelane-chip{suffix}-doctor.json",
        variant / f"meta/librelane-chip{suffix}.json",
        run_root / "config.json",
        run_root / "result.json",
        run_root / "result-synthesis.json",
        run_root / "netlist-noattr.json",
        run_root / "final/view.txt",
        run_root / "runs/current/state.txt",
    ):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("{}\n", encoding="utf-8")
    manifest.write_text(json.dumps(
        {"configuration": {"LIBRELANE_IO_PROFILE": profile}}
    ) + "\n", encoding="utf-8")
    write_package_config(run_root, profile)
    return variant, run_root, output


def run_package(
    module, monkeypatch, root: Path, variant: Path, run_root: Path, output: Path, profile: str
) -> int:
    arguments = [
        "package.py", "--root", str(root), "--variant-root", str(variant),
        "--run-root", str(run_root), "--output", str(output),
    ]
    if profile != "default":
        arguments.extend(["--io-profile", profile])
    monkeypatch.setattr("sys.argv", arguments)
    return module.main()


@pytest.mark.parametrize("profile", ["default", "camera"])
def test_package_includes_synthesis_and_filter_evidence(
    tmp_path: Path, monkeypatch, profile: str
) -> None:
    module = load_module(f"retrosoc_tiny_package_{profile}", FLOW_ROOT / "scripts/package.py")
    root = tmp_path / "root"
    variant, run_root, output = write_package_inputs(root, profile)

    assert run_package(module, monkeypatch, root, variant, run_root, output, profile) == 0

    with tarfile.open(output, "r:gz") as archive:
        names = set(archive.getnames())
        prefix = "retrosoc-tiny-ihp130-chip/evidence/"
        assert prefix + "result-synthesis.json" in names
        assert prefix + "netlist-noattr.json" in names
        manifest = json.load(archive.extractfile(prefix + "manifest.json"))
    assert manifest["configuration"]["LIBRELANE_IO_PROFILE"] == profile


def test_package_rejects_mismatched_io_profile(tmp_path: Path, monkeypatch) -> None:
    module = load_module("retrosoc_tiny_package_mismatch", FLOW_ROOT / "scripts/package.py")
    root = tmp_path / "root"
    variant, run_root, output = write_package_inputs(root, "camera")
    manifest = variant / "meta/librelane-chip-camera-manifest.json"
    manifest.write_text(json.dumps(
        {"configuration": {"LIBRELANE_IO_PROFILE": "default"}}
    ) + "\n", encoding="utf-8")
    monkeypatch.setattr("sys.argv", [
        "package.py", "--root", str(root), "--variant-root", str(variant),
        "--run-root", str(run_root), "--output", str(output),
        "--io-profile", "camera",
    ])

    with pytest.raises(SystemExit) as error:
        module.main()

    assert error.value.code == 2
    assert not output.exists()


@pytest.mark.parametrize("cli_profile,run_profile", [("camera", "default"), ("default", "camera")])
def test_package_rejects_mismatched_run_configuration(
    tmp_path: Path, monkeypatch, cli_profile: str, run_profile: str
) -> None:
    module = load_module(
        f"retrosoc_tiny_package_{cli_profile}_{run_profile}", FLOW_ROOT / "scripts/package.py"
    )
    root = tmp_path / "root"
    variant, run_root, output = write_package_inputs(root, cli_profile)
    write_package_config(run_root, run_profile)

    with pytest.raises(SystemExit) as error:
        run_package(module, monkeypatch, root, variant, run_root, output, cli_profile)

    assert error.value.code == 2
    assert not output.exists()


def test_chip_make_filters_the_current_run_netlist() -> None:
    result = subprocess.run([
        "make", "--no-print-directory", "-n", "CONFIG=configs/ci/ihp130-tiny.mk",
        "SOC=TINY", "BUILD_TIMESTAMP=2000-01-01-00-00", "librelane-chip",
    ], cwd=ROOT, capture_output=True, text=True, check=False)

    assert result.returncode == 0, result.stdout + result.stderr
    assert "runs/current/06-yosys-synthesis/retrosoc_tiny_asic.nl.v" in result.stdout
    assert "runs//06-yosys-synthesis" not in result.stdout
    assert "--to Yosys.Synthesis" in result.stdout
    assert "--from Checker.YosysUnmappedCells" in result.stdout
    for step in (
        "OpenROAD.STAMidPNR",
        "OpenROAD.STAMidPNR-1",
        "OpenROAD.STAMidPNR-2",
        "OpenROAD.STAMidPNR-3",
    ):
        assert len(re.findall(rf"--skip {re.escape(step)}(?=\s|$)", result.stdout)) == 2
    assert "--skip OpenROAD.STAPostPNR" not in result.stdout


@pytest.mark.parametrize("continued_line", [
    "    (* keep *)\\\n",
    "    text (* keep *) more\\\n",
])
def test_netlist_attribute_filter_preserves_continued_strings(
    tmp_path: Path, continued_line: str
) -> None:
    module = load_module(
        "retrosoc_tiny_netlist_filter_continued", FLOW_ROOT / "scripts/strip_netlist_attributes.py"
    )
    netlist = tmp_path / "retrosoc_tiny_asic.nl.v"
    original = (
        "  (* top *)\n"
        "module retrosoc_tiny_asic;\n"
        "  parameter string P = \"prefix\\\n"
        + continued_line
        + "    suffix\";\n"
        r"  sg13g2_IOPadIn \u_uart0_rx_i_pad.u_sg13g2_IOPadIn  (" + "\n"
        "    .p2c(s_uart0_rx), .pad(uart0_rx_i_pad)\n"
        "  );\n"
        r"  sg13g2_IOPadIn \u_uart1_rx_i_pad.u_sg13g2_IOPadIn  (" + "\n"
        "    .p2c(s_uart1_rx), .pad(uart1_rx_i_pad)\n"
        "  );\n"
        "endmodule\n"
    )
    netlist.write_text(original, encoding="utf-8")

    result = module.strip_netlist_attributes(netlist, tmp_path / "report.json")

    assert result["status"] == "passed"
    assert result["attributes_removed"] == 1
    assert netlist.read_text(encoding="utf-8") == original.replace("  (* top *)\n", "", 1)


def test_netlist_attribute_filter_ignores_instances_in_continued_strings(tmp_path: Path) -> None:
    module = load_module(
        "retrosoc_tiny_netlist_filter_string_instance", FLOW_ROOT / "scripts/strip_netlist_attributes.py"
    )
    netlist = tmp_path / "retrosoc_tiny_asic.nl.v"
    original = (
        "  (* keep *)\n"
        r"  sg13g2_IOPadIn \u_uart0_rx_i_pad.u_sg13g2_IOPadIn  (" + "\n"
        "    .p2c(s_uart0_rx), .pad(uart0_rx_i_pad)\n"
        "  );\n"
        "  parameter string P = \"prefix\\\n"
        r"    sg13g2_IOPadIn \u_uart1_rx_i_pad.u_sg13g2_IOPadIn  (" + "\\\n"
        "    suffix\";\n"
    )
    netlist.write_text(original, encoding="utf-8")

    with pytest.raises(ValueError, match="u_uart1_rx_i_pad"):
        module.strip_netlist_attributes(netlist, tmp_path / "report.json")

    assert netlist.read_text(encoding="utf-8") == original


def test_render_gds_script_requires_real_klayout_render_and_png_validation() -> None:
    script = (FLOW_ROOT / "scripts/render_gds.py").read_text(encoding="utf-8")
    guide = (FLOW_ROOT / "README.md").read_text(encoding="utf-8")

    assert "layout.cell(args.top)" in script
    assert "top_cell.bbox().empty()" in script
    assert "view.show_layout(layout, True)" in script
    assert "view.select_cell(top_cell.cell_index(), 0)" in script
    assert "view.zoom_fit()" in script
    assert "view.save_image(str(output), args.width, args.height)" in script
    assert "data.startswith(PNG_SIGNATURE)" in script
    assert 'data[12:16] != b"IHDR"' in script
    assert 'os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")' in script
    assert 'os.environ.get("TINY_GDS")' in script
    assert 'os.environ.get("TINY_RENDER_OUTPUT")' in script
    assert "validate_png_chunks" in script
    assert "image.pixel(x, y)" in script
    assert "different_pixels" in script
    assert "source_state_sha256" in script
    assert "klayout_version" in script
    assert "render_gds.py" in guide
    assert "diagnostic only and do not gate this artifact" in guide


def _render_module(monkeypatch):
    monkeypatch.setitem(sys.modules, "pya", SimpleNamespace(QImage=None, Layout=None, LayoutView=None))
    return load_module("tiny_render_gds", FLOW_ROOT / "scripts/render_gds.py")


def _png_chunk(kind: bytes, payload: bytes) -> bytes:
    return (
        struct.pack(">I", len(payload))
        + kind
        + payload
        + struct.pack(">I", zlib.crc32(kind + payload))
    )


def _write_valid_png(path: Path, width: int = 1, height: int = 1) -> Path:
    header = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    path.write_bytes(
        b"\x89PNG\r\n\x1a\n"
        + _png_chunk(b"IHDR", header)
        + _png_chunk(b"IDAT", zlib.compress(b""))
        + _png_chunk(b"IEND", b"")
    )
    return path


class _FakeImage:
    def __init__(self, pixels: list[list[int]], null: bool = False) -> None:
        self.pixels = pixels
        self.null = null

    def isNull(self) -> bool:
        return self.null

    def width(self) -> int:
        return len(self.pixels[0])

    def height(self) -> int:
        return len(self.pixels)

    def pixel(self, x: int, y: int) -> int:
        return self.pixels[y][x]


class _FakeCell:
    def __init__(self, empty: bool = False) -> None:
        self.empty = empty

    def cell_index(self) -> int:
        return 0

    def bbox(self):
        return SimpleNamespace(empty=lambda: self.empty)


class _FakeLayout:
    def __init__(self, cell) -> None:
        self.cell_value = cell

    def read(self, path: str) -> None:
        pass

    def cell(self, name: str):
        return self.cell_value


class _FakeView:
    def show_layout(self, layout, show: bool) -> None:
        pass

    def select_cell(self, cell_index: int, path_index: int) -> None:
        pass

    def zoom_fit(self) -> None:
        pass

    def save_image(self, path: str, width: int, height: int) -> None:
        _write_valid_png(Path(path), width, height)


def test_render_rejects_blank_png(monkeypatch, tmp_path: Path) -> None:
    module = _render_module(monkeypatch)
    image = _FakeImage([[0]])
    monkeypatch.setattr(module.pya, "QImage", lambda path: image)
    path = _write_valid_png(tmp_path / "blank.png")

    with pytest.raises(ValueError, match="uniform or blank"):
        module.validate_png(path, 1, 1)


def test_render_rejects_corrupt_png(monkeypatch, tmp_path: Path) -> None:
    module = _render_module(monkeypatch)
    image = _FakeImage([[0]], null=True)
    monkeypatch.setattr(module.pya, "QImage", lambda path: image)
    path = _write_valid_png(tmp_path / "corrupt.png")

    with pytest.raises(ValueError, match="cannot decode"):
        module.validate_png(path, 1, 1)


def test_render_rejects_png_crc_mismatch(monkeypatch, tmp_path: Path) -> None:
    module = _render_module(monkeypatch)
    path = _write_valid_png(tmp_path / "crc.png")
    data = bytearray(path.read_bytes())
    data[-1] ^= 1
    path.write_bytes(data)

    with pytest.raises(ValueError, match="CRC mismatch"):
        module.validate_png_chunks(path.read_bytes())


def test_render_rejects_missing_top_and_empty_geometry(monkeypatch, tmp_path: Path) -> None:
    module = _render_module(monkeypatch)
    gds = tmp_path / "input.gds"
    gds.write_bytes(b"gds")
    for cell, message in ((None, "top cell is missing"), (_FakeCell(empty=True), "no geometry")):
        monkeypatch.setattr(module.pya, "Layout", lambda: _FakeLayout(cell))
        monkeypatch.setattr(sys, "argv", [
            "render_gds.py", "--gds", str(gds), "--output", str(tmp_path / "out.png"), "--synthetic",
        ])
        with pytest.raises(ValueError, match=message):
            module.main()


def _source_bound_render_fixture(
    tmp_path: Path,
    started_at: str = "2000-01-01T00:00:00+00:00",
    finished_at: str = "2000-01-01T00:01:00+00:00",
) -> tuple[str, Path, Path, Path]:
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    (tmp_path / "input.txt").write_text("source\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(tmp_path), "add", "input.txt"], check=True)
    subprocess.run([
        "git", "-C", str(tmp_path), "-c", "user.name=Test", "-c", "user.email=test@example.com",
        "commit", "-qm", "source",
    ], check=True)
    revision = subprocess.check_output(["git", "-C", str(tmp_path), "rev-parse", "HEAD"], text=True).strip()
    run_result = tmp_path / "result.json"
    run_result.write_text(json.dumps({
        "cwd": str(tmp_path),
        "source_revision": revision,
        "source_dirty": False,
        "source_state_sha256": "source-state",
        "command": ["librelane", "test"],
        "status": "failed",
        "started_at": started_at,
        "finished_at": finished_at,
    }), encoding="utf-8")
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps({"repository": {"commit": revision, "dirty": False}}), encoding="utf-8")
    gds = tmp_path / "chip.gds"
    gds.write_bytes(b"gds")
    return revision, run_result, manifest, gds


def _render_identity_arguments(run_result: Path, manifest: Path, source_root: Path) -> SimpleNamespace:
    return SimpleNamespace(
        synthetic=False,
        run_result=run_result,
        manifest=manifest,
        source_revision=None,
        source_root=source_root,
    )


def test_render_rejects_stale_gds(monkeypatch, tmp_path: Path) -> None:
    module = _render_module(monkeypatch)
    _, run_result, manifest, gds = _source_bound_render_fixture(tmp_path)
    stale_mtime = datetime.fromisoformat("1999-12-31T23:59:59+00:00").timestamp()
    os.utime(gds, (stale_mtime, stale_mtime))

    with pytest.raises(ValueError, match="GDS predates run"):
        module.source_identity(_render_identity_arguments(run_result, manifest, tmp_path), gds)


def test_render_rejects_stale_run_result(monkeypatch, tmp_path: Path) -> None:
    module = _render_module(monkeypatch)
    _, run_result, manifest, gds = _source_bound_render_fixture(tmp_path)
    stale_mtime = datetime.fromisoformat("1999-12-31T23:59:59+00:00").timestamp()
    os.utime(run_result, (stale_mtime, stale_mtime))

    with pytest.raises(ValueError, match="run result predates run"):
        module.source_identity(_render_identity_arguments(run_result, manifest, tmp_path), gds)


def test_render_binds_real_run_source_identity(monkeypatch, tmp_path: Path) -> None:
    module = _render_module(monkeypatch)
    revision, run_result, manifest, gds = _source_bound_render_fixture(tmp_path)
    output = tmp_path / "chip.png"
    view = _FakeView()
    monkeypatch.setattr(module.pya, "Layout", lambda: _FakeLayout(_FakeCell()))
    monkeypatch.setattr(module.pya, "LayoutView", lambda: view)
    monkeypatch.setattr(module.pya, "QImage", lambda path: _FakeImage([[0, 1]]))
    real_check_output = subprocess.check_output

    def fake_check_output(command, **kwargs):
        if command == ["klayout", "-v"]:
            return "KLayout test"
        return real_check_output(command, **kwargs)

    monkeypatch.setattr(module.subprocess, "check_output", fake_check_output)
    monkeypatch.setattr(sys, "argv", [
        "render_gds.py", "--gds", str(gds), "--output", str(output),
        "--width", "2", "--height", "1", "--run-result", str(run_result),
        "--manifest", str(manifest), "--source-root", str(tmp_path),
    ])
    module.main()
    result = json.loads(output.with_suffix(".json").read_text(encoding="utf-8"))

    assert result["source_revision"] == revision
    assert result["source_dirty"] is False
    assert result["source_bound"] is True
    assert result["actual_tiny_acceptance"] is True
    assert result["source_state_sha256"] == "source-state"
    assert result["run_result_command"] == ["librelane", "test"]
    assert result["run_started_at"] == "2000-01-01T00:00:00+00:00"
    assert result["run_finished_at"] == "2000-01-01T00:01:00+00:00"
    assert result["run_result_mtime"].endswith("+00:00")
    assert result["gds_mtime"].endswith("+00:00")
    assert len(result["gds_sha256"]) == 64
    assert len(result["png_sha256"]) == 64
    assert result["klayout_version"] == "KLayout test"
    assert result["pixel_validation"]["different_pixels"] == 1
    assert result["pixel_validation"]["chunk_crc_validated"] is True
    assert result["run_result_status"] == "failed"
