# Stock recovery, carrier tools, and public catalog audit

This note documents every official recovery guide, carrier utility, kernel release endpoint, firmware archive, and lookalike repository checked through December 14, 2026 in search of an authentic stock restore package for retail Muse Charm (`6VA`, `solvang`, reported build `20000.4700.5520`).

Machine-readable false-match ledger: [data/excluded-false-matches.json](../data/excluded-false-matches.json).

## Official Meta and Verizon support scope

| Source | Documented scope | Recovery limit for custom firmware |
|---|---|---|
| [Meta Charm updates (`1344417131037633`)](https://www.meta.com/help/muse-charm/1344417131037633/) | Automatic updates over Wi-Fi / Meta AI phone app | Requires a booting OS; provides no downloadable OTA ZIP or computer flasher |
| [Meta Charm restart & reset (`1493849186174866`)](https://www.meta.com/help/muse-charm/1493849186174866/) | Soft restart, force restart (round + volume down 10s), and factory reset (UI or round + volume down 8s) | Erases local user data and enrolled fingerprints only; does not restore broken boot or kernel partitions |
| [Meta Quest Software Update Tool](https://www.meta.com/help/quest/software_update/) | WebUSB sideload recovery for Meta Quest 2, Quest 3S, Quest 3, and Quest Pro | Does not list Muse Charm |
| [Verizon Software Updates](https://www.verizon.com/support/software-updates/) & [SUA (`KB 80201`)](https://www.verizon.com/support/knowledge-base-80201/) | Desktop OS upgrade/repair assistant for Verizon smartphones and tablets (e.g., Samsung) | Zero Meta, Muse, or Charm entries; [Verizon `KB 313701`](https://www.verizon.com/support/knowledge-base-313701/) and [Charm FAQs](https://www.verizon.com/support/muse-charm-faqs/) cover restart, reset, and data plan only |

## Public catalog and repository sweep

No authentic `6VA` / `solvang` stock image, factory ZIP, or bootloader binary was found across any checked public index:

- **Meta kernel & developer repositories:** [`facebookincubator/oculus-linux-kernel`](https://github.com/facebookincubator/oculus-linux-kernel/releases) (`muse-charm-kernel-main` at `3aeea8b288d2d93d8fdefa2be19d795468819870` and earlier `0550ee4eab`) has **`0` releases** and **`0` tags** via GitHub REST API; its three `.img` paths (`super.img`, `super_empty.img`, `system.img`) live under `kernel_platform/system/core/fastboot/testdata/`. Both [`meta/meta-wearables-dat-ios`](https://github.com/meta/meta-wearables-dat-ios) and [`meta/meta-wearables-dat-android`](https://github.com/meta/meta-wearables-dat-android) returned `0` issues mentioning `charm`, `muse`, `solvang`, `6VA`, `bootloader`, or `fastboot`.
- **Broad GitHub & code search:** Audited metadata across **154 GitHub releases (806 attached files)** across 21 projects, **9,376 branch paths** across 19 projects, **109** `"muse charm"` repositories (and **18** newly pushed Dec 12-13 repos), and global code searches for `"SW6 EMMC"`, `"2AGOZ-6VA"`, `"2.0.1.327.562"`, `"20000.4700.5520"`, and `"solvang"` + Fastboot terms (`0` code hits).
- **Android Dumps & OTA catalogs:** [`dumps.tadiphone.dev/dumps/facebook/`](https://dumps.tadiphone.dev/dumps/facebook/) and [`dumps.tadiphone.dev/dumps/oculus/`](https://dumps.tadiphone.dev/dumps/oculus/) list seven projects each with no `solvang`. [OTA Checker](https://otachecker.com/devices) lists zero matching devices or certificates.
- **Distribution catalogs & upstream BSP indexes:**
  - [Google Play `supported_devices.html`](https://storage.googleapis.com/play_public/supported_devices.html): 55,097 entries; two `Charm` rows belong to `Motorola MB502` and `HP Slate 7 VoiceTab Ultra`, zero Meta rows.
  - [AOSP `device/`](https://android.googlesource.com/device/): 199 public projects; no Meta, Facebook, Oculus, or `solvang` tree.
  - [LVFS `fwupd` metadata](https://github.com/fwupd/fwupd/blob/main/data/remotes.d/lvfs.conf): 4,538 components, 11,308 release entries; zero matches.
  - Qualcomm Yocto ([`qualcomm-linux/meta-qcom`](https://github.com/qualcomm-linux/meta-qcom)), Debian boards ([`qcom-deb-images`](https://github.com/qualcomm-linux/qcom-deb-images)), CodeLinaro (`Qualcomm_Linux`, `qli-ci/flashable-binaries`), `quic` / `qualcomm-linux` GitHub searches (`vienna`, `sw6100`), Linux-firmware [`WHENCE`](https://gitlab.com/kernel-firmware/linux-firmware/-/raw/main/WHENCE), Debian [`firmware-qcom-soc`](https://packages.debian.org/sid/all/firmware-qcom-soc/filelist), Arch [`linux-firmware-qcom`](https://archlinux.org/packages/core/any/linux-firmware-qcom/files/), Internet Archive (1,199 filenames across 8 search hits), GitLab, and Hugging Face: zero matching `6VA` / `solvang` firmware artifacts.
- **Companion app & normal update transport checks:** Deep binary/ZIP inspection of a publicly distributed Android Meta AI companion bundle (`com.facebook.stella`, 26 APKs, 7,576 member files, 274 nested ZIP members) yielded zero Android boot, `vendor_boot`, AVB, sparse, or `CrAU` OTA payloads. On the Mac, paired iPhone Finder File Sharing listed neither Meta AI nor Muse, and normal Charm USB MTP connections returned zero shared volumes both before and after a metered Wi-Fi update transfer (`20000.4700.5520` stayed unchanged before and after).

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

If a legitimate Meta OTA or factory archive surfaces later, inspect it locally without executing payloads or touching the Charm:

```sh
python3 -B tools/check_package.py /path/to/candidate.zip
```

`tools/check_package.py` computes the SHA-256 digest, checks `META-INF/com/android/metadata` for `pre-device=solvang`, flags incremental `pre-build*` constraints, and inventories missing runtime firmware names (`dcp.mbn`, `adsp.mdt`, `adsp_dtb.mdt`, `lpai_wm_edbv0_1.mdt`, `lpai_am_p1.mdt`) and Android partition images (`boot.img`, `vendor_boot.img`, `init_boot.img`, `vbmeta.img`, `payload.bin`). An incremental OTA requiring intact source partitions does not provide standalone brick recovery.
