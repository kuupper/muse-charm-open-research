# Board device-tree profiles and missing runtime firmware

Meta's pinned kernel repository ([`3aeea8b288d2d93d8fdefa2be19d795468819870`](https://github.com/facebookincubator/oculus-linux-kernel/tree/3aeea8b288d2d93d8fdefa2be19d795468819870/kernel_platform/meta/devicetree)) defines **30 Solvang device-tree overlays** merged on top of base `solvang.dtb` (`compatible = "qcom,vienna"`). All 30 overlay pairs were built, merged offline, and verified by `fdtget` property inspection and SHA-256 comparison.

Machine-readable tables: [data/board-map.csv](../data/board-map.csv) · [data/board-profiles.csv](../data/board-profiles.csv) · [data/board-results.json](../data/board-results.json) · [data/firmware-names.json](../data/firmware-names.json).

## Why exact retail board matching remains unresolved

| Field | Value across all 30 merged trees | Value in pre-merge overlay header | Can select retail unit SKU? |
|---|---|---|---|
| Root `model` | `"Meta Solvang"` | Varies (`"Meta Solvang PVT 1.0.0 FF"`, `"Solvang DVT 1.0.2 FF"`, etc.) | No |
| Root `qcom,board-id` | `<0x10024 0x0>` (`10024 0`) | `<0x10024 0x0>` | No (identical across all 30) |
| Root `qcom,oem-id` | `0x0` | **Unique per overlay (`0x30` to `0x50`, `0xfd` to `0xff`)** | Yes, if read from bootloader/hardware; unavailable from Fastboot |
| `/firmware/android/product.hardware.sku` (`Build.ODM_SKU`) | Preserved per overlay | 27 unique strings; 3 overlays (`sip`, `sip2`, `smt-dvt`) omit it | Yes (`match_board.py`), if `Build.ODM_SKU` is exposed |
| `/firmware/android/hw.deviceid` | Preserved per overlay | 10 distinct labels across 27 overlays | Narrowing only (`DVT_FF` covers multiple OEM IDs) |

The latest build (`20000.4700.5520`) added `solvang-ff-pvt1.0.0-overlay.dtbo` (`qcom,oem-id = <0x50>`, `product.hardware.sku = "Solvang PVT 1.0.0 FF"`, `"black configs"`), raising the candidate count from 29 to 30. Physical Fastboot rejected `getvar:sku` (`Variable Not found`), and neither `6VA`, `V2`, `hw-revision=10000`, `SW6 EMMC`, nor companion version `2.0.1.327.562` uniquely identifies an overlay.

## Seven non-identity equivalence groups

Removing only `product.hardware.sku` and `hw.deviceid` collapses all **30 overlays into 7 identical non-identity trees** ([data/board-profiles.csv](../data/board-profiles.csv)).

- **12 Form-Factor (`FF`) overlays share one identical tree** (`2,917` nodes, `11,422` non-identity properties): `proto0.0.0`, `proto0.1.0`, `proto1.0.0`, `proto1.1.0`, `evt1.0.0` to `evt1.0.3`, `dvt1.0.0` to `dvt1.0.2` (`0x4D`, `0x4E`, `0x4F`), and `pvt1.0.0` (`0x50`).
- **Thermal hazard (`thermal_trio`):** Only those 12 `FF` overlays declare the extra virtual skin/display thermal zone set (`solvang-ff-thermal.dtsi`). Source comments (`lines 3 to 9`) warn that absent sensors on mismatched hardware can cause calculated skin temperature to read roughly **36 °C low**. Guessing a DTBO overlay by enclosure color or build number carries real thermal risk.

## Shared display, touch, and audio hardware definitions

### Display and touch (27 named SKUs)

