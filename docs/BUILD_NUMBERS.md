# From kernel labels to release numbers

The software label on the device matches a published kernel commit. The Android fingerprint and exact incremental value remain unverified. Keep both forms in any public release search.

| Published Solvang label | Predicted search term | Evidence on retail 6VA |
|---|---|---|
| [20000.4700.5520](https://github.com/facebookincubator/oculus-linux-kernel/commit/3aeea8b288d2d93d8fdefa2be19d795468819870) | `200000047005520` | The dotted label was visible on the device. |
| [7876.2900.5520](https://github.com/facebookincubator/oculus-linux-kernel/commit/0550ee4eabc5de038ed78e43db50b99b8b91e6b9) | `78760029005520` | Earlier kernel release. No retail observation in this study. |

## How the comparison works

We collected each distinct dotted kernel label once per product from the five public Quest branch histories. For a label `A.B.C`, leave A unchanged, pad B on the left to six digits and C to four, then concatenate. For example, `20000` + `004700` + `5520` yields the first prediction. Store identifiers as strings to avoid spreadsheet rounding.

A match requires the same product family and exact equality with the Incremental column in the [pinned community catalog](https://github.com/ptrpaws/cocaine.trade/blob/a1bdfb251c6abc654305d0d8d46037b4c858815b/firmwares.yaml). The [CSV](../data/build-numbers.csv) records the source commit for every label, plus the catalog line and the literal incremental field of the fingerprint when matched. Empty fields mean no match in that snapshot. The [source revisions](../data/build-sources.json) pin the five branch tips and catalog digest.

| Product family | Distinct dotted labels | Exact matches |
|---|---:|---:|
| Quest (`monterey`) | 55 | 41 |
| Quest 2 (`hollywood`) | 95 | 79 |
| Quest Pro (`seacliff`) | 63 | 45 |
| Quest 3 (`eureka`) | 52 | 42 |
| Quest 3S (`panther`) | 37 | 29 |
| **Total** | **302** | **236** |

Among the 236 matches, 212 fingerprints use the numeric form and 24 retain dots. The remaining 66 kernel labels have no matching catalog row. The study measures overlap across two incomplete public sources. It cannot estimate the probability that either prediction applies to a Charm.

## Why the literal property still matters

Across **all 845 catalog entries**, 816 fingerprints use the exact catalog number and 29 use a dotted equivalent. [One example](https://github.com/ptrpaws/cocaine.trade/blob/a1bdfb251c6abc654305d0d8d46037b4c858815b/firmwares.yaml#L1117-L1121) pairs `256550.6810.0` with `2565500068100000`. The main catalog has 15-, 16- and 17-digit numbers. A 13-digit example came from a [separate prototype list](https://github.com/ptrpaws/cocaine.trade/blob/a1bdfb251c6abc654305d0d8d46037b4c858815b/community_dumps.yaml). The earlier Solvang prediction has 14 digits, outside the main sample.

Neither list identified Solvang. A separate check of five saved Android app packages covering 9,609 ZIP members found product references but neither proposed release number. Apps can receive values at runtime.

A credible [OTA record](STOCK_RECOVERY_AND_OTA.md) could identify a build through its source or destination fields. Keep the original strings and report which role each plays. A metadata match alone cannot authenticate the publisher or establish a recovery path.
