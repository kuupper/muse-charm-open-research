# ARM64 Linux 6.12.69 build, 338 modules, and QEMU lab verification

All compilation and boot tests below ran against pinned upstream Meta commit [`facebookincubator/oculus-linux-kernel@3aeea8b288d2d93d8fdefa2be19d795468819870`](https://github.com/facebookincubator/oculus-linux-kernel/commit/3aeea8b288d2d93d8fdefa2be19d795468819870) (`muse-charm-kernel-main`, build label `20000.4700.5520`). Virtual boots validate compilation, symbol linkage, and module registration on `qemu-virt`. They do not establish physical retail Charm bootability.

Supporting lab artifacts in this repo: [data/lab-boot.log](../data/lab-boot.log) · [tools/lab/Dockerfile](../tools/lab/Dockerfile) · [tools/lab/init.S](../tools/lab/init.S).

## Build environment and toolchain fixes

Running the stock prebuilt x86 Android container under macOS Rosetta hit Android `musl` interpreter compatibility issues during host tool steps (such as Toybox `xargs.c`), and the Kleaf `gki` flow requires multi-gigabyte headroom for Bazel caches. Switching to a native ARM64 Linux (`ubuntu:24.04` Docker) Kbuild flow produced an isolated compatibility kernel with three concrete fixes:

| Bottleneck encountered | Exact fix used in the ARM64 lab | Measured result |
|---|---|---|
| Ubuntu `bindgen` `0.66.1` crashed generating Rust bindings | Substituted Android's pinned `bindgen` `0.69.5` (`libclang 19.0.1`) alongside Ubuntu `clang`/`lld 19.1.1` and `rustc 1.82.0` | Rust and C objects compiled cleanly (`CONFIG_MODVERSIONS`, AutoFDO, CFI, and BTF enabled) |
| Native `pahole` `1.25` hit a 4,096 per-CPU variable cap (`4,664` present in temporary ELF) | Generated detached BTF with Android's `pahole`, then embedded it into `vmlinux` with `llvm-objcopy` | Final `vmlinux` retained identical `7,042,534`-byte BTF with readable `task_struct` |
| Initial combined BTF step hit container RAM cap | Separated detached BTF generation under a `4,570 MiB` memory limit (measured peak `4.38 GiB`) and compressed intermediate debug sections with zlib | Zero OOM kills across full kernel + module build |

Note that `localversion` in the upstream build config adds `-android16-6-maybe-dirty-4k` to the release string (`6.12.69-android16-6-maybe-dirty-4k`).

## Compiled artifacts and symbol verification

| Component set | Inputs verified against Git | Output counts & hashes | Symbol / dependency checks |
|---|---|---|---|
| **Common ARM64 kernel** | `87,237` entries in `kernel_platform/common` (`62` symlinks) | `Image` (`41,941,504` B, SHA-256 `e4678b3aca5a155f6141c07cfae07d89363d3cabbc83c8813205524110b9c905`) + `110` common `.ko` modules | `6,060` symbol versions verified against `Module.symvers`; `10,168 / 10,170` GKI allowlist symbols exported (the 2 missing symbols require `CONFIG_MEMCG_V1=y`, which is off in both upstream and lab configs) |
| **Solvang vendor modules** | `2,827` `soc-repo` sources (`solvang_perf` fragment, Kconfig, fixed-regulator patch, mirrored SDHCI headers for `cqhci`) | `194 / 194` `solvang_perf` modules from `335` objects (reproducible hashes across clean in-memory rebuild) | `9,240` extended symbol version entries matched across common + vendor tables; `304` modules indexed by `depmod` with `0` diagnostics |
| **Meta peripheral modules** | `1,654` entries from 10 paths (`define_touch_novatek.bzl` substituted the 8 actual `nt383xx` files in place of two misspelled legacy object names) | `34` additional ARM64 modules from `196` objects: 1 display (`msm_drm.ko`), 1 HFI (`msm_hfi_core.ko`), 3 touch (`touch_nt383xx.ko` etc.), 29 audio | `2,421` versioned imports matched; all `34` hashes matched a clean tmpfs rebuild (`338` total modules + 1 VKMS fixture) |

## Early ramdisk staging and the 4 missing filenames

Running the unmodified Kleaf `initramfs` / `vendor_dlkm` staging logic selected the exact same **93 early modules** from both the `304`-module and `338`-module sets (`237` internal dependency references, zero `depmod -e` errors against `System.map`). Out of `103` distinct names in `modules.list.msm.solvang` (`106` rows), `6` map to kernel built-ins (5 Gunyah entries plus `regmap-spmi`), `93` match staged files, and `4` historical filenames have no standalone `.ko`:

| Requested filename | Actual upstream disposition in `solvang_perf` |
|---|---|
| `mem_object.ko` | `si_core.bzl` compiles `mem-object.c` directly inside `si_core_module.ko` |
| `qcom_tzmem.ko` | `qcom.bzl` compiles `qcom_tzmem.c` directly inside `qcom-scm.ko` |
| `crypto-qti.ko` | `mmc-host.bzl` compiles `cqhci-crypto-qti.c` directly inside `cqhci.ko` |
| `qti-regmap-debugfs.ko` | Gated by `CONFIG_REGMAP_QTI_DEBUGFS`, which is disabled in the published `solvang_perf` config |

Full retail `mkbootfs` ramdisk and `vendor_dlkm` assembly rules on physical `6VA` units remain unverified.

## What ran in ARM64 QEMU

All QEMU boots used Google's development UEFI bootloader (`gbl_aarch64_dev.efi`) and a custom static ARM64 PID 1 binary ([tools/lab/init.S](../tools/lab/init.S)) inside an offline `qemu-system-aarch64` container built from [tools/lab/Dockerfile](../tools/lab/Dockerfile).

1. **Minimal kernel boot verification (two clean runs):** Booted `Image` (`e4678b3a...c905`) to PID 1, verified `getpid() == 1` and `uname()`, printed `LAB PID=1 Linux 6.12.69-android16-6-maybe-dirty-4k aarch64 userspace OK`, and shut down cleanly ([data/lab-boot.log](../data/lab-boot.log)).
2. **Vendor core module boot (two clean runs):** Loaded **17 of 17** selected modules (`sdhci-msm`, `dwc3-msm`, `smp2p`, and 14 dependencies) and confirmed `/proc/modules` reported `Live` before poweroff.
3. **Peripheral + synthetic I/O boot (two clean runs):** Initial run loaded 62 of 65 modules due to an unsigned intermediate common battery driver failing protected-symbol checks; running `modules_install` into a clean temporary directory resolved all symbols. Two final runs loaded **65 of 65 modules** (`Live`, no panics or oopses), committed a synthetic **466x466 @ 60 Hz** VKMS mode with vblank events, captured synthetic QEMU USB tablet evdev press/release events, and recorded **9,600 active frames of 48 kHz 16-bit stereo PCM** through a virtual USB audio device (matching `~0.94117` mixer gain within integer truncation).

## December 16 guest isolation checks

A follow-up used the same ARM64 lab kernel (SHA-256 `e4678b3aca5a155f6141c07cfae07d89363d3cabbc83c8813205524110b9c905`) with two minimal disposable startup filesystems. The embedded kernel configuration matched the saved build configuration byte for byte. Six QEMU boots completed, three per configuration, without network interfaces or physical device mappings.

- The worker ran as UID and GID 65534, without supplementary groups or capabilities. It had `NoNewPrivs=1` and seccomp filter mode 2. Its local pipe and system call checks passed.
- The stricter configuration enabled mandatory module signature enforcement before starting the worker and confirmed the setting by reading it back. This tests the setting. No driver authentication result follows from it.
- Both minimal guests ran with permissive SELinux and lacked an Android security policy. Keep them for lab use. No retail SELinux setting, process privileges or runtime enforcement policy was measured.

These results describe historical QEMU experiments. The repository's Python tests check published evidence and parsers without rebuilding or booting Linux.
