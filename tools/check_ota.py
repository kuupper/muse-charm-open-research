"""Screen a local Android OTA ZIP or standalone metadata / metadata.pb file.

All output is untrusted. This tool reads claims from metadata and a version 2
payload manifest. It never extracts images, checks signatures or installs files.
"""

import argparse
import csv
import json
import os
from pathlib import Path
import re
import stat
import struct
import zipfile
import zlib

NAME = "META-INF/com/android/metadata"
MAX_METADATA = 1024 * 1024
MAX_MANIFEST = 24 * 1024 * 1024
# The packed number is a search hypothesis. The dotted form is a display label.
BUILD_HINTS = {"20000.4700.5520", "200000047005520"}
TOKEN = re.compile(r"[A-Za-z0-9._,+-]{1,128}")
FINGERPRINT = re.compile(
    r"[\w.,+-]+/[\w.,+-]+/([\w.,+-]+):[\w.,+-]+/[\w.,+-]+/([\w.,+-]+):[\w.,+:/-]+",
    re.ASCII,
)


def require(condition):
    if not condition:
        raise ValueError("Malformed, ambiguous or unsupported metadata")


def capacities():
    path = Path(__file__).resolve().parents[1] / "data" / "partitions.csv"
    limits = {}
    with path.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            name = row["reported_name"]
            size = int(row["reported_bytes"])
            require(name not in limits and size > 0)
            limits[name] = size
    # A/B manifests normally use a single logical name for both slot targets.
    for name in list(limits):
        if name.endswith("_a") and name[:-2] + "_b" in limits:
            base = name[:-2]
            require(base not in limits)
            limits[base] = min(limits[name], limits[base + "_b"])
    return limits


def fields(data):
    """Walk a bounded protobuf message, skipping unsupported fixed-width values."""
    require(isinstance(data, bytes))
    pos = 0

    def varint():
        nonlocal pos
        result = 0
        for shift in range(0, 70, 7):
            require(pos < len(data))
            byte = data[pos]
            pos += 1
            require(shift < 63 or byte <= 1)
            result |= (byte & 127) << shift
            if byte < 128:
                return result
        raise ValueError("Excessive varint length")

    count = 0
    while pos < len(data):
        count += 1
        require(count <= 65536)
        tag = varint()
        number, kind = tag >> 3, tag & 7
        require(0 < number < 2**29 and kind in (0, 1, 2, 5))
        if kind == 0:
            yield number, varint()
        else:
            length = varint() if kind == 2 else (8 if kind == 1 else 4)
            end = pos + length
            require(end <= len(data))
            yield number, data[pos:end] if kind == 2 else None
            pos = end


def select(data, schema):
    """Read singular fields. Reject competing claims and unexpected wire types."""
    result = {}
    for tag, value in fields(data):
        if tag in schema:
            require(tag not in result and isinstance(value, schema[tag]))
            result[tag] = value
    return result


def binary_metadata(data):
    # Android ota_metadata.proto, OtaMetadata.precondition / postcondition.
    for tag, message in select(data, {5: bytes, 6: bytes}).items():
        values = {}
        for field, value in fields(message):
            if field in (1, 2, 3):
                require(isinstance(value, bytes) and len(value) <= 512)
                key = {1: "device", 2: "build", 3: "build-incremental"}[field]
                values.setdefault(key, []).append(value.decode("ascii"))
        for key, items in values.items():
            yield ("source" if tag == 5 else "destination"), key, items


def text_metadata(data):
    # pre-device is an applicability list. AOSP need not write post-device.
    for line in data.decode("utf-8").splitlines():
        key, sep, value = line.partition("=")
        prefix, _, field = key.partition("-")
        if prefix in ("pre", "post") and field in ("device", "build", "build-incremental"):
            require(sep and value.count("|") < 64)
            yield ("source" if prefix == "pre" else "destination"), field, value.split("|")


def reconcile(items):
    states = {"source": {}, "destination": {}}
    for name, data in items.items():
        require(0 < len(data) <= MAX_METADATA)
        reader = binary_metadata if name.endswith(".pb") else text_metadata
        seen = set()
        for side, key, values in reader(data):
            require((side, key) not in seen)
            seen.add((side, key))
            require(0 < len(values) <= 64 and len(set(values)) == len(values))
            if key == "build":
                require(all(len(s) <= 512 and FINGERPRINT.fullmatch(s) for s in values))
            else:
                require(all(TOKEN.fullmatch(s) for s in values))
            if key == "build-incremental":
                require(len(values) == 1)
            # The text and protobuf records may overlap. Shared fields must agree.
            items_sorted = sorted(values)
            require(states[side].setdefault(key, items_sorted) == items_sorted)
        require(seen)
    require(items)
    return states


