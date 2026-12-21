"""Reconcile the published snapshots offline. No device, external source or network."""

import csv
from collections import Counter
import json
from pathlib import Path
import unittest


DATA = Path(__file__).resolve().parents[1] / "data"


def read_json(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def rows(name):
    with (DATA / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def packed(label):
    major, middle, minor = label.split(".")
    return major + middle.zfill(6) + minor.zfill(4)


class Findings(unittest.TestCase):
    def test_json_and_csv(self):
        for path in DATA.glob("*.json"):
            self.assertIsInstance(read_json(path.name), dict, path.name)
        for path in DATA.glob("*.csv"):
            for record in rows(path.name):
                self.assertNotIn(None, record, path.name)
                self.assertNotIn(None, record.values(), path.name)

    def test_board_profiles(self):
        boards = rows("board-map.csv")
        profiles = rows("board-profiles.csv")
        self.assertEqual(len(boards), 30)
        self.assertEqual(len({r["overlay"] for r in boards}), 30)
        self.assertCountEqual([r["overlay"] for r in boards], [r["overlay"] for r in profiles])
        sizes = Counter(r["non_identity_sha256"] for r in profiles)
        self.assertEqual(sorted(sizes.values()), [1, 1, 1, 1, 3, 11, 12])
        refs = read_json("firmware-names.json")["targets"]
        self.assertEqual(len(refs), 13)
        self.assertEqual(len({entry["name"] for entry in refs}), 12)

    def test_lock_history(self):
        data = read_json("fastboot-dec16.json")
        self.assertEqual([r["count"] for r in data["permission_observations"]], [4, 2, 1])
        for observation in data["permission_observations"]:
            self.assertEqual(observation["get_unlock_ability"], 0)
            self.assertEqual(observation["unlocked"], "no")
        readout = data["standard_readout"]
        self.assertFalse(readout["permission_measured"])
        current = readout["values"]
        self.assertEqual(len(current), readout["retained_fields"])
        self.assertEqual(len(current), 117)
        self.assertNotIn("get_unlock_ability", current)
        self.assertEqual(current["product"], "solvang")
        self.assertEqual(current["current-slot"], "b")
        self.assertEqual(current["slot-unbootable:b"], "no")
        self.assertEqual(current["slot-unbootable:a"], "yes")
        previous = read_json("fastboot-status.json")["bootloader_variables"]
        previous.update(previous["slot-a"])
        previous.update(previous["slot-b"])
        for name in previous.keys() & current.keys():
            self.assertEqual(previous[name].lower(), current[name], name)

    def test_second_unit(self):
        second = read_json("fastboot-dec21-unit2.json")
        values = second["getvar_all"]
        self.assertEqual(len(values), second["getvar_all_fields"])
        names = {k.split(":", 1)[1] for k in values if k.startswith("partition-size:")}
        self.assertEqual(len(names), second["partition_names"])
        self.assertEqual(len(names), 103)
        first = read_json("fastboot-dec16.json")["standard_readout"]["values"]
        for name, value in first.items():
            self.assertEqual(values[name].lower(), value, name)
        self.assertEqual(second["permission"]["get_unlock_ability"], 0)
        self.assertEqual(values["unlocked"], "no")
        for name in ("serialno", "boardserialno"):
            self.assertEqual(values[name], "[redacted]")

    def test_partition_bytes(self):
        values = read_json("fastboot-dec16.json")["standard_readout"]["values"]
        parts = rows("partitions.csv")
        names = {p["reported_name"] for p in parts}
        self.assertEqual(len(parts), 47)
        self.assertEqual(len(names), len(parts))
        for field in ("partition-size:", "partition-type:"):
            self.assertEqual(names, {k[len(field):] for k in values if k.startswith(field)})
        for part in parts:
            name = part["reported_name"]
            n = int(part["reported_bytes"])
            self.assertEqual(n, int(values["partition-size:" + name], 16))
            self.assertAlmostEqual(n / 2**20, float(part["MiB"]), delta=0.000005)
            self.assertEqual(values["partition-type:" + name], part["reported_type"])
        bases = {name[:-2] for name in names if name.endswith("_a")}
        self.assertEqual(len(bases), 15)
        self.assertEqual(bases, {name[:-2] for name in names if name.endswith("_b")})
        for name in bases:
            key = "partition-size:" + name
            self.assertEqual(values[key + "_a"], values[key + "_b"])
        self.assertEqual(int(values["partition-size:recovery_b"], 16), 100 * 2**20)

    def test_build_study(self):
        sources = read_json("build-sources.json")
        labels = rows("build-numbers.csv")
        counts = Counter(r["product"] for r in labels)
        self.assertEqual(counts, dict(monterey=55, hollywood=95, seacliff=63, eureka=52, panther=37))
        self.assertEqual(set(counts), set(sources["branch_tips"]))
        self.assertEqual(len({(r["product"], r["kernel_label"]) for r in labels}), 302)
        matches = Counter()
        dotted = 0
        for row in labels:
            self.assertRegex(row["kernel_commit"], r"^[0-9a-f]{40}$")
            number, fingerprint = row["catalog_incremental"], row["fingerprint_incremental"]
            if not number:
                self.assertEqual((fingerprint, row["catalog_line"]), ("", ""))
                continue
            matches[row["product"]] += 1
            self.assertGreater(int(row["catalog_line"]), 0)
            self.assertEqual(packed(row["kernel_label"]), number)
            dotted += "." in fingerprint
            self.assertEqual(packed(fingerprint) if "." in fingerprint else fingerprint, number)
        self.assertEqual(matches, dict(monterey=41, hollywood=79, seacliff=45, eureka=42, panther=29))
        self.assertEqual(dotted, 24)
        for key in ("incremental_lengths", "fingerprints"):
            self.assertEqual(sum(sources[key].values()), sources["rows"])
        for item in sources["solvang_hypotheses"]:
            self.assertEqual(packed(item["kernel_label"]), item["candidate_number"])
            self.assertFalse(item["retail_incremental_verified"])

    def test_reference_properties(self):
        releases = rows("qualcomm-releases.csv")
        self.assertEqual(len(releases), 16)
        self.assertEqual(len({r["Vendor common revision"] for r in releases}), 10)
        self.assertEqual({r["Source assignment"] for r in releases}, {"ro.oem_unlock_supported=1"})
        evidence = rows("qualcomm-properties.csv")
        self.assertEqual(len(evidence), 67)
        for row in evidence:
            self.assertTrue(row["Source"].startswith("https://git.codelinaro.org/"))
            self.assertRegex(row["File SHA256"], r"^[0-9a-f]{64}$")

    def test_related_sources(self):
        files = read_json("related-builds.json")["properties"]
        self.assertEqual(len({r["url"] for r in files}), 10)
        for row in files:
            self.assertNotIn("solvang", row["url"])
            self.assertRegex(row["sha256"], r"^[0-9a-f]{64}$")
        system = [r for r in files if "/system/system/" in r["url"]]
        self.assertEqual(len(system), 6)
        self.assertEqual(sum(r["ro_oem_unlock_supported"] == "1" for r in system), 5)
        checks = read_json("source-checks.json")
        catalog = checks["android_catalog"]
        self.assertEqual(sum(catalog["record_hosts"].values()), catalog["count"])
        control = checks["display_header"]
        self.assertEqual(control["device"], ["greatwhite"])
        self.assertEqual(control["recovery_size"], 100 * 2**20)
        self.assertEqual(control["partitions"], control["within"] + control["unknown"])
        self.assertEqual(control["oversized"], [])
        self.assertEqual(control["role"], "no_solvang_reference")
        self.assertFalse(control["signed_content_verified"])


if __name__ == "__main__":
    unittest.main()
