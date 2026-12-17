# Releases and checksums

## What a release is

A release is one folder under [`release/`](../release/) that never changes after it is published. It holds:

| File | Purpose |
| --- | --- |
| `packs/*.json` | The pack files with the contracts |
| `LICENSE` | The Apache License 2.0 |
| `NOTICE` | Copyright, attribution and trademark notes |
| `README.md` | What the release contains and how to check it |
| `manifest.json` | The SHA-256 checksum of every other file, plus a checksum of the manifest itself |

Changes are made by publishing a new release folder, never by editing an old one. The tools always use the newest release folder.

## Checking a release

```bash
python tools/commons.py verify
```

`verify` recomputes the SHA-256 checksum of each file listed in `manifest.json`, then recomputes the manifest's own checksum, and reports any difference. The automated checks on GitHub run it on every change.

To check by hand, see the commands in the release's own [README](../release/1.2.1/README.md).

## How the files are written

Every JSON file in a release, including `manifest.json`, is written the same way so that the checksums can be reproduced on any computer:

- keys sorted alphabetically at every level,
- two spaces of indentation,
- UTF-8 text with `\n` line endings and a final newline.

The `.gitattributes` file tells Git never to change line endings in `release/`, so the checksums match on Windows, macOS and Linux.

`bundleManifestSha256` is the SHA-256 of `manifest.json` written without that one field.

## Manifest fields

| Field | Meaning |
| --- | --- |
| `releaseVersion` | The release number, such as `1.2.1` |
| `spdxLicense` | `Apache-2.0` |
| `packCount`, `packs[]` | Each pack's id, version, file name, checksum and the ids of the contracts, flows, rule sets and review screens it names |
| `supportingFiles[]` | Checksums of `LICENSE`, `NOTICE` and `README.md` |
| `containsCustomerRecords` | `false`: the release holds no customer, client or beneficiary records |
| `stewardOrganizations` | The organizations named as stewards |
| `governanceDecisionId` | The reference number of the stewards' internal decision to publish these packs under Apache-2.0 |
| `bundleManifestSha256` | The checksum of the manifest itself |

## Version numbers

Release numbers follow [Semantic Versioning](https://semver.org/):

- **Patch** (1.2.0 to 1.2.1): documentation or notices only; the pack files are unchanged.
- **Minor** (1.2 to 1.3): new contracts or new optional fields; existing records stay valid.
- **Major** (1 to 2): a change that could make existing records invalid. Contracts that change in that way also get a new id ending in `-v2`.

## Where releases come from

The pack files are exported from MissionShare's own build, which generates them from the same source its runtime uses. Release 1.2.1 contains the same four pack files as the 1.2.0 export, byte for byte; only `README.md`, `NOTICE` and `manifest.json` were rewritten. The history of every release is in [CHANGELOG.md](../CHANGELOG.md).
