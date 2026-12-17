# Stock Android, companion apps and Bluetooth

**Reviewed December 17, 2026.** Community developers have demonstrated web apps on retail Muse Charm hardware through Muse Spaces. On the single retail `6VA` tested here, an external audio accessory received audio and exchanged media controls. We found no verified way to install a native APK, export private files, run a conventional Linux environment or boot a custom image through those interfaces.

The unit reported `solvang` in Fastboot. Its screen showed `20000.4700.5520`. The paired phone showed release `2.0.1.327.562`. The relationship between these labels and the Android build fingerprint remains unverified. Physical observations below cover December 10–16, 2026. They apply to this unit and the software in use during each test.

## What the stock device exposed

| Test | Direct observations | What remains open |
|---|---|---|
| Developer Mode | The verified account’s switch stayed on in the paired phone app. The Charm’s settings showed no Build number, Developer options or USB transfer switch. USB debugging was unavailable in the tested sessions. | The phone switch produced no observed change to [bootloader permission](HARDWARE_AND_BOOTLOADER.md). Seven readings on the same Charm returned zero, including after accessory pairing. |
| USB file transfer | Some MTP sessions timed out. A reconnect from the unlocked home screen restored communication. Seven consecutive successful storage queries over 183 seconds returned empty lists. | A timeout provides no storage result. A valid empty list means the device advertised no shared volumes in that session. The displayed 64 GB capacity says nothing about MTP exports. |
| Camera | A new photo appeared on the Charm. All 39 successful storage queries in the camera test returned empty lists, including 23 after the owner confirmed the photo. No storage or object event arrived. | No photo name or contents were read. A separate property-change event could not be tied to the photo. |
| Diagnostics and Notes | The owner saw **Submit bug report** without a separate local export. No file browser, captured-report notification or paired-phone log export was observed. The owner recalled **Send to Muse** and **Discard** after recording a Note. | No report or Note was submitted. The checks established neither offline recording from a cold start nor local export of an unsent recording. |
| Update observation | The December 15 observation included eight empty MTP replies and an interruption when the host restarted. The displayed version stayed the same. The archive contained only three synthetic test packages. | The actual update transport and affected components remain unknown. [Android A/B updates](https://source.android.com/docs/core/ota/ab) can stream data without a shared ZIP. See [stock recovery and OTA evidence](STOCK_RECOVERY_AND_OTA.md). |

## Bluetooth on retail hardware

The iPhone remained paired throughout. A passive Bluetooth Low Energy scan could not isolate the Charm by distance or radio toggles. During one continuous test all 14 well-sampled sources appeared during the middle of the Charm’s Bluetooth-off interval. The available-accessories list alone did not establish phone-pairing mode.

An M5Stack ATOM Lite running temporary speaker firmware gave a clearer result on December 16. These were Bluetooth Classic audio and remote-control tests.

| Profile or action | Observation | Limit |
|---|---|---|
| A2DP audio | The Charm paired with the test speaker. In one button test the receiver counted 424 nonempty decoded audio callbacks. A later build reconnected from the receiver side. | The receiver discarded samples. Audio content and listening quality were untested. |
| AVRCP controls | Both controller and target roles connected. The Charm advertised eight notification types. A volume decrease and restore on the Charm produced `68 → 59 → 68` on a 0–127 scale. The receiver later reported 59 and 68, and the Charm renewed its subscriptions. | The visible volume change was reported before the timed reverse test. Its cause remains uncertain. Pause was acknowledged while stopped, so interruption of active playback remains untested. |
| AVRCP browsing | Two encrypted browsing channels on the same link each returned one player. Both records had the browsing feature flag clear. | The test stopped at the player list. No player was selected and no folders, queue, files or recordings were requested. The media count remains unknown. |

A future player that advertises browsing could expose its own media catalog. That would still leave raw storage, firmware and phone management as separate questions.

## Phone companions and pairing

The December 16–17 review distinguishes observed app behavior from static analysis of installed packages.

- **Paired iPhone.** No Charm-specific import or local diagnostics action was observed. The examined iOS packages for Meta AI 303.0.0 and Muse 20.1.0 declared neither a File Provider extension nor Finder document sharing. Their main executables were encrypted. The installed versions on the paired phone were unconfirmed. A generic recording control in app resources does not establish local export for Charm Notes.
- **Android setup.** Google Play delivered Muse 20.0.0.22.143 and its browser component. The available package set lacked the optional wearable module `subwayconnectivity`. Nearby Devices permission was allowed and phone location remained denied. No Charm appeared in setup. The discovery flow included permission checks, so the observation cannot tell us whether a scan ran. Installing [Meta AI](https://play.google.com/store/apps/details?id=com.facebook.stella) 303.0.0.32.161 left the Muse package set unchanged. Meta AI remained closed.
- **Migration.** The Android app’s move flow references an existing Android-managed pairing, connection and Bluetooth bonds. The phone-replacement flow warns that the previous pairing may be removed. No migration or reset was attempted. Simultaneous phone management and reset-free return to the original pairing remain unverified.
- **Update handling.** Across five saved Android packages, exact-label checks covered 9,609 file entries. Both apps contained Solvang references. Meta AI included separate build and wearable release markers. The automated lifecycle check examined strings in the two base APKs, including references to update downloads and cleanup. Those strings cannot establish when a file is deleted, which component delivered an update to this Charm, what missing modules contain or whether iOS behaves the same way. A phone setting alone cannot guarantee preservation of an active slot.

## Application execution and community evidence

### Spaces and browser access

[Muse Spaces](https://www.meta.com/help/muse-charm/1166962762530025/) can launch a web experience from a chat card. A [photographed example](https://allaboutmuse.com/glasses-and-charm/muse-charm-game-space/) and [community app demos](https://github.com/jdtimothy/muse-charm-apps-demo) illustrate this flow. Community authors report an Android 16 WebView, a 480 × 480 CSS viewport, motion sensors after interaction, Web Audio and WebGPU experiments. The reported CSS viewport and 466 × 466 display resolution describe different measurements.

- [Charm Chat](https://github.com/jdtimothy/charm-chat) demonstrates browser inference. Its [client](https://github.com/jdtimothy/charm-chat/blob/36e9ed50ac90272e88288f3e78bc4d9da92888ef/client/src/App.tsx#L1330-L1346) also attempts to save exchanges through a [server action](https://github.com/jdtimothy/charm-chat/blob/36e9ed50ac90272e88288f3e78bc4d9da92888ef/server/src/actions.ts#L139-L162). Local inference alone makes no guarantee about message storage.
- [Game launcher](https://github.com/jdtimothy/muse-charm-game-launcher), [CharMP3](https://github.com/sloanhawthorne/CharMP3), [flashlight](https://github.com/jkiss86/muse-charm-flashlight) and [community resources](https://github.com/alexbrie/muse-charm-resources) are useful leads. Background audio, USB audio routing and unrestricted sensor access remain unverified on this unit.
- An [owner report](https://www.reddit.com/r/MuseAgent/comments/1yc0lfl/muse_charm_has_a_browser_and_keyboard/) describes link handling and Wi-Fi sign-in. The tested Charm showed no standalone browser shortcut. Direct local URL entry remains unconfirmed. A private HTML demo ran in desktop Chromium offline and over loopback. It has never been tested on this Charm. A browser emulator such as [JSLinux](https://bellard.org/jslinux/) would execute inside the browser sandbox.

### Native applications and alternative systems

| Lead | Evidence still needed on the Charm |
|---|---|
| [Android Flash Tool](https://source.android.com/docs/setup/test/flash) | A supported target and an authorized debugging and flashing workflow. |
| [Dynamic System Updates](https://source.android.com/docs/core/ota/dynamic-system-updates) | A working DSU loader, launch surface and compatible trusted system image. Generic source references cannot establish retail support. DSU retains the installed kernel. |
| [Linux Terminal through Android virtualization](https://source.android.com/docs/core/virtualization/usecases#linux-development-environment) | An installed terminal, access to the feature, VM capability and measured usable memory. The device-tree memory estimate alone cannot establish eligibility. |
| [Community development report](https://github.com/songshikang0111/awesome-REA-cases/blob/d9d4362475cb2a0e525fa42cf616ee76509aad08/cases/en/muse-charm-claude-code-device-reversing.md) | The record describes an intention to run a coding agent. The original thread was unavailable during review. Later public comments did not demonstrate native execution. The original replies remain unknown. |
| [Accessibility reports](https://doubletaponair.com/meta-muse-charm-hands-on-talkback-live-ai-demo-and-agent-tasks/) | TalkBack and Android-style controls support Android lineage. A build fingerprint, install route and bootloader policy require separate evidence. |

The reviewed LineageOS, postmarketOS, AsteroidOS, Ubuntu Touch, Droidian and TWRP catalogs yielded no confirmed retail `6VA` target. A VM result belongs in the [kernel lab](KERNEL_AND_QEMU_LAB.md). The [open questions](OPEN_QUESTIONS.md) describe what would change the assessment for retail hardware.
