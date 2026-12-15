# Contributing to Muse Charm Open Research

This repository collects verifiable hardware, bootloader, verified-boot, stock-recovery, device-tree, and kernel lab findings for the retail Meta Muse Charm (`6VA`, `solvang`, Qualcomm `SW6100` / Snapdragon Wear Elite).

## Safety first (read before testing anything on hardware)

- **Preserve Slot B (`current-slot=b`).** On inspected retail hardware, Slot A reported `slot-unbootable:a: yes` even with `slot-successful:a: yes`. Do not switch slots or treat Slot A as a backup.
- **No verified stock restore exists.** Do not issue speculative `fastboot flash`, `fastboot erase`, unlock, or slot-switching commands without an authenticated stock recovery path for `6VA`.
- **No exploits or signature bypasses.** Keep contributions strictly focused on documented owner mechanisms, public specifications, and reproducible host/QEMU software research.
- **Do not redistribute proprietary blobs or APKs.** Link public sources (such as pinned commits in [`facebookincubator/oculus-linux-kernel`](https://github.com/facebookincubator/oculus-linux-kernel/tree/muse-charm-kernel-main)) rather than uploading vendor binaries, stock images, or extracted companion APKs.

## Privacy and redaction rules

Before submitting any log, pull request, or issue report, strip all of the following:

- Hardware serial numbers (`getvar:serialno`, USB `iSerial` / `USBDeviceKeySerialNumber`, packaging barcodes)
- Boot-menu QR code payloads and unit identifiers
- Personal local paths, hostnames, internal network addresses, auth tokens, or unrelated attached USB devices

## Evidence standards

Every hardware or software claim should include:

1. Exact device model/revision (`6VA`, hardware revision, displayed software version, and companion app version if relevant)
2. Direct primary URL or raw read-only command output (distinguish host tool exit code `0` from `FAILED (remote: ...)` device replies)
3. Exact commit SHA or publication/access date
4. Clear separation between observed retail hardware facts, upstream documentation, community reports, and QEMU/VM results

## Priority areas for help

See [docs/OPEN_QUESTIONS.md](docs/OPEN_QUESTIONS.md) for the four highest-value open questions:

1. Retail `6VA` owner unlock authorization or signed developer build release
2. Authenticated complete stock restoration package and non-Android recovery path
3. Authoritative board SKU (`Build.ODM_SKU` / `ro.boot.product.hardware.sku` / `qcom,oem-id`) mapping and runtime DSP/display firmware provenance
4. Unread third highlighted boot-menu entry and non-destructive stock Muse Spaces / browser capability telemetry

Before pushing changes, run the offline verification suite:

```sh
bash tools/run_tests.sh
```
