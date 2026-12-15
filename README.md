# Meta Muse Charm (6VA / solvang) Open Research

Public hardware, bootloader, verified-boot, stock-recovery, device-tree, and ARM64 Linux 6.12.69 QEMU research for the retail Meta Muse Charm (`6VA`, `solvang`, Qualcomm `SW6100` / Snapdragon Wear Elite).

[![License: MIT](https://img.shields.io/badge/License-MIT-black.svg?style=flat-square)](LICENSE)
[![Hardware](https://img.shields.io/badge/Target-6VA%20%2F%20solvang-1f2937.svg?style=flat-square)](docs/HARDWARE_AND_BOOTLOADER.md)
[![Kernel](https://img.shields.io/badge/QEMU%20Lab-Linux%206.12.69%20ARM64-15803d.svg?style=flat-square)](docs/KERNEL_AND_QEMU_LAB.md)
[![Retail Boot](https://img.shields.io/badge/Retail%20Bootloader-Locked%20%2F%20Hold-b45309.svg?style=flat-square)](docs/OPEN_QUESTIONS.md)

The common ARM64 kernel and 338 kernel modules from Meta's published kernel source compile cleanly and boot in QEMU, yet booting custom firmware on physical retail hardware stays blocked until an owner-authorized unlock route, a verified board SKU match, and a full stock restore image exist.

## Current status

| Track | State as of Dec 14, 2026 | Verified result | Reference |
|---|---|---|---|
| ARM64 kernel and 338 modules | Built and booted in QEMU | `Image` (41,941,504 B) plus 110 common, 194 `solvang_perf`, and 34 peripheral modules tested in virtual boots (`65/65` modules live, VKMS 466x466, virtual USB audio) | [docs/KERNEL_AND_QEMU_LAB.md](docs/KERNEL_AND_QEMU_LAB.md) |
| Retail bootloader authorization | Blocked | Fastboot reports `product: solvang`, `unlocked: no`, `get_unlock_ability: 0`, and `secure: yes` both before and after companion phone Developer Mode | [docs/HARDWARE_AND_BOOTLOADER.md](docs/HARDWARE_AND_BOOTLOADER.md) |
| Stock restoration | Unverified | Slot A reports `slot-unbootable:a: yes`; `has-slot:recovery` returns a failure marker; zero full `6VA` stock packages or host restore tools exist in public catalogs | [docs/STOCK_RECOVERY_AND_OTA.md](docs/STOCK_RECOVERY_AND_OTA.md) |
| Exact board SKU | Unresolved | `getvar:sku` failed (`Variable Not found`); 30 published DTBO overlays collapse into 7 non-identity profiles selected by `qcom,oem-id` | [docs/BOARD_PROFILES_AND_FIRMWARE.md](docs/BOARD_PROFILES_AND_FIRMWARE.md) |

## Virtual boot verification output

Two isolated ARM64 QEMU runs booted the compiled kernel (`Image` SHA-256 `e4678b3aca5a155f6141c07cfae07d89363d3cabbc83c8813205524110b9c905`) to custom assembly PID 1 (`tools/lab/init.S`) with order-verified GPT/EFI verification ([full trace](data/lab-boot.log)):

```text
LAB UEFI entry ARM64
[    0.000000][    T0] Linux version 6.12.69-android16-6-maybe-dirty-4k (kleaf@build-host) (Ubuntu clang version 19.1.1 (1ubuntu1~24.04.2), Ubuntu LLD 19.1.1) #1 SMP PREEMPT Thu Jan  1 00:00:00 UTC 1970
LAB PID=1 Linux 6.12.69-android16-6-maybe-dirty-4k aarch64 userspace OK
PASS e4678b3aca5a155f6141c07cfae07d89363d3cabbc83c8813205524110b9c905 6.12.69-android16-6-maybe-dirty-4k
```

Separately, the peripheral lab booted with 65 of 65 modules reporting `Live` (`sdhci-msm`, `dwc3-msm`, `smp2p`, display/HFI, Novatek touch, audio stubs, and a VKMS fixture), synthetic 466x466 60 Hz display mode commit, virtual tablet input, and 9,600 stereo USB audio frames at 48 kHz. A VM boot verifies kernel and module linkage on `qemu-virt`, not retail Charm acceptance.

## Quickstart

Clone the repository and run the offline test suite (no hardware connection or Docker image required):

```sh
git clone <repository-url>
cd muse-charm-open-research
bash tools/run_tests.sh
```

Expected output:

```text
Ran 7 tests in 0.004s

OK
2 status cases and 7 rejection cases passed
PASS 27 exact selections, 3 missing fields, 11 rejected labels and 1 ambiguity
Verified JSON files and 30-row CSV schemas in data/
```

Inspect a candidate official OTA archive or look up a known ODM SKU string offline:

```sh
python3 -B tools/check_package.py /path/to/candidate-ota.zip
python3 -B tools/match_board.py --odm-sku "Solvang PVT 1.0.0 FF"
```

## Repository layout

| Path | Contents |
|---|---|
| [docs/HARDWARE_AND_BOOTLOADER.md](docs/HARDWARE_AND_BOOTLOADER.md) | Observed USB, MTP, BLE, boot-menu, and read-only Fastboot telemetry (`6VA`, `solvang`, `SW6100`) |
| [docs/OWNER_KEYS_AND_AVB.md](docs/OWNER_KEYS_AND_AVB.md) | AVB root-of-trust rules, Android 16 tree comparison (`167` AVB files), Oculus Go unlock precedent, Fastboot readback limits |
| [docs/STOCK_RECOVERY_AND_OTA.md](docs/STOCK_RECOVERY_AND_OTA.md) | Meta, Verizon, GitHub, AOSP, LVFS, and firmware archive checks plus non-matching lookalike exclusions |
| [docs/BOARD_PROFILES_AND_FIRMWARE.md](docs/BOARD_PROFILES_AND_FIRMWARE.md) | 30 published `solvang` DTBO overlays, display/touch/audio nodes, thermal warnings, and 13 missing runtime firmware blobs |
| [docs/KERNEL_AND_QEMU_LAB.md](docs/KERNEL_AND_QEMU_LAB.md) | Toolchain fixes (`bindgen`, `pahole`, `libfdt`), 338-module build breakdown, early ramdisk staging, and QEMU reproduction notes |
| [docs/STOCK_ANDROID_AND_COMMUNITY.md](docs/STOCK_ANDROID_AND_COMMUNITY.md) | Dynamic System Updates, Android 16 Linux Terminal RAM math, stock Muse Spaces WebView limits, and community developer ledger |
| [docs/OPEN_QUESTIONS.md](docs/OPEN_QUESTIONS.md) | The four concrete missing pieces blocking physical Charm custom firmware and how to contribute |
| [data/](data/) | Sanitized Fastboot state JSON, 30-board CSV/JSON maps, 13 firmware references, excluded false matches, and QEMU boot log |
| [tools/](tools/) | Offline package/status/board checkers, unit tests, QEMU guest `init.S`, and lab container `Dockerfile` |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Redaction checklist, verification standards, and hardware safety rules |

## How to help

Details on every blocker live in [docs/OPEN_QUESTIONS.md](docs/OPEN_QUESTIONS.md). Four findings would move physical testing forward:

1. A documented retail `6VA` owner unlock toggle, user-settable root-of-trust procedure, or official signed developer release.
2. An authenticated, model-specific full stock restore package and recovery flow that works when Android fails to boot.
3. An authoritative ODM SKU (`Build.ODM_SKU` / `ro.boot.product.hardware.sku` / `qcom,oem-id`) mapping for `V2` retail hardware and provenance for the 13 referenced DSP/display/modem firmware blobs.
4. Reading the currently illegible third entry on the retail boot menu (between `Restart` and `Device Info`) without selecting unknown actions.

## Safety and scope boundaries

- **Keep Slot B selected.** On tested retail hardware, Slot A reported `slot-unbootable:a: yes` despite `slot-successful:a: yes`. Do not switch slots or flash experimental images without verified stock restoration.
- **No exploits or proprietary redistribution.** This repository documents public specifications, owner-visible hardware states, and reproducible open-source kernel lab builds. Original notes and tools are licensed under [MIT](LICENSE). Upstream Meta kernel sources remain on GitHub at pinned commit [`facebookincubator/oculus-linux-kernel@3aeea8b288d2d93d8fdefa2be19d795468819870`](https://github.com/facebookincubator/oculus-linux-kernel/commit/3aeea8b288d2d93d8fdefa2be19d795468819870) (GPLv2) and are not mirrored here.
