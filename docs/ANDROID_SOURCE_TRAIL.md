# Tracing the published sources to retail Android

**The public Qualcomm reference sets `ro.oem_unlock_supported=1`. The effective value on the Charm remains unknown.** Two different questions explain the gap. Which code reads the property? Which Android product configuration supplies the value on the retail unit?

## Kernel platform and vendor comparison

The closest of the tested source baselines was [Qualcomm R24-02400](https://git.codelinaro.org/api/v4/projects/29372/repository/files/KERNEL.PLATFORM.5.0.r24-02400-kernel.0.xml/raw?ref=a3d44517eec58adb688369665f4843629b3286bc). That manifest has 54 projects. The [bootloader comparison](OWNER_KEYS_AND_AVB.md) separately uses R24-04600, a 55-project reference. Neither is the retail product manifest.

| Comparison with the [published Charm tree](https://github.com/facebookincubator/oculus-linux-kernel/tree/3aeea8b288d2d93d8fdefa2be19d795468819870) | Result |
|---|---|
| Ten corresponding directories | 100,129 exact path, mode, type and Git object matches. 125 changes, 23 paths unique to Charm and 130 unique to the reference. |
| `kernel_platform/system/core` | All 1,743 exported paths matched. After excluding the 125 additional `Android.bp` files, the R24 tree ID was `fc19f0ad9060180b6a0f7f5151af0e3e4406f07d`, identical to this subtree in both Charm kernel releases. |
| [Vendor release](https://git.codelinaro.org/api/v4/projects/13079/repository/files/LA.VENDOR.16.2.7.r1-03900-LAHAINA1.0.xml/raw?ref=fc06818a178050e740ed72e7126e88753c22c5ce) referencing R24-02400 | Its [vendor-common base file](https://git.codelinaro.org/api/v4/projects/clo%2Fla%2Fdevice%2Fqcom%2Fvendor-common/repository/files/base.mk/raw?ref=fb7ed237c39f003527f59753cce92c4e9bad251a) sets the property at line 1050. Eight reference products follow the inheritance and split vendor property path. Solvang is absent. |
| [16 vendor releases](../data/qualcomm-releases.csv) | All ten distinct vendor-common revisions share that assignment. It is a weak identifier of any single device. |

The [property chain](../data/qualcomm-properties.csv) gives the project paths, revisions, file digests and lines for those reference configurations. A product can omit the vendor image, filter a property, change the inherited value or choose another parent. Matching the source that reads a property establishes none of those choices.

## What a release-specific record could settle

No matching `dumpconfig.csv`, `all_product_config.json`, `build.prop-vendor`, complete target-files archive or installed property set was recovered. The [Android configuration collector](https://android.googlesource.com/platform/build/%2B/refs/heads/main/ci/dump_product_config) summarizes changes between initial and final lists. In five controlled tests, different histories could yield the same summary. A missing value in such a summary cannot settle whether a product inherited a default. Even a verified final value would still leave [owner authorization](OWNER_KEYS_AND_AVB.md) to establish.

## Repository names, paths and the home app

| Public clue | What it establishes |
|---|---|
| [Sapling prebuilt reference](https://github.com/meta/sapling/commit/5eb492b09f6ab5dcd2349d9fc57679ebc57254a8) | A commit message mentions `solvang-prebuilts`. It gives no public repository URL, file inventory or retail revision. |
| [Kernel target](https://github.com/facebookincubator/oculus-linux-kernel/blob/3aeea8b288d2d93d8fdefa2be19d795468819870/kernel_platform/build/kernel/android/_setup_kernel_env.sh#L94-L95) and [variant helper](https://github.com/facebookincubator/oculus-linux-kernel/blob/3aeea8b288d2d93d8fdefa2be19d795468819870/kernel_platform/build/kernel/android/_get_kernel_variant.sh#L14-L20) | The default workspace path would be `device/meta/solvang-kernel-prebuilts`. A [thermal source comment](https://github.com/facebookincubator/oculus-linux-kernel/blob/3aeea8b288d2d93d8fdefa2be19d795468819870/kernel_platform/meta/devicetree/solvang-ff-thermal.dtsi#L177) gives another Android checkout path. Neither gives a download location. |
| [APK prebuilt convention](https://github.com/meta/sapling/commit/71543c0fab22226641dcf97fa3602aa60ec1fbbe) and [manifest tooling](https://github.com/meta/sapling/commit/ce2a7c99fb6081746b7313d8bc93331559244b6b) | `vendor/meta/prebuilts/apks`, `prebuilt_manifest.json` and `static/static.xml` are leads from separate tooling. No matching Solvang manifest ties them to a production commit. |
| SoLoader changes on [September 26](https://github.com/meta/SoLoader/commit/7e57adb6db03719977f653e4a2633858d38863c6) and [November 5](https://github.com/meta/SoLoader/commit/1570996b0574b6ef32ba4446102fc80c6c56c143) | Clawmagotchi is described as a preinstalled Android home application that can operate before first user unlock. A system copy and a later app update can differ. Neither commit identifies a specific retail release. |

The Android companion contains the name `com.meta.wearable.apps.clawmagotchi`. We have no authenticated wearable APK, package inventory or product image establishing its installed version on this unit. Android Direct Boot describes app availability before a user unlocks the screen. It conveys no permission to replace the operating system.
