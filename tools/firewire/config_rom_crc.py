#!/usr/bin/env python3
"""Check saved IEEE 1212 ROMs offline; never open a scanner or a device node."""

import argparse
import binascii
import json
from pathlib import Path
import re
import stat
import sys

MAX_ROM_BYTES = 1024
LINE = re.compile(r"\b(READ|WRITE) CONFIG ROM ([0-9a-fA-F]{2,8}):\s*(.*)")


def parse_log(text, direction="READ", snapshot=-1):
    """Return one snapshot only. Missing/redacted quadlets remain unknown."""
    snapshots = []
    current = None
    for line in text.splitlines():
        match = LINE.search(line)
        if not match or match[1] != direction:
            continue
        address = int(match[2], 16)
        if address % 4 or not 0 <= address < MAX_ROM_BYTES:
            raise ValueError("unaligned or out-of-range ROM offset")
        if address == 0:
            current = {}
            snapshots.append(current)
        if current is None:
            raise ValueError("snapshot starts without offset 00")
        if address in current:
            raise ValueError("duplicate offset within one snapshot")
        payload = match[3].strip()
        value = re.fullmatch(r"([0-9a-fA-F]{8})(?:\s+done)?", payload)
        if value:
            current[address] = int(value[1], 16)
        elif payload.startswith("[") and "]" in payload:
            current[address] = None
        else:
            raise ValueError("unrecognized ROM value at offset 0x%02X" % address)
    if not snapshots:
        raise ValueError("no %s CONFIG ROM snapshots found" % direction)
    try:
        selected = snapshots[snapshot]
    except IndexError as exc:
        raise ValueError("snapshot index out of range") from exc
    actual = snapshot if snapshot >= 0 else len(snapshots) + snapshot
    return selected, {"direction": direction, "snapshot_index": actual,
                      "snapshot_count": len(snapshots)}


def parse_binary(data):
    """A saved host config_rom is a sequence of big-endian quadlets."""
    if not data or len(data) % 4 or len(data) > MAX_ROM_BYTES:
        raise ValueError("binary ROM must contain 4..1024 bytes, multiple of 4")
    return {i: int.from_bytes(data[i:i + 4], "big")
            for i in range(0, len(data), 4)}


def inspect_rom(words):
    header = words.get(0)
    if header is None:
        raise ValueError("missing ROM header")
    info_length = header >> 24
    if info_length < 4:
        raise ValueError("minimal/non-1394 ROM layout is unsupported")
    root = 4 * (info_length + 1)
    pending = [(0, "bus-info"), (root, "directory")]
    visited = set()
    blocks = []
    while pending:
        address, kind = pending.pop(0)
        if address in visited:
            continue
        visited.add(address)
        item = {"offset": "0x%02X" % address, "kind": kind}
        block_header = words.get(address)
        if block_header is None:
            item["status"] = "incomplete"
            item["missing_offsets"] = ["0x%02X" % address]
            blocks.append(item)
            continue
        length = ((block_header >> 16) & 0xFF if kind == "bus-info"
                  else block_header >> 16)
        if address < 0 or address + 4 * (length + 1) > MAX_ROM_BYTES:
            item["status"] = "invalid"
            item["reason"] = "block extends beyond the 1024-byte ROM window"
            blocks.append(item)
            continue
        item["length_quadlets"] = length
        item["stored_crc"] = "%04X" % (block_header & 0xFFFF)
        covered = list(range(address + 4, address + 4 * (length + 1), 4))
        missing = [offset for offset in covered if words.get(offset) is None]
        if missing:
            item["status"] = "incomplete"
            item["missing_offsets"] = ["0x%02X" % offset for offset in missing]
        else:
            data = b"".join(words[offset].to_bytes(4, "big") for offset in covered)
            crc = binascii.crc_hqx(data, 0)
            item["computed_crc"] = "%04X" % crc
            item["status"] = "ok" if crc == block_header & 0xFFFF else "mismatch"
        blocks.append(item)
        if kind != "directory":
            continue
        for offset in covered:
            entry = words.get(offset)
            if entry is None or entry >> 30 not in (2, 3):
                continue
            target = offset + 4 * (entry & 0xFFFFFF)
            child_kind = "leaf" if entry >> 30 == 2 else "directory"
            if not 0 <= target < MAX_ROM_BYTES:
                blocks.append({"offset": "0x%X" % target, "kind": child_kind,
                               "status": "invalid", "reason": "pointer outside ROM window"})
            else:
                pending.append((target, child_kind))
    return blocks


def exit_code(blocks):
    statuses = {block["status"] for block in blocks}
    if "invalid" in statuses:
        return 3
    if "mismatch" in statuses:
        return 1
    return 2 if "incomplete" in statuses else 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path, help="saved regular file, not a device/sysfs path")
    parser.add_argument("--format", choices=("log", "binary"), default="log")
    parser.add_argument("--direction", choices=("READ", "WRITE"), default="READ")
    parser.add_argument("--snapshot", type=int, default=-1,
                        help="zero-based index; default -1 selects the last snapshot")
    args = parser.parse_args(argv)
    try:
        # Reject special files and live sysfs input. Analyze an ordinary saved copy.
        resolved = args.file.resolve()
        if str(resolved).startswith(("/dev/", "/sys/", "/proc/")):
            raise ValueError("use a saved regular file, not a live system/device path")
        if not stat.S_ISREG(resolved.stat().st_mode):
            raise ValueError("input is not a regular file")
        if args.format == "binary":
            words = parse_binary(resolved.read_bytes())
            metadata = {"format": "binary", "byte_order": "big-endian"}
        else:
            words, metadata = parse_log(resolved.read_text(encoding="utf-8"),
                                        args.direction, args.snapshot)
        blocks = inspect_rom(words)
        print(json.dumps({"input": metadata, "blocks": blocks}, indent=2))
        return exit_code(blocks)
    except (OSError, UnicodeError, ValueError) as exc:
        print("Input error: %s" % exc, file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
