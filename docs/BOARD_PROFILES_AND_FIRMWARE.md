# Solvang board identification and runtime firmware

**December 17, 2026.** The retail unit identifies as `solvang` in Fastboot. The exact board revision remains unresolved. The published source describes **30 overlays**, including **12 form-factor variants** that differ only in two identity fields after merging.

## Physical evidence

The [December 10 teardown](https://x.com/Abidur_C/status/2131056218223546810) and [December 12 CODEsine gallery](https://github.com/swairshah/CODEsine/tree/9887b27ba15c727a0edd8201d2908fad7096e52f/Charm/photos) appear to show the same five frames. The board outline, connector placement, shell and framing match visually. Count them as one photo series. CODEsine also published an [interpretive 3D model](https://github.com/swairshah/CODEsine/blob/9887b27ba15c727a0edd8201d2908fad7096e52f/Charm/README.md).

| Photograph | What can be identified |
|---|---|
| [Loose board](https://pbs.twimg.com/media/HZMIVNSb0AAVYS0?format=jpg&name=large) · [gallery copy](https://raw.githubusercontent.com/swairshah/CODEsine/9887b27ba15c727a0edd8201d2908fad7096e52f/Charm/photos/1.jpg) · 1536 × 2048 | Stepped PCB with several connectors and metal shields. The board fills only a small part of the frame. |
| [Batteries](https://raw.githubusercontent.com/swairshah/CODEsine/9887b27ba15c727a0edd8201d2908fad7096e52f/Charm/photos/3.jpg) · 1536 × 2048 | Two battery assemblies and a carrier. |
| [Parts layout](https://raw.githubusercontent.com/swairshah/CODEsine/9887b27ba15c727a0edd8201d2908fad7096e52f/Charm/photos/5.jpg) · 1536 × 2048 | The same connector face at right. A visible flex label cannot identify the main board revision. |

The [December 13 X-rays](https://www.cybrsecmedia.com/muse-charm-review-first-real-ai-gadget-i-dont-hate/#i-x-rayed-it-anyway) show two partial views of an assembled Charm. The reverse PCB face, chip markings, contract manufacturer and a matching replacement board remain unverified. The [third-party FCC index for 2AGOZ-6VA](https://fccid.io/2AGOZ-6VA) lists April 28, 2027 for internal photographs. Availability needs checking on that date.

## Which overlay fits the retail unit?

The box identifies model `6VA`, Smoke / Fumée, sales code `SK-1002708-01`, manufactured November 2026. Fastboot reported `SW6 EMMC` and `hw-revision=10000`. Its SKU query returned `Variable Not found`. No mapping to a single overlay emerged from those fields, companion labels `V2` and `2.0.1.327.562`, or the reported software version `20000.4700.5520`.

The [December 2 kernel commit](https://github.com/facebookincubator/oculus-linux-kernel/commit/3aeea8b288d2d93d8fdefa2be19d795468819870) changed **254 paths** from [`7876.2900.5520`](https://github.com/facebookincubator/oculus-linux-kernel/tree/0550ee4eabc5de038ed78e43db50b99b8b91e6b9) to [`20000.4700.5520`](https://github.com/facebookincubator/oculus-linux-kernel/tree/3aeea8b288d2d93d8fdefa2be19d795468819870). Git counted 13 additions and 241 modifications with rename detection off. The [platform map](https://github.com/facebookincubator/oculus-linux-kernel/blob/3aeea8b288d2d93d8fdefa2be19d795468819870/kernel_platform/meta/devicetree/solvang_platform_map.bzl) gained a 30th candidate. **Two source comments describe black configurations**.

| Overlay | Header OEM ID | `product.hardware.sku` | `hw.deviceid` |
|---|---|---|---|
| [DVT 1.0.2 FF](https://github.com/facebookincubator/oculus-linux-kernel/blob/3aeea8b288d2d93d8fdefa2be19d795468819870/kernel_platform/meta/devicetree/solvang-ff-dvt1.0.2-overlay.dtso#L1-L23) | `0x4f` | `Solvang DVT 1.0.2 FF` | `DVT_FF` |
| [PVT 1.0.0 FF, newly added](https://github.com/facebookincubator/oculus-linux-kernel/blob/3aeea8b288d2d93d8fdefa2be19d795468819870/kernel_platform/meta/devicetree/solvang-ff-pvt1.0.0-overlay.dtso#L1-L23) | `0x50` | `Solvang PVT 1.0.0 FF` | `PVT_FF` |

All 30 overlays were built and merged with [`solvang.dtb`](https://github.com/facebookincubator/oculus-linux-kernel/blob/3aeea8b288d2d93d8fdefa2be19d795468819870/kernel_platform/meta/devicetree/solvang.dts#L8-L25) offline. Property inspection with `fdtget` and SHA-256 comparisons produced the [board map](../data/board-map.csv), [profiles](../data/board-profiles.csv) and [results](../data/board-results.json).

- Every merged tree has root model `Meta Solvang`, `qcom,board-id = <0x10024 0x0>` and `qcom,oem-id = <0x0>`. All 30 **overlay headers** have distinct OEM IDs. An [Android overlay index](https://source.android.com/docs/core/architecture/dto/compile) depends on production DTBO table order, which remains unknown.
- The [Android property service](https://github.com/facebookincubator/oculus-linux-kernel/blob/3aeea8b288d2d93d8fdefa2be19d795468819870/kernel_platform/system/core/init/property_service.cpp#L1362-L1428) imports compatible `/firmware/android` entries under `ro.boot.`. An exact `ro.boot.product.hardware.sku` (`Build.ODM_SKU`) could distinguish 27 named candidates. SIP, SIP2 and SMT DVT omit the field. `ro.boot.hardware.sku` is a different property.
- `ro.boot.hw.deviceid` has ten distinct labels. `PVT_FF` maps to one published candidate and `DVT_FF` to three. Neither the ODM SKU nor the device label has been recovered from this unit.

## Seven distinct configurations

Removing only `product.hardware.sku` and `hw.deviceid` yields seven groups of 12, 11, 3, 1, 1, 1 and 1 trees. The 12 form-factor trees share 2,917 nodes and 11,422 remaining properties across four prototype, four EVT, three DVT and one PVT variants.

Only these 12 include the extra virtual skin and display thermal zones. The [thermal source comments](https://github.com/facebookincubator/oculus-linux-kernel/blob/3aeea8b288d2d93d8fdefa2be19d795468819870/kernel_platform/meta/devicetree/solvang-ff-thermal.dtsi#L1-L9) warn that missing sensors can make the calculated temperature roughly **36 °C too low**. This is a design warning. No temperature error was measured on the retail unit. Do not choose an overlay by color or build number.

## Components described in source

The [Vienna base tree](https://github.com/facebookincubator/oculus-linux-kernel/blob/3aeea8b288d2d93d8fdefa2be19d795468819870/kernel_platform/meta/devicetree/solvang.dts#L8-L25), [SW6100 wake driver](https://github.com/facebookincubator/oculus-linux-kernel/blob/3aeea8b288d2d93d8fdefa2be19d795468819870/kernel_platform/meta/kernel_modules/sdl_ipc/sdl_ipc_remote_wake_sw6100.c) and Fastboot storage description support a Qualcomm SW6100 / [Snapdragon Wear Elite](https://www.qualcomm.com/wearables/products/snapdragon-wear-elite-platform) identification. Exact package markings remain unreadable.

The [common overlay](https://github.com/facebookincubator/oculus-linux-kernel/blob/3aeea8b288d2d93d8fdefa2be19d795468819870/kernel_platform/meta/devicetree/solvang-common-overlay.dtsi#L5-L81) references PMW6100, ST54 NFC and secure element, `mfi343s00176` and TSL2521. All 30 merged trees enable two [TI BQ27Z758 gauges](https://www.ti.com/product/BQ27Z758) on separate PCA9540-family multiplexer channels. This agrees with the two photographed battery assemblies. The single design record of 1,430 mAh and 5.29 Wh cannot establish measured capacity per pack.

### Display and touch

- All 30 merged trees default to Novatek `NT38360` command-mode DSI (`qcom,mdss_dsi_novatek_nt38360_redacted_a_cmd`, `466x466`, 24 bpp, DSI lane 0, `60 Hz` and `1 Hz` timings) routed through `qcom,sde-kms-hfi` (`dsi-ctrl-hfi-hw-v2.10` / `dsi-hfi-phy-v7.2`), powered via PMW6100 rails (`L15`, `L25`, `L26`).
- `touch_nt383xx.ko` binds to `novatek,NVT-ts` on `i2c9` (`qcom,i2c-geni`, `0x62`) on all 27 named SKUs (explicitly disabled on `SIP`, `SIP2`, and `SMT DVT`). The [`nt383xx.c` driver](https://github.com/facebookincubator/oculus-linux-kernel/blob/3aeea8b288d2d93d8fdefa2be19d795468819870/kernel_platform/meta/kernel_modules/touch_novatek/nt383xx.c#L839-L852) invokes a synchronous firmware-update helper during `probe()` without explicit `novatek,fw_name` in DT.

### Audio (shared stub graph across all 30 trees)

- All 30 trees wire `qcom,vienna-asoc-snd` (`vienna-snd-card`) solely to `qcom,msm-stub-codec` (`msm-stub-codec.1`), clocked by `lpass_audio_hw_vote`, with zeroed MI2S/TDM properties and disabled LPI pin controls.
- ADSP nodes point to `qcom,vienna-adsp-pas` (`adsp_apps` GPR channel, `audio_cdc_apps_ar` / `audio_ipc_apps_ar` GLINK packet channels). The Solvang common overlay replaces generic reference DSP subdevice names with `lpai_wm_edbv0_1.mdt` and `lpai_am_p1.mdt` (`aspen.swm.prod_edbv0_1` SWM build in the [common overlay](https://github.com/facebookincubator/oculus-linux-kernel/blob/3aeea8b288d2d93d8fdefa2be19d795468819870/kernel_platform/meta/devicetree/solvang-common-overlay.dtsi#L511-L519)).

### USB-C OTG configuration note

In the published device tree, `&usb0` (`dwc3@a600000`) declares `dr_mode = "otg"`. Whether stock userspace/PMIC policies enable 5 V VBUS sourcing for external USB-C audio DACs or constrain the port to device mode remains `unknown`.

## Missing runtime firmware blobs

The [firmware inventory](../data/firmware-names.json) records **13 references to 12 distinct names** across the merged trees. Two IPA nodes refer to `ipa_fws`. A case-insensitive exact basename search of all 183,328 paths at the pinned revision found zero matches, including the extensionless names. This check covers one source tree and leaves other packages, partitions and branches unexamined.

| Subsystem | Referenced firmware filename(s) | Kernel loader / DT node |
|---|---|---|
| Display coprocessor | `dcp.mbn` | `/soc/qcom,hfi-core` (`hfi_core_firmware.c` requests `dcp.mbn` at load time) |
| Audio DSP | `adsp.mdt`, `adsp_dtb.mdt` | `/soc/remoteproc-adsp@03000000` (`qcom_q6v5_pas.c`) |
| Solvang LPAI audio / SWM | `lpai_am_p1.mdt`, `lpai_wm_edbv0_1.mdt` | `/soc/remoteproc-adsp@03000000` (`solvang-common-overlay.dtsi`) |
| Compute & modem DSP | `cdsp.mdt`, `cdsp_dtb.mdt`, `modem.mdt`, `modem_dtb.mdt` | `remoteproc-cdsp`, `remoteproc-mss` |
| Video, IPA & wireless PMIC | `venus_v7_3`, `ipa_fws`, `cps4019.bin` | `vidc@aa00000`, `ipa@3e00000`, `qcom,battery_charger` |

The [Vienna HFI configuration](https://github.com/facebookincubator/oculus-linux-kernel/blob/3aeea8b288d2d93d8fdefa2be19d795468819870/vendor/qcom/opensource/mm-devicetree/hfi_core/vienna-hfi-core.dtsi#L58-L66) names the display firmware. The [HFI loader](https://github.com/facebookincubator/oculus-linux-kernel/blob/3aeea8b288d2d93d8fdefa2be19d795468819870/vendor/qcom/opensource/mm-drivers/hfi_core/src/hfi_base/hfi_core_firmware.c#L52-L75) and [Qualcomm MDT reader](https://github.com/facebookincubator/oculus-linux-kernel/blob/3aeea8b288d2d93d8fdefa2be19d795468819870/kernel_platform/soc-repo/drivers/soc/qcom/mdt_loader.c#L372-L401) also account for split `.bXX` segments. A filename alone cannot establish the actual retail packaging, completeness or compatibility. No [authenticated stock package](STOCK_RECOVERY_AND_OTA.md) has supplied these files for this build.

## Offline SKU lookup

This example tests a published string against the local table. The actual retail value remains unknown.

```sh
python3 -B tools/match_board.py --odm-sku "Solvang PVT 1.0.0 FF"
```
