"""Synthetic metadata and manifest tests. The fixtures contain no firmware bytes."""

from contextlib import redirect_stderr
import io
from pathlib import Path
import struct
import tempfile
import unittest
import warnings
import zipfile

import check_ota as ota


def varint(value):
    if value < 128:
        return bytes([value])
    return bytes([128 | (value & 127)]) + varint(value >> 7)


def field(tag, value):
    return varint(tag * 8 + 2) + varint(len(value)) + value


def partition(name, size, digest=b""):
    info = b""
    if size is not None:
        info = varint(8) + varint(size)
    if digest:
        info += field(2, digest)
    return field(13, field(1, name.encode()) + field(7, info))


def payload(*rows):
    body = b"".join(rows)
    return struct.pack(">4sQQI", b"CrAU", 2, len(body), 0) + body


FP = b"fiction/test/solvang:lab/STUB/fixture:example/artificial"
FOREIGN = FP.replace(b"solvang", b"other")
TEXT = b"pre-device=solvang\npost-build=" + FP + b"\n"
PROTO = field(5, field(1, b"solvang")) + field(6, field(1, b"solvang") + field(2, FP))
LIMIT = 100 * 1024**2
DESTINATION = "solvang_destination_reference"


class MetadataTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)

    def scan(self, text=TEXT, proto=None, blob=None):
        path = self.folder / "sample.zip"
        with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as z:
            for key, data in ((ota.NAME, text), (ota.NAME + ".pb", proto), ("payload.bin", blob)):
                if data is not None:
                    z.writestr(key, data)
        result = ota.screen(path)
        self.assertEqual(result["trust"], "unverified")
        self.assertEqual(result["package_completeness"], "unknown")
        self.assertFalse(result["installed_version_confirmed"])
        return result

    def test_standalone_files(self):
        for name, data in (("metadata.pb", PROTO), ("metadata", TEXT)):
            path = self.folder / name
            path.write_bytes(data)
            self.assertEqual(ota.screen(path)["role"], DESTINATION)

    def test_applicability_never_proves_destination(self):
        for text in (b"pre-device=solvang", b"pre-build=" + FP):
            result = self.scan(text)
            self.assertEqual(result["role"], "source_or_applicability_only")
            self.assertEqual(result["destination"]["device"], "unknown")
            self.assertEqual(result["recovery_entries"], [])

    def test_conflicting_source_and_target(self):
        text = b"pre-device=solvang\npost-build=" + FOREIGN
        self.assertEqual(self.scan(text)["role"], "conflicting_devices")

    def test_label_only(self):
        label = field(6, field(1, b"solvang"))
        self.assertEqual(self.scan(None, label)["role"], "solvang_destination_label_only")

    def test_requires_exact_device_name(self):
        for substitute in (b"other", b"test_solvang", b"solvang_emu"):
            result = self.scan(TEXT.replace(b"solvang", substitute))
            self.assertEqual(result["role"], "no_solvang_reference")

    def test_multi_device_list(self):
        result = self.scan(TEXT.replace(b"=solvang", b"=other|solvang"))
        self.assertEqual(result["role"], DESTINATION)
        self.assertTrue(result["source"]["multi_device"])

    def test_numeric_and_dotted_hints_are_local_to_one_side(self):
        for hint in ota.BUILD_HINTS:
            source = b"pre-build=" + FP.replace(b"fixture", hint.encode())
            result = self.scan(TEXT + source)
            self.assertTrue(result["source"]["candidate_number_match"])
            self.assertFalse(result["destination"]["candidate_number_match"])

    def test_alternative_build_tag(self):
        text = TEXT.replace(b"artificial", b"tag:test")
        self.assertEqual(self.scan(text)["role"], DESTINATION)

    def test_contradictory_text_and_protobuf(self):
        with self.assertRaises(ValueError):
            self.scan(TEXT, PROTO.replace(b"solvang", b"another"))

    def test_bad_values(self):
        for bad in (b"pre-device=solvang", b"post-build-incremental=other",
                    b"post-device=other", b"post-device=solvang||other"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.scan(TEXT + bad)

    def test_bad_protobuf(self):
        for bad in (PROTO[:-1], b"\x80" * 11, b"\x28\x01", PROTO + PROTO):
            with self.assertRaises(ValueError):
                self.scan(TEXT, bad)

    def test_cli_rejects_invalid_archives_without_printing_private_input(self):
        path = self.folder / "private-filename.zip"
        path.write_bytes(b"private-content")
        err = io.StringIO()
        with redirect_stderr(err), self.assertRaises(SystemExit) as exc:
            ota.main([str(path)])
        self.assertEqual(exc.exception.code, 2)
        self.assertIn("Inconclusive", err.getvalue())
        self.assertNotIn("private", err.getvalue())
        self.assertNotIn(str(self.folder), err.getvalue())

    def test_duplicate_entries(self):
        p = self.folder / "duplicates.zip"
        with warnings.catch_warnings(), zipfile.ZipFile(p, "w") as z:
            warnings.filterwarnings("ignore", category=UserWarning, message="Duplicate name.*")
            z.writestr(ota.NAME, TEXT)
            z.writestr(ota.NAME, TEXT)
        with self.assertRaises(ValueError):
            ota.screen(p)

    def test_metadata_limits(self):
        with self.assertRaises(ValueError):
            self.scan(TEXT + b"#" * ota.MAX_METADATA)
        with self.assertRaises(ValueError):
            self.scan(None, None, payload(partition("boot", 1)))

    def test_recovery_boundary_and_hash(self):
        digest = bytes(range(32))
        blob = payload(partition("recovery", LIMIT, digest))
        result = self.scan(TEXT, PROTO, blob)
        self.assertEqual(result["role"], DESTINATION)
        self.assertEqual(result["recovery_entries"], ["recovery"])
        self.assertEqual(result["oversized"], [])
        entry = result["declared_partitions"]["recovery"]
        self.assertEqual(entry["target_hash"], digest.hex())
        self.assertEqual(entry["extent"], "within")
        result = self.scan(blob=payload(partition("recovery", LIMIT + 1)))
        self.assertEqual(result["oversized"], ["recovery"])

    def test_unlisted_size_or_partition(self):
        blob = payload(partition("boot", None), partition("example", LIMIT))
        result = self.scan(blob=blob)
        self.assertEqual(result["recovery_entries"], [])
        for entry in result["declared_partitions"].values():
            self.assertEqual(entry["extent"], "unknown")

    def test_foreign_model_with_same_recovery_size(self):
        result = self.scan(TEXT.replace(b"solvang", b"other"),
                           blob=payload(partition("recovery_b", LIMIT)))
        self.assertEqual(result["role"], "no_solvang_reference")
        self.assertEqual(result["recovery_entries"], ["recovery_b"])

    def test_bad_payload(self):
        row = partition("recovery", LIMIT)
        for bad in (payload(row)[:-1], payload(row, row), payload(partition("boot", 1, b"short")),
                    payload(partition("boot", 0)), payload(), b"CrAU", payload(row)[::-1]):
            with self.assertRaises(ValueError):
                self.scan(blob=bad)

    def test_all_capacity_boundaries(self):
        limits = ota.capacities()
        self.assertEqual(len(limits), 62)
        for name, size in limits.items():
            for n, expected in ((size, "within"), (size + 1, "exceeds")):
                with self.subTest(name=name, size=n):
                    b = payload(partition(name, n))
                    p = ota.load_payload(io.BytesIO(b), len(b))
                    self.assertEqual(p[name]["extent"], expected)


if __name__ == "__main__":
    unittest.main()
