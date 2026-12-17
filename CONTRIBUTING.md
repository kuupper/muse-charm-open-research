# Contributing to Muse Charm Open Research

This repository collects verifiable hardware, bootloader, verified-boot, stock-recovery, device-tree, and kernel lab findings for the retail Meta Muse Charm (`6VA`, `solvang`, Qualcomm `SW6100` / Snapdragon Wear Elite).

## Safety first (read before testing anything on hardware)

- **Preserve slot B on the tested unit.** On inspected retail hardware, Slot A reported `slot-unbootable:a: yes` even with `slot-successful:a: yes`. Do not switch slots or treat Slot A as a backup.
- **We have no verified stock restore procedure.** Do not issue speculative `fastboot flash`, `fastboot erase`, unlock, or slot-switching commands without an authenticated stock recovery path for `6VA`.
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
2. Direct primary URL or a redacted observation from a read-only check (distinguish host tool exit code `0` from `FAILED (remote: ...)` device replies)
3. Exact commit SHA or publication/access date
4. Clear separation between observed retail hardware facts, upstream documentation, community reports, and QEMU/VM results

## Priority areas for help

[Open questions](docs/OPEN_QUESTIONS.md) covers the release identity, stock restore, owner authorization and exact board. Include the device count and test date. Distinguish an inference, a synthetic test, a related product and a measurement on the retail unit. A ZIP checksum without a trusted reference cannot establish its publisher.

For an update record, identify source and destination builds separately. Include only public URLs without tokens. Summarize the relevant device labels and declared partition sizes. Omit full dumps, video of setup screens, device-specific credentials and identifiers of other people.

Run the offline verification suite before submitting changes.

```sh
bash tools/run_tests.sh
```
