# Meta Muse Charm (6VA / solvang) Open Research

Public findings from one retail Muse Charm, the published kernel source and an ARM64 Linux lab. Last updated **December 17, 2026**.

[![License: MIT](https://img.shields.io/badge/License-MIT-black.svg?style=flat-square)](LICENSE)
[![Hardware](https://img.shields.io/badge/Target-6VA%20%2F%20solvang-1f2937.svg?style=flat-square)](docs/HARDWARE_AND_BOOTLOADER.md)
[![Kernel](https://img.shields.io/badge/QEMU%20Lab-Linux%206.12.69%20ARM64-15803d.svg?style=flat-square)](docs/KERNEL_AND_QEMU_LAB.md)
[![Retail Boot](https://img.shields.io/badge/Retail%20Bootloader-Locked%20%2F%20Hold-b45309.svg?style=flat-square)](docs/OPEN_QUESTIONS.md)

**The retail unit is locked.** Seven permission readings on the same unit returned zero. The latest Fastboot read identified **two 100 MiB recovery partitions**. We have yet to verify an owner-image installation route or a recovery procedure that works if Android stops booting. Slot B was current and bootable. Slot A was marked unbootable. Preserve B.

## What the evidence shows

| Question | Result | Evidence |
|---|---|---|
| What does the device report? | `solvang`, `SW6 EMMC`, `kernel=uefi`, 47 partition names with types and capacities. The UI showed `20000.4700.5520`. | [Device observations](docs/HARDWARE_AND_BOOTLOADER.md) · [Partition CSV](data/partitions.csv) |
| Does enabling phone Developer Mode permit owner images? | No change in reported permission on this device. The production OEM support property and key policy remain unknown. | [Verified Boot and related devices](docs/OWNER_KEYS_AND_AVB.md) |
| Does the Android source settle the OEM setting? | Ten Qualcomm vendor-common revisions set the flag. The retail configuration and preinstalled app inventory remain unknown. | [Android source and prebuilt study](docs/ANDROID_SOURCE_TRAIL.md) |
| Can we restore stock firmware? | No authenticated Solvang release and independent restore procedure found in the sources checked. The Ray-Ban Display package belongs to a different product. | [Recovery and OTA audit](docs/STOCK_RECOVERY_AND_OTA.md) |
| Which build should we look for? | `200000047005520` is a **predicted** search term. A cross-check matched 236 of 302 distinct Quest kernel labels to catalog numbers. | [Version study](docs/BUILD_NUMBERS.md) · [Observations](data/build-numbers.csv) |
| Which board is inside? | The 30 published overlays form seven profiles. A new PVT overlay in the second source release gives another candidate. The exact board remains unresolved. | [Boards, photographs and firmware](docs/BOARD_PROFILES_AND_FIRMWARE.md) |
| Can Linux run? | Linux 6.12.69 reached PID 1 in ARM64 QEMU. The lab built 338 modules and loaded a selected set of 65 in its peripheral test. A custom OS has yet to boot on the retail unit. | [Kernel and QEMU](docs/KERNEL_AND_QEMU_LAB.md) · [Lab log](data/lab-boot.log) |
| Does a second unit agree? | Yes. An independent retail unit on `20000.7650.5520` matched all 117 published fields, reported 103 partition names and read the third boot-menu row as `Power off`. | [Second unit](docs/SECOND_UNIT_DEC21.md) |
| What works on stock software? | Bluetooth audio and two-way media controls worked. A saved photo did not expose shared USB storage. Community web apps demonstrate a separate execution path. | [Stock Android and community tests](docs/STOCK_ANDROID_AND_COMMUNITY.md) |

## Reproduce the offline checks

From a clone of this repository, run the following with Bash and Python 3. No attached device, account, network or container is needed for the tests.

```sh
bash tools/run_tests.sh
```

The suite checks the published data, status parser, board lookup, archive inventory and OTA metadata reader. All package controls are synthetic. No proprietary image or APK is included.

| Local question | Command from the repository root |
|---|---|
| What files and checksum does a candidate archive have? | `python3 -B tools/check_package.py /path/to/candidate.zip` |
| What do Android metadata and the payload manifest declare? | `python3 -B tools/check_ota.py /path/to/candidate.zip` |
| Which source overlay matches a known ODM SKU? | `python3 -B tools/match_board.py --odm-sku "Solvang PVT 1.0.0 FF"` |

The sample SKU illustrates a lookup. The package tools neither verify production signatures nor approve installation. See [how to interpret a candidate](docs/STOCK_RECOVERY_AND_OTA.md#checking-a-future-candidate-package-offline).

## What would change the result?

The most useful new evidence would be a public retail release record that ties a Solvang fingerprint to the displayed version, a documented stock restoration procedure, a supported owner-image policy or an independently established board match. See [open questions](docs/OPEN_QUESTIONS.md) and [contributing](CONTRIBUTING.md).

Please share public sources and redacted observations only. Omit identifiers, raw logs, credentials, private diagnostics, companion packages and firmware binaries. Research here covers documented owner access and reproducible host-side tests. Original notes and tools are [MIT licensed](LICENSE). The [upstream kernel](https://github.com/facebookincubator/oculus-linux-kernel/tree/3aeea8b288d2d93d8fdefa2be19d795468819870) remains under its own licenses.
