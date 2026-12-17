# Stock recovery, carrier tools, and public catalog audit

**No authenticated stock release or standalone recovery path for retail 6VA was identified through December 17, 2026.** The device displayed `20000.4700.5520`. The production fingerprint, OTA certificate and restore environment remain unknown. [False matches](../data/excluded-false-matches.json) and [source digests](../data/source-checks.json) record specific exclusions and controls.

## What the recovery sizes establish

The [measured layout](HARDWARE_AND_BOOTLOADER.md) includes dedicated `recovery_a` and `recovery_b` at **104,857,600 bytes each**. The earlier `has-slot:recovery` query failed. Qualcomm's [reference list of slot flags](https://git.codelinaro.org/api/v4/projects/12946/repository/files/QcomModulePkg%2FLibrary%2FFastbootLib%2FFastbootCmds.c/raw?ref=KERNEL.PLATFORM.5.0.r24-04600-kernel.0) at lines 501–515 publishes only boot, system and modem. This explains how the flag can be missing even when recovery has two slots.

The [kernel build default](https://github.com/facebookincubator/oculus-linux-kernel/blob/3aeea8b288d2d93d8fdefa2be19d795468819870/kernel_platform/soc-repo/kleaf-scripts/image_opts.bzl#L6) is 96 MiB for **boot**. The extra 4 MiB allocated to recovery cannot tell us whether it contains a kernel.

- Qualcomm's reference [VerifiedBoot.c](https://git.codelinaro.org/api/v4/projects/12946/repository/files/QcomModulePkg%2FLibrary%2Favb%2FVerifiedBoot.c/raw?ref=KERNEL.PLATFORM.5.0.r24-04600-kernel.0) shows a recovery header read even on some ordinary boots (lines 2615–2630). The list of partitions requested for verification depends on later conditions (lines 1607–1656 and 1684–1730). A header read establishes little about the validated image set.
- The reference supports both a recovery with its own kernel and a recovery that uses the boot kernel. In the latter case a v3 or newer header with zero kernel size matters. A v4 header by itself is insufficient. [BootLinux.c](https://git.codelinaro.org/api/v4/projects/12946/repository/files/QcomModulePkg%2FLibrary%2FBootLib%2FBootLinux.c/raw?ref=KERNEL.PLATFORM.5.0.r24-04600-kernel.0) lines 1993–2001 and 2033–2042 describe selection and possible use of `init_boot`. [Android's dedicated A/B example](https://source.android.com/docs/core/architecture/partitions/generic-boot#option-2) illustrates one arrangement. The actual 6VA headers remain unavailable.

## Official Meta and Verizon support scope

| Source | Documented scope | Recovery limit for custom firmware |
|---|---|---|
| [Meta Charm updates (`1344417131037633`)](https://www.meta.com/help/muse-charm/1344417131037633/) | Automatic updates over Wi-Fi / Meta AI phone app | Requires a booting OS; provides no downloadable OTA ZIP or computer flasher |
| [Meta Charm restart & reset (`1493849186174866`)](https://www.meta.com/help/muse-charm/1493849186174866/) | Soft restart, force restart (round + volume down 10s), and factory reset (UI or round + volume down 8s) | A reset erases user data. The guide offers no demonstrated repair for a broken boot partition |
| [Meta Quest Software Update Tool](https://www.meta.com/help/quest/software_update/) | WebUSB sideload recovery for Meta Quest 2, Quest 3S, Quest 3, and Quest Pro | Does not list Muse Charm |
| [Verizon Software Updates](https://www.verizon.com/support/software-updates/) & [SUA (`KB 80201`)](https://www.verizon.com/support/knowledge-base-80201/) | Desktop OS upgrade/repair assistant for Verizon smartphones and tablets (e.g., Samsung) | Zero Meta, Muse, or Charm entries; [Verizon `KB 313701`](https://www.verizon.com/support/knowledge-base-313701/) and [Charm FAQs](https://www.verizon.com/support/muse-charm-faqs/) cover restart, reset, and data plan only |

## Public catalog and repository sweep through December 14

The first survey found no attributable Solvang stock package. Counts describe the snapshots reviewed at the time.

- **Meta kernel & developer repositories:** [`facebookincubator/oculus-linux-kernel`](https://github.com/facebookincubator/oculus-linux-kernel/releases) (`muse-charm-kernel-main` at `3aeea8b288d2d93d8fdefa2be19d795468819870` and earlier `0550ee4eab`) has **`0` releases** and **`0` tags** via GitHub REST API; its three `.img` paths (`super.img`, `super_empty.img`, `system.img`) live under `kernel_platform/system/core/fastboot/testdata/`. Both [`meta/meta-wearables-dat-ios`](https://github.com/meta/meta-wearables-dat-ios) and [`meta/meta-wearables-dat-android`](https://github.com/meta/meta-wearables-dat-android) returned `0` issues mentioning `charm`, `muse`, `solvang`, `6VA`, `bootloader`, or `fastboot`.
- **Broad GitHub & code search:** Audited metadata across **154 GitHub releases (806 attached files)** across 21 projects, **9,376 branch paths** across 19 projects, **109** `"muse charm"` repositories (and **18** newly pushed Dec 12-13 repos), and global code searches for `"SW6 EMMC"`, `"2AGOZ-6VA"`, `"2.0.1.327.562"`, `"20000.4700.5520"`, and `"solvang"` + Fastboot terms (`0` code hits).
- **Android Dumps & OTA catalogs:** [`dumps.tadiphone.dev/dumps/facebook/`](https://dumps.tadiphone.dev/dumps/facebook/) and [`dumps.tadiphone.dev/dumps/oculus/`](https://dumps.tadiphone.dev/dumps/oculus/) list seven projects each with no `solvang`. [OTA Checker](https://otachecker.com/devices) lists zero matching devices or certificates.
- **Distribution catalogs & upstream BSP indexes:**
  - [Google Play `supported_devices.html`](https://storage.googleapis.com/play_public/supported_devices.html): 55,097 entries; two `Charm` rows belong to `Motorola MB502` and `HP Slate 7 VoiceTab Ultra`, zero Meta rows.
  - [AOSP `device/`](https://android.googlesource.com/device/): 199 public projects; no Meta, Facebook, Oculus, or `solvang` tree.
  - [LVFS `fwupd` metadata](https://github.com/fwupd/fwupd/blob/main/data/remotes.d/lvfs.conf): 4,538 components, 11,308 release entries; zero matches.
  - Qualcomm Yocto ([`qualcomm-linux/meta-qcom`](https://github.com/qualcomm-linux/meta-qcom)), Debian boards ([`qcom-deb-images`](https://github.com/qualcomm-linux/qcom-deb-images)), CodeLinaro (`Qualcomm_Linux`, `qli-ci/flashable-binaries`), `quic` / `qualcomm-linux` GitHub searches (`vienna`, `sw6100`), Linux-firmware [`WHENCE`](https://gitlab.com/kernel-firmware/linux-firmware/-/raw/main/WHENCE), Debian [`firmware-qcom-soc`](https://packages.debian.org/sid/all/firmware-qcom-soc/filelist), Arch [`linux-firmware-qcom`](https://archlinux.org/packages/core/any/linux-firmware-qcom/files/), Internet Archive (1,199 filenames across 8 search hits), GitLab, and Hugging Face: zero matching `6VA` / `solvang` firmware artifacts.
- **Companion app & normal update transport checks:** Deep binary/ZIP inspection of a publicly distributed Android Meta AI companion bundle (`com.facebook.stella`, 26 APKs, 7,576 member files, 274 nested ZIP members) yielded zero Android boot, `vendor_boot`, AVB, sparse, or `CrAU` OTA payloads. On the Mac, paired iPhone Finder File Sharing listed neither Meta AI nor Muse, and normal Charm USB MTP connections returned zero shared volumes both before and after a metered Wi-Fi update transfer (`20000.4700.5520` stayed unchanged before and after).

## December 16–17 follow-up

These checks overlap earlier searches. The counts should not be added together.

| Source | What we checked | Result |
|---|---|---|
| [Pinned community Android OTA catalog](https://github.com/mouseos/ota-archive/tree/232f083d2d92fbe04fc0a4a8d142786a39b809a4/OTA) | 3,440 metadata records, including 660 full and 2,780 incremental entries. 3,408 distinct source, target and URL combinations | No identifier matches. This covered catalog data without downloading the listed firmware. |
| [Community firmware directory](https://files.cocaine.trade/firmware/meta/) | 844 ZIP names across seven directories | 836 Quest, eight Display. No Solvang entry. |
| Android Dumps and GitHub | 14 Facebook and Oculus dump projects, 293 assets across 98 releases in 23 accessible projects | No matching image. One unavailable release page and failed search endpoints were excluded from negative results. |
| Kernel Git trees | 12 saved revisions, 183,328 paths at the [tip](https://github.com/facebookincubator/oculus-linux-kernel/tree/3aeea8b288d2d93d8fdefa2be19d795468819870) | Image paths were test data. Public GSI key objects matched a Qualcomm reference. Neither establishes the retail trust policy. |
| Companion apps and local archive | [Android app study and MTP observations](STOCK_ANDROID_AND_COMMUNITY.md) | Update-related strings in the phone app. Only three synthetic packages in the local test archive. No attributable payload. |

Searches included product, retail SKU, FCC ID, software labels and the two [predicted build numbers](BUILD_NUMBERS.md). No attributable full or incremental OTA, factory archive, production build properties, target-files bundle, product manifest or independent recovery utility surfaced. These are bounded search results. A public search also missed a known kernel commit.

### Why the same size can identify the wrong product

We reviewed the first 128 KiB of `greatwhite_65394930092600080.zip` listed in the [Ray-Ban Display archive](https://cocaine.trade/Ray-Ban_Display_firmware). A separate check used the actual metadata and payload prefix in a temporary wrapper after an initial synthetic reconstruction. The [read receipt](../data/source-checks.json) gives the byte range, SHA-256 and digest of the 97,191-byte manifest. No firmware is redistributed.

The manifest named 33 partitions, including `abl` and a **100 MiB recovery**. Fourteen declared extents fit the measured Charm capacities, 19 were unknown and none exceeded the limits. Device metadata identified **greatwhite**. The result was `no_solvang_reference`. This is a useful negative control. A matching recovery size and zero oversized entries still described the wrong product. The header check did not authenticate the archive.

A published unpacked directory can omit a partition that appears in the original manifest. Keep the original package and provenance privately for any future authorized review. A package described as full may still omit a partition of interest.

## Verified non-matching projects (false leads to skip)

| Project or listing | Actual target hardware | Reason excluded |
|---|---|---|
| [`facebookincubator/muse-gadget-sdk`](https://github.com/facebookincubator/muse-gadget-sdk) | DIY ESP32, Linux, Zephyr boards (25 Web Serial profiles) | Community gadget SDK; does not target retail `6VA` bootloader |
| [`lipesouzalima/muse-charm-175c-ota`](https://github.com/lipesouzalima/muse-charm-175c-ota/releases) | Waveshare `ESP32-S3-Touch-AMOLED-1.75C` (`waveshare_s3_175c`) | Verified 1.0.0/1.0.1 OTA manifests target ESP32-S3 |
| [`dayvson/muse-charm-apps`](https://github.com/dayvson/muse-charm-apps) | Waveshare `ESP32-S3-Touch-AMOLED-1.75C` | Same 466x466 ESP32-S3 dev board, incompatible with Qualcomm ARM64 |
| [`EazyLee30/muse-charm`](https://github.com/EazyLee30/muse-charm/releases) | Waveshare `ESP32-S3-RLCD-4.2` (`rlcd42`) | Factory binaries target ESP32-S3 reflective LCD |
| [`mscat-app/muse-charm-research`](https://github.com/mscat-app/muse-charm-research) | DT Ultra 4 Pro watch (`Actions ATS3085S`) | Unrelated smartwatch MCU and recovery tools |
| [`alexsludds/opencharm`](https://github.com/alexsludds/opencharm) | LOKMAT APPLLP 4 Pro (Android 8.1 watch) | Uses `muse-gadget-sdk` community gadget protocol |
| [`opencharm-labs/opencharm`](https://github.com/opencharm-labs/opencharm/blob/main/OPENCHARM.md) | Waveshare ESP32-S3 board | DIY ESP32-S3 hardware |
| [`henryleonardv/DFR1221-MuseCharm`](https://github.com/henryleonardv/DFR1221-MuseCharm) | DFRobot 1.85-inch display board | Microcontroller dev board |
| [`kmnoh12/muse-charm-watch`](https://github.com/kmnoh12/muse-charm-watch/blob/HEAD/NOTES.md) | Samsung Galaxy Watch8 | Smartwatch demo project |
| [`cocaine.trade`](https://cocaine.trade/Ray-Ban_Display_firmware) (`greatwhite` / `eureka`) | Meta Ray-Ban Display (`greatwhite`), Quest 3 (`eureka`) | Different Meta hardware platforms |

## Checking a future candidate package offline

Run these locally on a copy of a candidate from a legitimate public source. The tools do not install or execute its contents.

```sh
python3 -B tools/check_package.py /path/to/candidate.zip
python3 -B tools/check_ota.py /path/to/candidate.zip
```

1. [Archive inventory](../tools/check_package.py) records SHA-256, ZIP member names, common image names and selected runtime firmware names. Its historical `declared_target` field uses the text `pre-device` label. Treat this only as an applicability hint. An image nested in a payload will not appear as a standalone ZIP member.
2. [OTA reader](../tools/check_ota.py) reads Android text or protobuf metadata, including standalone files named `metadata` and `metadata.pb`. It distinguishes source, destination, a label without a fingerprint and conflicting devices. A source-only reference can help identify an earlier build. It cannot identify what the archive delivers. `candidate_number_match` refers to the current label and its proposed numeric form.
3. Where a standard `payload.bin` exists, the reader checks declared target sizes in the [CrAU v2 manifest](https://android.googlesource.com/platform/system/update_engine/+/refs/heads/android16-release/update_metadata.proto#275) against the [47 observed entries](../data/partitions.csv) and 15 paired aliases. A payload can refer to `recovery` without a slot suffix. For other formats, compare the raw or expanded extent independently. Compressed ZIP size is unsuitable.
4. The reader supports stored and DEFLATE entries, up to 1 MiB per metadata file and a 24 MiB manifest. Exit 2 means inconclusive input. Successful output still reports `trust=unverified`, `package_completeness=unknown` and `installed_version_confirmed=false`. The tests use synthetic archives.

To establish stock recovery we still need a trusted model and release binding, authenticated package and image signatures, rollback compatibility, coverage of the required partitions and a supported way to restore them if Android fails to start. An incremental update can require intact source partitions. A factory reset, a matching size, a checksum alone or a source code reference to sideloading provides no such guarantee. Preserve the known bootable slot.