def identity(state):
    devices = set(state.get("device", []))
    increments = set(state.get("build-incremental", []))
    builds = {fp: FINGERPRINT.fullmatch(fp).groups() for fp in state.get("build", [])}
    names = {device for device, _ in builds.values()}
    if devices:
        require(names <= devices)
    if increments:
        require(all(inc in increments for _, inc in builds.values()))
    labels = names or devices
    token = "solvang" if "solvang" in labels else ("other" if labels else "unknown")
    solvang = [fp for fp, (device, _) in builds.items() if device == "solvang"]
    numbers = increments | {builds[fp][1] for fp in solvang}
    return {
        "device": token,
        "reported_devices": sorted(devices),
        "fingerprint_devices": sorted(names),
        "multi_device": len(devices | names) > 1,
        "solvang_fingerprints": solvang,
        "declared_incrementals": sorted(increments),
        "candidate_number_match": token == "solvang" and bool(numbers & BUILD_HINTS),
    }


def load_payload(stream, size):
    """Read only the CrAU v2 header and DeltaArchiveManifest.partitions."""
    header = stream.read(24)
    require(len(header) == 24)
    magic, version, length, sig_len = struct.unpack(">4sQQI", header)
    require(magic == b"CrAU" and version == 2)
    require(0 < length <= min(MAX_MANIFEST, size - 24 - sig_len))
    data = stream.read(length)
    require(len(data) == length)
    limits = capacities()
    records = {}
    for tag, message in fields(data):
        if tag != 13:
            continue
        require(len(records) < 512)
        # update_metadata.proto, PartitionUpdate.partition_name, old and new PartitionInfo.
        part = select(message, {1: bytes, 6: bytes, 7: bytes})
        name = part.get(1, b"").decode("ascii")
        require(re.fullmatch(r"[a-zA-Z0-9_.-]{1,80}", name) and name not in records)
        info = select(part.get(7, b""), {1: int, 2: bytes})
        cap = limits.get(name)
        entry = {"old_info": 6 in part, "new_info": 7 in part, "capacity": cap, "extent": "unknown"}
        if 1 in info:
            require(info[1] > 0)
            entry["target_bytes"] = info[1]
            if cap is not None:
                entry["extent"] = "within" if info[1] <= cap else "exceeds"
        if 2 in info:
            require(len(info[2]) == 32)
            entry["target_hash"] = info[2].hex()
        records[name] = entry
    require(records)
    return records


def read_zip(stream):
    items, parts = {}, {}
    seen = set()
    with zipfile.ZipFile(stream) as archive:
        for row in archive.infolist():
            key = row.filename
            if key not in (NAME, NAME + ".pb", "payload.bin"):
                continue
            require(key == row.orig_filename and key not in seen)
            seen.add(key)
            require(not row.flag_bits & 1 and not stat.S_ISLNK(row.external_attr >> 16))
            require(row.compress_type in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED))
            with archive.open(row) as member:
                if key == "payload.bin":
                    parts = load_payload(member, row.file_size)
                else:
                    require(0 < row.file_size <= MAX_METADATA)
                    items[key] = member.read(MAX_METADATA + 1)
                    require(len(items[key]) == row.file_size)
    return items, parts


def screen(path):
    path = Path(path)
    require(path.is_file() and not path.is_symlink())
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    with os.fdopen(os.open(path, flags), "rb") as stream:
        require(stat.S_ISREG(os.fstat(stream.fileno()).st_mode))
        if path.name in ("metadata", "metadata.pb"):
            items = {path.name: stream.read(MAX_METADATA + 1)}
            parts = {}
        else:
            items, parts = read_zip(stream)

    states = reconcile(items)
    source = identity(states["source"])
    target = identity(states["destination"])
    if {source["device"], target["device"]} == {"solvang", "other"}:
        role = "conflicting_devices"
    elif target["device"] == "solvang":
        role = ("solvang_destination_reference" if target["solvang_fingerprints"]
                else "solvang_destination_label_only")
    elif source["device"] == "solvang":
        role = "source_or_applicability_only"
    else:
        role = "no_solvang_reference"
    return {
        "role": role,
        "source": source,
        "destination": target,
        "metadata_files": sorted(items),
        "declared_partitions": parts,
        "recovery_entries": [k for k in parts if k in ("recovery", "recovery_a", "recovery_b")],
        "oversized": [k for k, v in parts.items() if v["extent"] == "exceeds"],
        "trust": "unverified",
        "package_completeness": "unknown",
        "installed_version_confirmed": False,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    args = parser.parse_args(argv)
    try:
        print(json.dumps(screen(args.file), indent=2))
    except (OSError, ValueError, RuntimeError, EOFError, OverflowError,
            zipfile.BadZipFile, zlib.error, struct.error):
        parser.exit(2, "Inconclusive. Missing, conflicting, malformed or unsupported OTA metadata.\n")


if __name__ == "__main__":
    main()
