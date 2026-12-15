# Open questions and how contributors can help

This list tracks the concrete evidence missing before custom Linux or modified Android firmware can safely run on a retail Meta Muse Charm (`6VA`). Read [CONTRIBUTING.md](../CONTRIBUTING.md) before testing on physical hardware.

## 1. Owner bootloader authorization (`unlocked=no`, `get_unlock_ability=0`)

- **Current state:** Retail hardware reports `secure=yes`, `unlocked=no`, and `get_unlock_ability=0` both before and after iPhone Meta AI Developer Mode. Settings on the Charm exposes neither `Build number` nor `Developer options`, and standard AOSP `avb_custom_key` requires `UNLOCKED` state first (`external/avb/README.md`).
- **Missing evidence:**
  - A documented retail `6VA` control that sets `get_unlock_ability` to `1`, OR
  - An official Meta-signed unlock / developer release (`Oculus Go` precedent: `adb sideload unlocked_build.zip`), OR
  - Public technical evidence showing whether `Solvang` supports user-settable root of trust (`YELLOW` boot state / key attestation) on locked hardware.

## 2. Independent full stock restoration (Slot A is unbootable)

- **Current state:** Inspected retail hardware has `current-slot=b`, `slot-unbootable:b=no`, and **`slot-unbootable:a=yes`** (`slot-successful:a=yes`). `has-slot:recovery` returned a failure marker, `version-bootloader` returned empty, and zero authentic `6VA` stock packages, EDL programmers, or host restore utilities exist publicly across Meta, Verizon, GitHub, AOSP, LVFS, or Qualcomm catalogs.
- **Missing evidence:**
  - An authentic, model-specific full stock image (with verifiable signature, partition layout, and checksum) plus a recovery procedure that does **not** require a booting Android OS (paired OTA updates and factory reset do not recover broken boot partitions).
  - Read-only confirmation from other `6VA` owners on whether `slot-unbootable:a=yes` is common across fresh retail units.

## 3. Exact board SKU (`qcom,oem-id`) and missing DSP/display blobs

- **Current state:** All `30` published `solvang` DTBO overlays share `qcom,board-id = <0x10024 0x0>`, merge to 7 non-identity profiles, and include a 12-board `FF` thermal configuration whose source warns mismatched hardware can misread skin temperature by roughly 36 °C. Bootloader `getvar:sku` failed with `Variable Not found`. Separately, 13 referenced runtime firmware blobs (`dcp.mbn`, `adsp.mdt`, `adsp_dtb.mdt`, `lpai_wm_edbv0_1.mdt`, `lpai_am_p1.mdt`, modem/compute/IPA/PMIC images) are absent from the public GPL kernel repository.
- **Missing evidence:**
  - How a stock Charm or authorized Meta utility exposes `Build.ODM_SKU` (`ro.boot.product.hardware.sku`) or `qcom,oem-id` for retail `V2` hardware so `tools/match_board.py` can identify a single DTBO cleanly.
  - Verifiable provenance for required proprietary DSP (`ADSP`, `LPAI`, `CDSP`), modem, and display (`dcp.mbn`) binaries needed for real hardware probes beyond QEMU.

## 4. Non-destructive retail menu & WebView capabilities

- **Boot menu item 3:** On the five-row boot menu (`Continue Boot`, `Restart`, highlighted row 3, `Device Info`, `Factory Reset`), the highlighted middle label was washed out in the inspected photo. Anyone naturally visiting that menu can read row 3 safely without selecting it.
- **Stock Muse Spaces & USB audio telemetry:** Beyond custom firmware, contributors using stock software can test and document real Space capabilities (outbound HTTPS `fetch`, persistent storage across close, screen-off audio behavior, physical volume rocker delivery, and whether USB-C OTG powers passive 3.5 mm DACs on retail builds).
