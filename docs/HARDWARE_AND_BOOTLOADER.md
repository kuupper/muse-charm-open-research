# Hardware identity, USB modes, and read-only Fastboot state

This document records verified physical measurements from a single retail Meta Muse Charm (`6VA`) running user-reported software `20000.4700.5520`, paired with Meta AI mobile app build `v2` / `2.0.1.327.562`. All Fastboot checks used read-only `getvar` allowlists only. No writes, unlocks, slot switches, or configuration changes occurred.

Raw machine-readable capture: [data/fastboot-status.json](../data/fastboot-status.json).

## Hardware and regulatory identity

| Item | Value | Source |
|---|---|---|
| Product / E-label model | `6VA` | Retail device Settings and E-label |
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
| `variant` | `SW6 EMMC` | `0` | 64 GB eMMC storage |
| `hw-revision` | `10000` | `0` | Generic across inspected state; does not map to a single DTBO |
| `is-userspace` | `no` | `0` | Native bootloader `fastboot`, not `fastbootd` |
| `unlocked` | `no` | `0` | Locked state across all checks |
| `get_unlock_ability` | `0` | `0` | Checked at 15:18 PT before iPhone Meta AI Developer Mode and at 16:07 PT while iPhone Developer Mode stayed enabled |
| `secure` | `yes` | `0` | Signature verification enforced by bootloader self-report |
| `version-bootloader` | Empty reply | `0` | Does not disclose bootloader build string |
| `slot-count` | `2` | `0` | Dual-slot layout |
| `current-slot` | `b` | `0` | **Keep Slot B selected** |
| `has-slot:boot` | `yes` | `0` | Slotted boot partition |
| `snapshot-update-status` | `none` | `0` | Neither merging nor snapshotted |
| `slot-successful:a` / `slot-unbootable:a` / `slot-retry-count:a` | `yes` / **`yes`** / `6` | `0` | **Slot A is marked unbootable despite `successful=yes`. Do not switch to A or treat A as a spare.** |
| `slot-successful:b` / `slot-unbootable:b` / `slot-retry-count:b` | `yes` / **`no`** / `6` | `0` | Only bootable slot |
| `sku` | `FAILED (remote: 'GetVar Variable Not found')` | `0` | Bootloader does not expose `sku`; resolved via strict parser (`resolve_status.py` pattern) |
| `has-slot:recovery` | Device failure marker | `0` | Recovery partition layout remains unknown |

Under Android's [A/B boot selection rules](https://source.android.com/docs/core/architecture/bootloader/updating) and [A/B definition](https://source.android.com/docs/core/ota/ab), an unbootable slot is excluded even if `successful=yes`. Leaving Slot B selected is mandatory until an independent full stock restore procedure exists.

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
- **MTP shared storage:** Multiple read-only MTP `OpenSession` / `GetStorageIDs` checks before and after a Wi-Fi update attempt, after taking an on-device camera photo, and across idle interrupt polling (`StoreAdded 0x4004`, `GetPartialObject` supported) returned zero shared volumes (`0x2008 InvalidStorageID` on all-storage object queries).
- **USB debugging & Settings UI:** Host `adb` lists no Muse Charm transport (`adb` stays unresponsive per both local checks and community reports). The device `Settings > Device > About this device` screen displays no interactive `Build number` entry and exposes no `Developer options`.
- **iPhone Meta AI Developer Mode:** Completing Wearables identity verification and enabling Developer Mode (`Settings > App Info > 5 taps`) in the iPhone Meta AI app had no effect on USB interfaces (`18d1:4ee1` MTP only) or Fastboot unlock permission (`unlocked=no`, `get_unlock_ability=0` at 16:07 PT).
- **Bluetooth Low Energy check:** Read-only local scans showed no exposed `0x180A` Device Information service name for the Charm; Meta documents Bluetooth on Charm as an audio accessory interface, not general file export.