- **Display:** All 30 merged trees default to Novatek `NT38360` command-mode DSI (`qcom,mdss_dsi_novatek_nt38360_redacted_a_cmd`, `466x466`, 24 bpp, DSI lane 0, `60 Hz` and `1 Hz` timings) routed through `qcom,sde-kms-hfi` (`dsi-ctrl-hfi-hw-v2.10` / `dsi-hfi-phy-v7.2`), powered via PMW6100 rails (`L15`, `L25`, `L26`).
- **Touch:** `touch_nt383xx.ko` binds to `novatek,NVT-ts` on `i2c9` (`qcom,i2c-geni`, `0x62`) on all 27 named SKUs (explicitly disabled on `SIP`, `SIP2`, and `SMT DVT`). Note that [`nt383xx.c`](https://github.com/facebookincubator/oculus-linux-kernel/blob/3aeea8b288d2d93d8fdefa2be19d795468819870/kernel_platform/meta/kernel_modules/touch_novatek/nt383xx.c#L839-L852) invokes a synchronous firmware-update helper during `probe()` without explicit `novatek,fw_name` in DT.

### Audio (shared stub graph across all 30 trees)

- All 30 trees wire `qcom,vienna-asoc-snd` (`vienna-snd-card`) solely to `qcom,msm-stub-codec` (`msm-stub-codec.1`), clocked by `lpass_audio_hw_vote`, with zeroed MI2S/TDM properties and disabled LPI pin controls.
- ADSP nodes point to `qcom,vienna-adsp-pas` (`adsp_apps` GPR channel, `audio_cdc_apps_ar` / `audio_ipc_apps_ar` GLINK packet channels). The Solvang common overlay replaces generic reference DSP subdevice names with `lpai_wm_edbv0_1.mdt` and `lpai_am_p1.mdt` (`aspen.swm.prod_edbv0_1` SWM build in `solvang-common-overlay.dtsi`).

### USB-C OTG configuration note

In the published device tree, `&usb0` (`dwc3@a600000`) declares `dr_mode = "otg"`. Whether stock userspace/PMIC policies enable 5 V VBUS sourcing for external USB-C audio DACs or constrain the port to device mode remains `unknown`.

## Missing runtime firmware blobs

Across all **183,328 paths** in `oculus-linux-kernel@3aeea8b288d2d93d8fdefa2be19d795468819870`, all **13 firmware targets** declared in `vienna-hfi-core.dtsi` and Solvang DT nodes have **0 basename matches** in the GPL kernel repository ([data/firmware-names.json](../data/firmware-names.json)):

| Subsystem | Referenced firmware filename(s) | Kernel loader / DT node |
|---|---|---|
| Display coprocessor | `dcp.mbn` | `/soc/qcom,hfi-core` (`hfi_core_firmware.c` requests `dcp.mbn` at load time) |
| Audio DSP | `adsp.mdt`, `adsp_dtb.mdt` | `/soc/remoteproc-adsp@03000000` (`qcom_q6v5_pas.c`) |
| Solvang LPAI audio / SWM | `lpai_am_p1.mdt`, `lpai_wm_edbv0_1.mdt` | `/soc/remoteproc-adsp@03000000` (`solvang-common-overlay.dtsi`) |
| Compute & modem DSP | `cdsp.mdt`, `cdsp_dtb.mdt`, `modem.mdt`, `modem_dtb.mdt` | `remoteproc-cdsp`, `remoteproc-mss` |
| Video, IPA & wireless PMIC | `venus_v7_3`, `ipa_fws`, `cps4019.bin` | `vidc@aa00000`, `ipa@3e00000`, `qcom,battery_charger` |

Note that both Qualcomm's `mdt_loader.c` and HFI's `hfi_core_firmware.c` support split `.bXX` numbered segment files alongside `.mdt` headers.

## Offline SKU lookup helper

If future owner-visible system info or a verified report exposes an exact `Build.ODM_SKU` (`ro.boot.product.hardware.sku`) value, check whether it uniquely selects a published overlay:

```sh
python3 -B tools/match_board.py --odm-sku "Solvang PVT 1.0.0 FF"
```
