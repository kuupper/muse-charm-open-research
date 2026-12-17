# What remains unresolved on retail 6VA

As of December 17, 2026, the study covers one physical unit. The seven permission observations are repeated measurements. Independent retail evidence would be especially valuable. See [contribution guidelines](../CONTRIBUTING.md) before sharing anything.

## 1. Which release is actually installed?

The UI label matches a kernel-source commit. We lack a binding to a production fingerprint. A public, attributable release manifest with a product, destination fingerprint, date and trusted digest would let others check this relationship. Preserve any dotted value exactly as published. See the [build-number study](BUILD_NUMBERS.md).

A delta naming the current build as its **source** can help identify the installed release even if it delivers a different destination. Report the distinction explicitly. An unrelated device with the same partition sizes cannot serve as a control for identity.

## 2. How would an owner recover a broken system?

The [47 reported entries](../data/partitions.csv) include two recovery slots. We need evidence of a supported installation environment, how it is reached if Android fails, which signed packages it accepts and which partitions it restores. An Android factory reset establishes none of those points. A recovery file by itself would help offline study.

A previously captured, redacted label for the unreadable third boot-menu row would settle the UI question. There is no need to enter a menu, change slots or test a reset to contribute. Preserve the known bootable slot on the studied unit.

## 3. Can a retail owner authorize a different image?

Look for model-specific documentation or credible first-hand evidence of a supported developer release, owner-key enrollment or unlock policy. Distinguish [build capability, current permission and actual state](OWNER_KEYS_AND_AVB.md). An app's Developer Mode, generic AOSP source or another product's property cannot establish this.

## 4. Which physical board and platform files are required?

The [board study](BOARD_PROFILES_AND_FIRMWARE.md) needs an authoritative mapping between retail hardware and a particular ODM SKU or OEM ID. The public PVT label, case color and revision field are insufficient. We also need provenance for the [13 references to 12 distinct firmware names](../data/firmware-names.json). Cite a public source or authorized distribution and the applicable hardware revision. Do not upload vendor files.

## Useful secondary evidence

A documented local diagnostics export or an on-device software environment that works on a configured retail unit could answer questions without replacing the OS. Separate WebView demonstrations, native app execution and a full OS boot. The [stock software report](STOCK_ANDROID_AND_COMMUNITY.md) lists the paths already tested.
