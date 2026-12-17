# Hardware identity, USB modes, and read-only Fastboot state

Measurements cover a single retail 6VA. The [December 12 observations](../data/fastboot-status.json) record individual queries. The [December 16 record](../data/fastboot-dec16.json) includes the permission history and a **separate** read of standard Fastboot variables. Both files omit unit identifiers. These observations involved no image writes, unlocking or manual slot changes.

## Hardware and regulatory identity

| Item | Value | Source |
|---|---|---|
| Product / E-label model | `6VA` | Retail device Settings and E-label |
| Retail box | Smoke, `SK-1002708-01`, manufactured 2026/11 | Packaging, no direct mapping to an ODM SKU |
| Hardware version (UI) | `V2` | Retail device About screen |
| Software version (UI) | `20000.4700.5520` | Matches Meta kernel commit message `"Kernel project build: 20000.4700.5520"` (`3aeea8b288d2d93d8fdefa2be19d795468819870`) |
| Companion phone labels | `v2`, release `2.0.1.327.562` | Meta AI app details screen (cannot select a DTBO board profile) |
| FCC ID | `2AGOZ-6VA` (filed 2026-10-30 by Meta Platforms Technologies, LLC) | Regulatory index (LTE, 5G NR RedCap, 2.4 GHz Wi-Fi, BLE) |
| Specs (advertised) | `4 GB` RAM, `64 GB` storage, 2-inch `466x466` OLED | [meta.com/muse-charm/charm/](https://www.meta.com/muse-charm/charm/) |
| SoC family (kernel mapping) | `qcom,vienna`, `SW6100` (Qualcomm Snapdragon Wear Elite) | [`solvang.dts`](https://github.com/facebookincubator/oculus-linux-kernel/blob/3aeea8b288d2d93d8fdefa2be19d795468819870/kernel_platform/meta/devicetree/solvang.dts) and [`sdl_ipc_remote_wake_sw6100.c`](https://github.com/facebookincubator/oculus-linux-kernel/blob/3aeea8b288d2d93d8fdefa2be19d795468819870/kernel_platform/meta/kernel_modules/sdl_ipc/sdl_ipc_remote_wake_sw6100.c) |

## Read-only Fastboot measurements (Dec 12, 2026 PT)

Fastboot enumerates over USB when entering the device boot menu (volume down plus round button). Keep `tools/parse_status.py` as a reference for strict reply checking, because host `fastboot` often exits `0` even when the device returns `FAILED (remote: ...)`.

| Variable queried | Device reply | Host exit | Notes |
|---|---|---|---|
| `product` | `solvang` | `0` | Matches Meta device-tree target `solvang` |
| `variant` | `SW6 EMMC` | `0` | Identifies storage type. Capacity comes from advertised specs |
| `hw-revision` | `10000` | `0` | Insufficient to choose a DTBO |
| `is-userspace` | `no` | `0` | Native bootloader `fastboot`, not `fastbootd` |
| `unlocked` | `no` | `0` | Locked state across all checks |
| `get_unlock_ability` | `0` | `0` | Checked at 15:18 PT before iPhone Meta AI Developer Mode and at 16:07 PT while iPhone Developer Mode stayed enabled |
| `secure` | `yes` | `0` | Bootloader security self-report. No key or signature verified independently |
| `version-bootloader` | Empty reply | `0` | Does not disclose bootloader build string |
| `slot-count` | `2` | `0` | Dual-slot layout |
| `current-slot` | `b` | `0` | **Keep Slot B selected** |
| `has-slot:boot` | `yes` | `0` | Slotted boot partition |
| `snapshot-update-status` | `none` | `0` | Neither merging nor snapshotted |
| `slot-successful:a` / `slot-unbootable:a` / `slot-retry-count:a` | `yes` / **`yes`** / `6` | `0` | **Slot A is marked unbootable despite `successful=yes`. Do not switch to A or treat A as a spare.** |
| `slot-successful:b` / `slot-unbootable:b` / `slot-retry-count:b` | `yes` / **`no`** / `6` | `0` | Only bootable slot |
| `sku` | `FAILED (remote: 'GetVar Variable Not found')` | `0` | No value returned by this query |
| `has-slot:recovery` | Device failure marker | `0` | Superseded by the two named recovery entries on December 16 |

## December 16 update

Four permission checks on December 12, two on December 15 and one on December 16 all returned `get_unlock_ability=0` and `unlocked=no`. The later general readout retained **117 fields**. It repeated the lock state but did **not** query permission again. The 14 comparable fields remained consistent.

The device reported `kernel=uefi` and `is-userspace=no`. These describe the active bootloader environment. They cannot identify the compiled Android Boot Loader (ABL) version. The named partitions settle the earlier ambiguity about `has-slot:recovery`. The general list included `has-slot:boot=yes`, `has-slot:modem=yes` and `has-slot:system=no`. These flags alone cannot resolve the logical partition layout inside `super`.

| Reported name | Capacity | Interpretation |
|---|---:|---|
| `recovery_a`, `recovery_b` | 100 MiB each | 104,857,600 bytes each, contents unknown |
| `boot_a/b`, `vendor_boot_a/b` | 96 MiB each | Separate from recovery |
| `init_boot_a/b`, `dtbo_a/b` | 8 and 24 MiB respectively | Each size is per slot |
| `abl_a/b`, `uefi_a/b` | 1 and 5 MiB respectively | No binaries read |
| `vbmeta_a/b`, `vbmeta_system_a/b` | 64 KiB each | Key and rollback policy unknown |
| `super`, `swap`, `logdump` | 6 GiB, 3 GiB, 10 MiB | Single reported names |
| `userdata` | 44,976,438,784 bytes | Reported as F2FS. No filesystem access obtained |

All [47 type and size records](../data/partitions.csv) are included. Fifteen base names have A/B pairs, and 17 names lack a slot suffix. Byte counts take precedence over rounded MiB. This list describes what Fastboot shows and cannot establish total physical storage, file contents, image validity or a complete partition table.

**Preserve Slot B.** Slot A reported both successful and unbootable. Android's [A/B selection rules](https://source.android.com/docs/core/architecture/bootloader/updating) exclude an unbootable slot. Slot B was the only slot reported bootable. An idle snapshot status cannot prove that an update installed, that the device uses [Virtual A/B](https://source.android.com/docs/core/ota/virtual_ab/implement), or that either slot is backed up. A phone update preference cannot guarantee preservation of B.

## Boot menu UI observation

A photograph of the physical boot menu showed five rows:

1. `Continue Boot`
2. `Restart`
3. Highlighted third row (unreadable due to highlight saturation; automated OCR failed)
4. `Device Info` (opens a QR code screen with a private unit identifier and no unlock controls)
5. `Factory Reset`

If a unit naturally displays this menu again, reading row 3 without selecting it would clarify what options the bootloader exposes. Even a recovery or sideload entry would still require verified signature rules and compatible signed packages before any write.

## Normal USB, MTP, ADB, and BLE checks

- **USB enumeration in normal boot:** `VID:PID 18d1:4ee1`, product string `Muse Charm`, manufacturer `Meta`, `bcdDevice 0x0612` (USB descriptor version, not OS build), single interface `MTP` class/subclass/protocol `6/1/1`, 480 Mb/s.
- **MTP shared storage:** Some sessions timed out. Completed read-only MTP `OpenSession` / `GetStorageIDs` checks before and after a Wi-Fi update attempt, after taking an on-device camera photo, and across idle interrupt polling (`StoreAdded 0x4004`, `GetPartialObject` supported) returned zero shared volumes (`0x2008 InvalidStorageID` on all-storage object queries).
- **USB debugging & Settings UI:** Host `adb` showed no Charm transport. The device `Settings > Device > About this device` screen displays no interactive `Build number` entry and exposes no `Developer options`.
- **iPhone Meta AI Developer Mode:** Completing Wearables identity verification and enabling Developer Mode (`Settings > App Info > 5 taps`) in the iPhone Meta AI app had no effect on USB interfaces (`18d1:4ee1` MTP only) or Fastboot unlock permission (`unlocked=no`, `get_unlock_ability=0` at 16:07 PT).
- **Bluetooth:** A passive scan could not reliably attribute an advertising source to this unit. A paired audio accessory later demonstrated bidirectional volume control. See the [stock software observations](STOCK_ANDROID_AND_COMMUNITY.md) for the limits on browsing and file access.
