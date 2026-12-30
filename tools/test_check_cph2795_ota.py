# SPDX-License-Identifier: Apache-2.0
import io
from pathlib import Path
import unittest
import zipfile

from update_metadata_pb2 import DeltaArchiveManifest

from check_cph2795_ota import HEADER, OS_PARTITIONS, check_archive


def manifest_for(names):
    manifest = DeltaArchiveManifest()
    for name in names:
        manifest.partitions.add(partition_name=name)
    return manifest


def package(manifest, *, version=2, signature_size=0):
    data = manifest.SerializeToString()
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w") as archive:
        archive.writestr("payload.bin", HEADER.pack(b"CrAU", version, len(data), signature_size) + data)
    stream.seek(0)
    return stream


class OtaPartitionTest(unittest.TestCase):
    def test_os_payload(self):
        self.assertEqual(check_archive(package(manifest_for(OS_PARTITIONS))), sorted(OS_PARTITIONS))

    def test_firmware_and_missing_os(self):
        files = (Path(__file__).resolve().parents[1] / "proprietary-firmware.txt").read_text()
        firmware = [line.split(".img;", 1)[0] for line in files.splitlines() if ".img;" in line]
        self.assertIn("modem", firmware)
        for name in [*firmware, "unknown"]:
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, name):
                check_archive(package(manifest_for((OS_PARTITIONS - {"system"}) | {name})))

    def test_missing_expected_partition(self):
        with self.assertRaisesRegex(ValueError, "recovery"):
            check_archive(package(manifest_for(OS_PARTITIONS - {"recovery"})))

    def test_duplicate_partition(self):
        with self.assertRaisesRegex(ValueError, "duplicate"):
            check_archive(package(manifest_for([*OS_PARTITIONS, "boot"])))

    def test_partial_update(self):
        manifest = manifest_for(OS_PARTITIONS)
        manifest.partial_update = True
        with self.assertRaisesRegex(ValueError, "full-partition"):
            check_archive(package(manifest))

    def test_dynamic_partition_metadata(self):
        manifest = manifest_for(OS_PARTITIONS)
        group = manifest.dynamic_partition_metadata.groups.add(name="oplus_dynamic_partitions")
        group.partition_names.extend(["system", "modem"])
        with self.assertRaisesRegex(ValueError, "modem"):
            check_archive(package(manifest))

    def test_truncated_metadata(self):
        with self.assertRaisesRegex(ValueError, "truncated"):
            check_archive(package(manifest_for(OS_PARTITIONS), signature_size=5))

    def test_version(self):
        with self.assertRaisesRegex(ValueError, "version 2"):
            check_archive(package(manifest_for(OS_PARTITIONS), version=1))
