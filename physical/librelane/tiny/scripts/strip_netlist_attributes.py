#!/usr/bin/env python3
"""Remove final-netlist attributes without changing any other netlist bytes."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
from scripts.setup_helpers import atomic_write  # noqa: E402

UART_RX_INSTANCES = (
    r"sg13g2_IOPadIn \u_uart0_rx_i_pad.u_sg13g2_IOPadIn",
    r"sg13g2_IOPadIn \u_uart1_rx_i_pad.u_sg13g2_IOPadIn",
)


def is_pure_attribute_line(line: str) -> bool:
    text = line.strip()
    if not text.startswith("(*"):
        return False
    in_string = False
    in_block_comment = False
    escaped = False
    index = 2
    while index < len(text):
        char = text[index]
        pair = text[index:index + 2]
        if in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
            index += 1
            continue
        if in_block_comment:
            if pair == "*/":
                in_block_comment = False
                index += 2
            else:
                index += 1
            continue
        if pair == "*)":
            return not text[index + 2:].strip()
        if pair == "//":
            return False
        if pair == "/*":
            in_block_comment = True
            index += 2
            continue
        if char == '"':
            in_string = True
        index += 1
    return False


def has_string_continuation(line: str) -> bool:
    if not line.endswith("\n"):
        return False
    content = line[:-1].removesuffix("\r")
    backslashes = 0
    for char in reversed(content):
        if char != "\\":
            break
        backslashes += 1
    return backslashes % 2 == 1


def visible_code(line: str, in_block_comment: bool, in_string: bool) -> tuple[str, bool, bool, bool]:
    if not in_block_comment and not in_string and all(
        token not in line for token in ("//", "/*", "(*", '"')
    ):
        return line, False, False, False
    result: list[str] = []
    in_attribute = False
    escaped = False
    index = 0
    while index < len(line):
        char = line[index]
        pair = line[index:index + 2]
        if in_block_comment:
            if pair == "*/":
                in_block_comment = False
                result.append(" ")
                index += 2
            else:
                index += 1
            continue
        if in_string:
            result.append(char)
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
            index += 1
            continue
        if pair == "//":
            break
        if pair == "/*":
            in_block_comment = True
            result.append(" ")
            index += 2
            continue
        if pair == "(*":
            in_attribute = True
        if char == '"':
            in_string = True
        result.append(char)
        index += 1
    if in_string and not has_string_continuation(line):
        raise ValueError("unterminated string literal without backslash-newline continuation")
    return "".join(result), in_block_comment, in_attribute, in_string


def instance_pattern(requirement: str) -> re.Pattern[str]:
    cell_type, separator, instance = requirement.partition(" ")
    if not separator or not cell_type or not instance:
        raise ValueError(f"invalid required cell instance: {requirement}")
    terminator = r"\s+\(" if instance.startswith("\\") else r"\s*\("
    return re.compile(r"^\s*" + re.escape(cell_type) + r"\s+" + re.escape(instance) + terminator)


def strip_netlist_attributes(
    netlist: Path, report: Path, required_instances: tuple[str, ...] = UART_RX_INSTANCES
) -> dict[str, object]:
    patterns = tuple((item, instance_pattern(item)) for item in required_instances)
    cell_types = {item.partition(" ")[0] for item in required_instances}
    temporary = netlist.with_name(netlist.name + ".noattr.tmp")
    input_hash = hashlib.sha256()
    output_hash = hashlib.sha256()
    found: set[str] = set()
    attributes = 0
    input_bytes = 0
    output_bytes = 0
    in_block_comment = False
    in_string = False
    try:
        with netlist.open("r", encoding="utf-8", newline="") as reader, temporary.open(
            "w", encoding="utf-8", newline=""
        ) as writer:
            for line in reader:
                encoded = line.encode("utf-8")
                input_hash.update(encoded)
                input_bytes += len(encoded)
                stripped = line.lstrip()
                if not in_block_comment and not in_string and stripped.startswith("(*"):
                    if not is_pure_attribute_line(line):
                        raise ValueError("mixed, multiline or incomplete Verilog attributes are unsupported")
                    attributes += 1
                    continue
                continued_string = in_string
                code, in_block_comment, has_attribute, in_string = visible_code(
                    line, in_block_comment, in_string
                )
                if has_attribute:
                    raise ValueError("mixed, multiline or incomplete Verilog attributes are unsupported")
                if not continued_string and any(cell_type in code for cell_type in cell_types):
                    for instance, pattern in patterns:
                        if pattern.search(code):
                            found.add(instance)
                writer.write(line)
                output_hash.update(encoded)
                output_bytes += len(encoded)
        if in_block_comment:
            raise ValueError("unterminated block comment in netlist")
        if in_string:
            raise ValueError("unterminated continued string literal in netlist")
        missing = sorted(set(required_instances) - found)
        if missing:
            raise ValueError(f"required netlist instances are missing: {', '.join(missing)}")
        if attributes == 0:
            raise ValueError("input netlist has no attributes; refusing to mask an intermediate noattr run")
        os.replace(temporary, netlist)
    except Exception:
        temporary.unlink(missing_ok=True)
        raise
    result: dict[str, object] = {
        "schema_version": 1,
        "status": "passed",
        "netlist": str(netlist.resolve()),
        "input_sha256": input_hash.hexdigest(),
        "output_sha256": output_hash.hexdigest(),
        "input_bytes": input_bytes,
        "output_bytes": output_bytes,
        "attributes_removed": attributes,
        "required_instances": sorted(found),
        "non_attribute_content": "preserved byte-for-byte",
    }
    atomic_write(report, json.dumps(result, indent=2, sort_keys=True) + "\n")
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--netlist", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--require-instance", action="append")
    args = parser.parse_args()
    try:
        required = tuple(args.require_instance) if args.require_instance else UART_RX_INSTANCES
        result = strip_netlist_attributes(args.netlist, args.report, required)
    except (OSError, ValueError) as error:
        print(f"Tiny netlist attribute filter: {error}", file=sys.stderr)
        return 1
    print(f"Tiny netlist attribute filter: PASS ({result['attributes_removed']} removed; {args.report})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
