# Owner signing keys, AVB verification, and bootloader readback

This note examines whether a locked retail `6VA` Charm can accept an owner-controlled Android Verified Boot (AVB) key, a locally signed kernel image, or an unlocked developer release based on public source code, AOSP documentation, and physical Fastboot state.

## Summary verdict

**No owner-key enrollment or unlock authorization is verified for retail `6VA`.** Physical checks returned `unlocked=no`, `get_unlock_ability=0`, and `secure=yes`, while public kernel build rules use upstream test keys (`testkey_rsa4096.pem`) that grant no trust on retail hardware.

## Verified Boot rules vs. Pixel reference behavior

In AOSP's [Verified Boot device-state specification](https://source.android.com/docs/security/features/verifiedboot/device-state#user-settable-root-of-trust), user-settable root of trust (`avb_custom_key`) is **optional** for OEMs. Where implemented (as documented in Google's Pixel 2 and later section of [`external/avb/README.md`](https://github.com/facebookincubator/oculus-linux-kernel/blob/3aeea8b288d2d93d8fdefa2be19d795468819870/kernel_platform/external/avb/README.md#L1137-L1157)):

- Flashing or erasing `avb_custom_key` **works only in the `UNLOCKED` state**.
- Once an owner key is enrolled and the bootloader is re-locked, every boot using that custom key displays a mandatory **YELLOW warning screen** ([Verified Boot boot flow](https://source.android.com/docs/security/features/verifiedboot/boot-flow)).

That documentation describes Google's Pixel reference implementation, not a guarantee that Solvang implements `avb_custom_key`. With `unlocked=no` and `get_unlock_ability=0`, a retail unit would first need either a supported unlock path (`get_unlock_ability=1`) or a manufacturer-signed developer release enabling owner unlock.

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

## Historical Meta precedent (Oculus Go)

Meta previously unlocked an otherwise retail-locked Qualcomm Android headset (`Oculus Go`, codename `Pacific`) on October 21, 2021 ([Unlocking Oculus Go](https://developers.meta.com/vr/blog/unlocking-oculus-go/)). That official workflow required:

1. Meta publishing a signed `unlocked_build.zip` package installed via `adb sideload unlocked_build.zip`.
2. Running `fastboot oem unlock` (wiping all data, permanently ending OTA updates, and showing a persistent boot warning if `boot.img` lacked an Oculus signature).

No equivalent `unlocked_build.zip` or developer-unlock post exists for Muse Charm (`6VA`) across `developers.meta.com`, `meta` GitHub repositories, or `facebookincubator` repositories.

## Missing bootloader source and Fastboot readback limits

- **Absent ABL / bootloader source:** While [`abl.bzl`](https://github.com/facebookincubator/oculus-linux-kernel/blob/3aeea8b288d2d93d8fdefa2be19d795468819870/kernel_platform/soc-repo/kleaf-scripts/abl.bzl#L11-L13) and `build_with_bazel.py` reference `//bootable/bootloader/edk2:<target>_abl`, `//bootable/libbootloader:gbl_efi_dist`, and `vm-bootloader/gvm-pilsplitter.sh`, none of those directories exist in the `183,328`-path GPL snapshot. Generic Arm Trusted Firmware (`sc7180`/`sc7280`) and AOSP `system/core/fastboot` sources are present, not Charm's shipped `ABL` or `XBL`.
- **Userspace `fastboot` `fetch` limits:** In [`system/core/fastboot/device/commands.cpp`](https://github.com/facebookincubator/oculus-linux-kernel/blob/3aeea8b288d2d93d8fdefa2be19d795468819870/kernel_platform/system/core/fastboot/device/commands.cpp#L752-L759), readback rejects locked devices and restricts [`vendor_boot` partition reads](https://github.com/facebookincubator/oculus-linux-kernel/blob/3aeea8b288d2d93d8fdefa2be19d795468819870/kernel_platform/system/core/fastboot/device/commands.cpp#L897-L901) (`vendor_boot`, `vendor_boot_a`, `vendor_boot_b`) to debuggable/unlocked `fastbootd` targets, never exporting the bootloader itself.

## What would change this conclusion

1. A documented retail `6VA` OEM unlock toggle (or confirmed `Build.java` / Settings flow yielding `get_unlock_ability=1`).
2. An official Meta-signed unlock or developer build for `6VA`.
3. A verified retail hardware attestation (`SelfSigned` / `YELLOW` boot state with matching owner key digest) demonstrating owner-key enrollment on locked hardware.
