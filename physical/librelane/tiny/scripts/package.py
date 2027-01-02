#!/usr/bin/env python3
"""Create a checksummed Tiny LibreLane implementation delivery archive."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import tarfile
import tempfile
from pathlib import Path


def hash_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        while block := source.read(1024 * 1024):
            digest.update(block)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--variant-root", type=Path, required=True)
    parser.add_argument("--run-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--io-profile", choices=("default", "camera"), default="default")
    args = parser.parse_args()
    root = args.root.resolve()
    variant_root = args.variant_root.resolve()
    run_root = args.run_root.resolve()
    suffix = "-camera" if args.io_profile == "camera" else ""
    manifest_path = variant_root / f"meta/librelane-chip{suffix}-manifest.json"
    doctor_path = variant_root / f"meta/librelane-chip{suffix}-doctor.json"
    result_path = variant_root / f"meta/librelane-chip{suffix}.json"
    config_path = run_root / "config.json"
    required = (
        config_path,
        run_root / "result.json",
        run_root / "result-synthesis.json",
        run_root / "netlist-noattr.json",
        run_root / "final",
        run_root / "runs/current",
        manifest_path,
        doctor_path,
        result_path,
        root / "dependencies/dependencies.lock.json",
    )
    missing = [str(path) for path in required if not path.exists()]
    if missing:
        parser.error("missing LibreLane delivery input(s): " + ", ".join(missing))

    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        parser.error(f"failed to read LibreLane manifest: {error}")
    configuration = manifest.get("configuration") if isinstance(manifest, dict) else None
    selected_profile = (
        configuration.get("LIBRELANE_IO_PROFILE") if isinstance(configuration, dict) else None
    )
    if selected_profile != args.io_profile:
        parser.error(f"LibreLane IO profile mismatch in {manifest_path}: expected {args.io_profile}")

    try:
        chip_config = json.loads(config_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        parser.error(f"failed to read LibreLane chip configuration: {error}")
    expected_clock_ports = ["extclk_i_pad", "jtag_tck_i_pad"]
    if args.io_profile == "camera":
        expected_clock_ports.append("gpio_20_io_pad")
    actual_clock_ports = chip_config.get("CLOCK_PORT") if isinstance(chip_config, dict) else None
    if actual_clock_ports != expected_clock_ports:
        parser.error(f"LibreLane IO profile mismatch in {config_path}: unexpected CLOCK_PORT")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="retrosoc-librelane-package-") as temporary:
        staging = Path(temporary) / "retrosoc-tiny-ihp130-chip"
        shutil.copytree(run_root / "final", staging / "final")
        shutil.copytree(run_root / "runs/current", staging / "evidence/run")
        shutil.copy2(run_root / "config.json", staging / "evidence/config.json")
        shutil.copy2(run_root / "result.json", staging / "evidence/result.json")
        shutil.copy2(run_root / "result-synthesis.json", staging / "evidence/result-synthesis.json")
        shutil.copy2(run_root / "netlist-noattr.json", staging / "evidence/netlist-noattr.json")
        shutil.copy2(manifest_path, staging / "evidence/manifest.json")
        shutil.copy2(doctor_path, staging / "evidence/librelane-doctor.json")
        shutil.copy2(result_path, staging / "evidence/librelane-chip.json")
        shutil.copy2(
            root / "dependencies/dependencies.lock.json",
            staging / "evidence/dependencies.lock.json",
        )
        files = sorted(path for path in staging.rglob("*") if path.is_file())
        sums = "\n".join(f"{hash_file(path)}  {path.relative_to(staging)}" for path in files)
        (staging / "SHA256SUMS").write_text(sums + "\n", encoding="utf-8")
        with tarfile.open(args.output, "w:gz") as archive:
            archive.add(staging, arcname=staging.name)
    print(f"created LibreLane delivery: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
