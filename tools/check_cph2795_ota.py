#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Check the partition scope of a full CPH2795 A/B OTA zip.

Run with Python protobuf and system/update_engine/scripts on PYTHONPATH.
This inspects the payload manifest. Package authenticity and bootability
require separate checks.
"""

import argparse
import struct
import zipfile

from google.protobuf.message import DecodeError
from update_metadata_pb2 import DeltaArchiveManifest


# Full OS payload from sm8750-common, with stock firmware kept on-device.
OS_PARTITIONS = frozenset("""
    boot dtbo init_boot odm product recovery system system_dlkm system_ext
    vbmeta vbmeta_system vbmeta_vendor vendor vendor_boot vendor_dlkm
""".split())
HEADER = struct.Struct(">4sQQI")


def check_archive(filename):
    with zipfile.ZipFile(filename) as archive:
        payloads = [item for item in archive.infolist() if item.filename == "payload.bin"]
        if len(payloads) != 1:
            raise ValueError("expected exactly one payload.bin")
        entry = payloads[0]
        with archive.open(entry) as payload:
            header = payload.read(HEADER.size)
            if len(header) != HEADER.size:
                raise ValueError("truncated payload header")
            magic, version, size, signature_size = HEADER.unpack(header)
            if magic != b"CrAU" or version != 2:
                raise ValueError("expected an Android version 2 payload")
            if not 0 < size <= 64 * 1024 * 1024:
                raise ValueError("invalid or unsupported manifest size")
            if HEADER.size + size + signature_size > entry.file_size:
                raise ValueError("truncated payload metadata")
            manifest = DeltaArchiveManifest.FromString(payload.read(size))

    if not manifest.IsInitialized() or manifest.partial_update:
        raise ValueError("expected an initialized, full-partition manifest")
    names = [part.partition_name for part in manifest.partitions]
    if len(set(names)) != len(names):
        raise ValueError("duplicate partition in payload")
    unexpected = set(names) - OS_PARTITIONS
    missing = OS_PARTITIONS - set(names)
    if unexpected or missing:
        raise ValueError(f"unexpected partitions {sorted(unexpected)}, missing {sorted(missing)}")
    for group in manifest.dynamic_partition_metadata.groups:
        unknown = set(group.partition_names) - OS_PARTITIONS
        if unknown:
            raise ValueError(f"unexpected partitions in group {group.name}: {sorted(unknown)}")
    return sorted(names)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ota_zip")
    args = parser.parse_args()
    try:
        names = check_archive(args.ota_zip)
    except (OSError, ValueError, DecodeError, zipfile.BadZipFile) as error:
        parser.exit(1, f"CPH2795 OTA partition check failed: {error}\n")
    print("Verified OS partitions:", ", ".join(names))


if __name__ == "__main__":
    main()
