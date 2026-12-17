# Owner signing keys, AVB verification, and bootloader readback

This note examines whether a locked retail `6VA` Charm can accept an owner-controlled Android Verified Boot (AVB) key, a locally signed kernel image, or an unlocked developer release based on public source code, AOSP documentation, and physical Fastboot state.

## Summary verdict

**No owner-key enrollment or unlock authorization is verified for retail `6VA`.** Physical checks returned `unlocked=no`, `get_unlock_ability=0`, and `secure=yes`, while public kernel build rules use upstream test keys (`testkey_rsa4096.pem`) that grant no trust on retail hardware.

## AOSP rules and the Pixel implementation

In AOSP's [Verified Boot device-state specification](https://source.android.com/docs/security/features/verifiedboot/device-state#user-settable-root-of-trust), user-settable root of trust (`avb_custom_key`) is **optional** for OEMs. Where implemented (as documented in Google's Pixel 2 and later section of [`external/avb/README.md`](https://github.com/facebookincubator/oculus-linux-kernel/blob/3aeea8b288d2d93d8fdefa2be19d795468819870/kernel_platform/external/avb/README.md#L1137-L1157)):

- Flashing or erasing `avb_custom_key` requires the **`UNLOCKED` state**.
- Once an owner key is enrolled and the bootloader is re-locked, every boot using that custom key displays a mandatory **YELLOW warning screen** ([Verified Boot boot flow](https://source.android.com/docs/security/features/verifiedboot/boot-flow)).

The Pixel implementation gives no guarantee that Solvang implements `avb_custom_key`. With `unlocked=no` and `get_unlock_ability=0`, the standard unlock path is currently unavailable on this unit.

## Audit of `oculus-linux-kernel` AVB and init code

An offline Git blob audit compared both public `muse-charm-kernel-main` snapshots (`20000.4700.5520` at [`3aeea8b288`](https://github.com/facebookincubator/oculus-linux-kernel/tree/3aeea8b288d2d93d8fdefa2be19d795468819870/kernel_platform/external/avb) and `7876.2900.5520` at [`0550ee4eab`](https://github.com/facebookincubator/oculus-linux-kernel/tree/0550ee4eabc5de038ed78e43db50b99b8b91e6b9/kernel_platform/external/avb)):

| Comparison category | Files matched | Finding |
|---|---|---|
| Google Android 16 `r1` (`external/avb`) | 153 | Byte-for-byte match including generic `README.md` (`avb_custom_key`) and `libavb/avb_ops.h` |
| Google Android 16 `r3` | 10 | Build ordering, hash file moves, Rust changes |
| Google Android 16 `r4` | 4 | Rust descriptor flag conversions |
| Charm-unique AVB files | **0** | All 167 published AVB files match upstream AOSP tags |

Additional source checks across **179,229 text paths** (excluding symlinks, binary files, and certificate/key files):

- **`BOARD_AVB_BOOT_KEY_PATH` and `avb_custom_key`:** Appear only in unmodified upstream `external/avb/README.md`, with zero `Solvang`, `Vienna`, or `kernel_platform/meta/` matches.
- **`ro.oem_unlock_supported`:** Appears only in generic [`system/core/init/init.cpp`](https://github.com/facebookincubator/oculus-linux-kernel/blob/3aeea8b288d2d93d8fdefa2be19d795468819870/kernel_platform/system/core/init/init.cpp#L649-L656) (defaults to `false` unless set by production properties) and a property serializer unit test.
- **`OemUnlockPreferenceController.java` and Android 16 CDD:** [Android 16 CDD 6.1 and 6.2](https://source.android.com/docs/compatibility/16/android-16-cdd#62_developer_options) govern debugging options on Android-compatible devices separately from OEM unlock support ([Android Compatibility FAQ](https://source.android.com/docs/compatibility/compatibility-faq)). Whether retail Charm claims Android compatibility or sets `ro.oem_unlock_supported` remains unknown.
- **Signing in Kleaf build rules:** [`android_build.bzl`](https://github.com/facebookincubator/oculus-linux-kernel/blob/3aeea8b288d2d93d8fdefa2be19d795468819870/kernel_platform/soc-repo/kleaf-scripts/android_build.bzl#L186-L196) and [`avb_boot_img.bzl`](https://github.com/facebookincubator/oculus-linux-kernel/blob/3aeea8b288d2d93d8fdefa2be19d795468819870/kernel_platform/soc-repo/kleaf-scripts/avb_boot_img.bzl#L7-L46) sign generated boot images using `//tools/mkbootimg:gki/testdata/testkey_rsa4096.pem` and placeholder `androidboot` metadata (`os_version:13`, `2023-05-05`). These are local build-time defaults and do not confer retail trust.
- **`cert.rs` optional authenticated unlock:** Upstream `kernel_platform/external/avb/rust/src/cert.rs` includes generic AVB authenticated unlock types, with zero wiring or Solvang usage in published source. ("unlock bootloader" hits elsewhere in the tree belong to Atmel touchscreen controller drivers.)

## What is present in the bootloader build graph?

The public [Solvang target](https://github.com/facebookincubator/oculus-linux-kernel/blob/3aeea8b288d2d93d8fdefa2be19d795468819870/kernel_platform/soc-repo/kleaf-scripts/targets/solvang.bzl#L49-L59) invokes a [common Android rule](https://github.com/facebookincubator/oculus-linux-kernel/blob/3aeea8b288d2d93d8fdefa2be19d795468819870/kernel_platform/soc-repo/kleaf-scripts/android_build.bzl#L117-L120) referencing EDK2 targets. An output permission pattern for `LinuxLoader*` applies to the kernel distribution. [ABL has a separate distribution rule](https://github.com/facebookincubator/oculus-linux-kernel/blob/3aeea8b288d2d93d8fdefa2be19d795468819870/kernel_platform/soc-repo/kleaf-scripts/abl.bzl#L11-L18). The 183,328-entry public kernel snapshot lacks the referenced bootloader tree and a production Solvang ABL or XBL image. The readout's `kernel=uefi` is consistent with this family.

Qualcomm's [KERNEL.PLATFORM.5.0.r24-04600-kernel.0 manifest](https://git.codelinaro.org/api/v4/projects/29372/repository/files/KERNEL.PLATFORM.5.0.r24-04600-kernel.0.xml/raw?ref=release) lists 55 projects and pins EDK2 at `0e0d47cbebd5cbb37da212d80fd6fe122fbb7a5a`. It contains no Solvang name. [Source checks](../data/source-checks.json) record the XML digest. The reference restricts operations while locked. The production revision, enabled features and any vendor policy changes remain unknown.

An ARM64 layout check of Qualcomm's [DeviceInfo structure](https://git.codelinaro.org/api/v4/projects/12946/repository/files/QcomModulePkg%2FInclude%2FLibrary%2FDeviceInfo.h/raw?ref=KERNEL.PLATFORM.5.0.r24-04600-kernel.0) measured 3,344 bytes with either setting of `AUTO_VIRT_ABL`, assuming natural alignment, byte-sized BOOLEAN and CHAR8, and eight-byte UINTN. Fitting inside the measured 4,096-byte `devinfo` partition cannot identify its contents.

The kernel tree also includes [userspace Fastboot code](https://github.com/facebookincubator/oculus-linux-kernel/blob/3aeea8b288d2d93d8fdefa2be19d795468819870/kernel_platform/system/core/fastboot/device/commands.cpp#L752-L759). Its lock checks restrict writes, changes of active slot and readback. The [partition filter](https://github.com/facebookincubator/oculus-linux-kernel/blob/3aeea8b288d2d93d8fdefa2be19d795468819870/kernel_platform/system/core/fastboot/device/commands.cpp#L897-L901) covers vendor boot images. The physical menu reported `is-userspace=no`, so this code cannot establish what the running bootloader implements.

## Build capability, permission and lock state

| Question | What we know on Solvang |
|---|---|
| Does the Android build declare OEM unlocking support? | `ro.oem_unlock_supported` is unknown. The kernel source, public overlays and existence of an `frp` partition do not settle the runtime properties. |
| Is standard unlocking allowed now? | All seven [saved permission readings](../data/fastboot-dec16.json) were zero. [AOSP](https://source.android.com/docs/core/architecture/bootloader/locking_unlocking) requires permission before the standard unlock request can proceed. |
| Is the device already unlocked? | `unlocked=no`, including the later general readout. |
| Can the owner enroll a signing key? | No public 6VA enrollment procedure or retail evidence found. |

The published overlays include hardware identifiers. No production system, vendor or ODM property set, complete Android product configuration, or matching target-files package was recovered. The [Qualcomm comparison and Android source trail](ANDROID_SOURCE_TRAIL.md) show which defaults we could trace and where the release evidence ends.

### Comparison with six Android builds on other hardware

We checked ten public property files. The [URLs, SHA-256 digests and literal results](../data/related-builds.json) allow independent comparison. These are third-party copies. The digests identify the bytes checked. We did not authenticate their vendor signing lineage or measure those devices.

| Product | Sampled system files | `ro.oem_unlock_supported` in system | Additional ODM observations |
|---|---:|---|---|
| Ray-Ban Display (`greatwhite`), Android 14 | 2 | `1` in both | `1` in both |
| Quest 3S (`panther`), Quest 3 (`eureka`), Quest Pro (`seacliff`), Android 12 | 3 | `1` in all three | No literal in the sampled panther and eureka ODM files |
| Quest 2 (`hollywood`), Android 10 | 1 | Absent | No file assessed |

An absent literal in one file leaves the effective runtime value unresolved. A value of `1` still leaves the permission, user interface and bootloader decision to establish. The [VINTF model](https://source.android.com/docs/core/architecture/vintf/objects) also permits multiple manifest fragments. A search of a single vendor manifest cannot rule out an OEM lock service.

A separate static comparison reported a different command set in a Display bootloader. We could not independently reproduce that binary comparison from the saved checks. The physical Charm answered the standard permission query. This is stronger evidence for that particular behavior than an analogy to another product.

## Historical precedent and remaining evidence

[Oculus Go](https://developers.meta.com/vr/blog/unlocking-oculus-go/) received a product-specific signed developer release in October 2021. We found no comparable documented release for 6VA. The Go package belongs to another device.

A supported retail developer release, documented 6VA owner-key policy or independently attributable owner enrollment result could change this assessment. Any installation still needs a [verified recovery procedure](STOCK_RECOVERY_AND_OTA.md). No unlock, key enrollment or boot experiment was performed on the retail unit.
