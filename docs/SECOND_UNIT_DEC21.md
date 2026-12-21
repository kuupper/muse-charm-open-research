# Second retail 6VA: read-only observations, December 21, 2026

This page reports an independent second retail unit. It answers the boot-menu question in [open questions](OPEN_QUESTIONS.md), repeats the permission check on a newer software version, and publishes the unfiltered list of names the bootloader reports. The data is in [`fastboot-dec21-unit2.json`](../data/fastboot-dec21-unit2.json).

Only read-only queries were sent: `fastboot getvar all`, single `getvar` calls, `fastboot flashing get_unlock_ability` and `fastboot oem device-info`. No image was written, no unlock was attempted and no slot was changed. Serial numbers and the QR payload are omitted.

## Unit and labels

| Item | Value | Source |
|---|---|---|
| Model | `6VA` | Retail unit |
| Hardware version (UI) | `V2` | About screen, read by the owner |
| Software version (UI) | `20000.7650.5520` | About screen, read aloud by the owner. The leading group is written as in Meta kernel commit [`da4cef7`](https://github.com/facebookincubator/oculus-linux-kernel/commit/da4cef7cb99f565555e1996770b3fdf6451320c2), "Kernel project build: 20000.7650.5520", dated 2026-12-19 |
| Companion | iPhone, device info label `268.1.0.6.0` | Owner report |
| Observed | 2026-12-21 22:12 UTC+4 | Host clock |
| Host | `fastboot` 37.0.3-16887417, macOS arm64 | |

The first unit showed `20000.4700.5520`. Commits `3aeea8b` and `da4cef7` on `muse-charm-kernel-main` share one root tree, so the kernel source is the same for both labels.

## Boot menu

The menu on this unit reads:

"Select an option: use the volume button to navigate and the power button to select."

1. `Continue boot`
2. `Restart`
3. `Power off`
4. `Device info`
5. `Factory reset` (shown in red)

Row 3, unreadable in the earlier photograph, is `Power off`. `Device info` shows a QR code. Decoding it gave the unit serial number and nothing else. The menu has no recovery, sideload or fastboot row. Fastboot answered over USB while the menu was displayed.

### Reaching the menu

Starting from powered off, with USB connected:

1. Hold volume down and the round button.
2. Release the round button at the first vibration, when the Meta logo appears.
3. Keep volume down held until the menu appears.

Holding both buttons the whole time did not reach the menu. The unit cycled through vibration, Meta logo and a dark screen until the buttons were released, then booted normally.

This agrees with Meta's help article [1493849186174866](https://www.meta.com/help/muse-charm/1493849186174866/) (read 2026-12-21, `en-gb`). Its factory-reset steps are "Press and hold the round button and volume down button for 8 seconds", "Let go of the round button when the screen turns off", "Select the factory reset option". Its force restart is "Press and hold the round button and volume down for 10 seconds until the screen goes dark". None of Meta's 24 Charm help articles names a boot menu, bootloader, fastboot or recovery mode.

## Permission and state

| Query | Reply | Note |
|---|---|---|
| `flashing get_unlock_ability` | `get_unlock_ability: 0` | Host exit 0 |
| `getvar get_unlock_ability` | `FAILED (remote: 'GetVar Variable Not found')` | The value answers only through the `flashing` command on this unit |
| `getvar unlocked` | `no` | |
| `getvar secure` | `yes` | Self-report |
| `current-slot` | `b` | |
| Slot A | successful `yes`, unbootable `yes`, retry `6` | Same as the first unit |
| Slot B | successful `yes`, unbootable `no`, retry `6` | Same as the first unit |

All 117 fields published in [`fastboot-dec16.json`](../data/fastboot-dec16.json) have the same value on this unit. That now covers two units and two software labels.

### `oem device-info`

```
Verity mode: true
Device unlocked: false
Device critical unlocked: false
Charger screen enabled: false
Secure boot: true
Appended Linux cmdline:
Retail mode: true
Manufacturing mode: false
Console enabled: false
EMG vendor device: false
MDM reboot (kill pill): false
MRC Fuses: 0x0
OEM LCS: 0x2 (PROD)
ABL Root Cert Index: 0x3
Bootloader ARB enabled: true
Non-HLOS ARB flags: 0x0F
ARB ABL version: 1 (raw lo:0x00000001 hi:0x00000000)
```

Qualcomm's open-source ABL prints only the first four lines (`Verity mode`, `Device unlocked`, `Device critical unlocked`, `Charger screen enabled`). The others are not in the public source, so their meaning here is unverified. `getvar all` also returned `arb-abl-version`, `arb-enable`, `abl-root-cert-index`, `oem-lcs`, `mrc-fuses`, `has-slot:unlock_token:no`, and empty `wristbandsize`, `imeino`, `wlanmacaddr` and `btmacaddr`.

## Slot A is probably a resting state

Both units report Slot A as successful and unbootable with a retry count of 6. In Qualcomm's public ABL the two flags are separate bits of the `boot_<slot>` GPT entry, and marking a slot unbootable does not clear the successful bit. This is a reading of upstream code. Meta's ABL is not public, so it stays an inference for `solvang`. The advice to keep Slot B selected is unchanged.

## Reported names: 103, against 47 published

`getvar all` returned 247 fields, including type and size for 103 names. The 47 names in [`partitions.csv`](../data/partitions.csv) are all present with identical bytes. The other 56 are:

| Group | Names |
|---|---|
| Hypervisor and VM | `hyp_a/b`, `hyp_ac_config_a/b`, `vm-bootsys_a/b` (563,200,000 bytes each), `vm-persist` |
| Trusted execution and keys | `tz_a/b`, `tzsc`, `keymaster_a/b`, `keystore`, `secretkeeper_a/b`, `storsec`, `connsec`, `secdata`, `ssd` |
| Boot chain and UEFI | `xbl_ramdump_a/b`, `imagefv_a/b`, `toolsfv`, `quantumcontentfv`, `questdatafv`, `uefivarstore`, `ddr`, `devcfg_a/b`, `multiimgoem_a/b`, `multiimgqti_a/b`, `featenabler_a/b`, `qweslicstore_a/b` |
| Subsystems | `aop_a/b`, `aop_config_a/b`, `cpucp_a/b`, `cpucp_dtb_a/b`, `dcp_a/b`, `shrm_a/b`, `qupfw_a/b` |
| Modem storage and other | `modemst1`, `modemst2`, `fsg`, `mdcompress` |

The 103 sizes sum to 62,453,076,480 bytes. As before, this is what Fastboot lists. It is not a full partition table and says nothing about contents.

## Hardware notes from the published kernel source

Read at commit `da4cef7cb99f565555e1996770b3fdf6451320c2`. These are statements in source, not measurements on a unit.

- **Fingerprint.** [`solvang-common-overlay.dtsi`](https://github.com/facebookincubator/oculus-linux-kernel/blob/da4cef7cb99f565555e1996770b3fdf6451320c2/kernel_platform/meta/devicetree/solvang-common-overlay.dtsi#L590-L603) defines `goodix@0` on SPI1 with `compatible = "qcom,spidev"` at 15 MHz. The only related module, [`fpc_ctrl.c`](https://github.com/facebookincubator/oculus-linux-kernel/blob/da4cef7cb99f565555e1996770b3fdf6451320c2/kernel_platform/meta/kernel_modules/fpc_ctrl/fpc_ctrl.c), reports finger-down as `KEY_WAKEUP`. No part number is given, and no node lends the sensor to a virtual machine.
- **Cameras.** Both sensor nodes in [`solvang-camera-sensor-overlay.dtsi`](https://github.com/facebookincubator/oculus-linux-kernel/blob/da4cef7cb99f565555e1996770b3fdf6451320c2/kernel_platform/meta/devicetree/camera/solvang-camera-sensor-overlay.dtsi#L47-L188) carry "IMX681" comments.
- **Buttons.** The PMIC power key is `KEY_POWER`, RESIN is `KEY_VOLUMEDOWN`, and one GPIO key is `KEY_VOLUMEUP`. Which physical control is the round button is not stated.

## Corrections to existing pages

- The FCC grants for `2AGOZ-6VA` are dated 2026-10-30. The application is dated 2026-10-26.
- The grant covers 5 GHz Wi-Fi (U-NII-1/2A/2C/3) as well as 2.4 GHz. Source: the fccid.io index page. Exhibit PDFs could not be opened, so this is not yet checked against apps.fcc.gov.
- Internal photos and the user manual are under short-term confidentiality until 2027-04-28, per the same index.
