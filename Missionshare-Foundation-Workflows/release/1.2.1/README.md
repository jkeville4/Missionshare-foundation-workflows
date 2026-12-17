# Release 1.2.1: open nonprofit workflow packs

This folder is one complete, checksummed release of the MissionShare Foundation Workflows packs, licensed under the Apache License 2.0.

| Pack | File | Contracts | SHA-256 |
| --- | --- | ---: | --- |
| `@missionshare/pack-affordable-housing` | `packs/pack-affordable-housing.v1.0.0.json` | 8 | `b12e9b6f7d83c00c16725ce96930ac2c72c408dda4e3bee43568ac72486ca282` |
| `@missionshare/pack-community-outreach` | `packs/pack-community-outreach.v1.0.0.json` | 45 | `b8694da25f2d6b37c2af0c36282627cbb7f502d9aaeb0eb094f0b8261db73486` |
| `@missionshare/pack-grant-impact-reporting` | `packs/pack-grant-impact-reporting.v1.0.0.json` | 81 | `3ddb2cb88eb57d214d2306343ab6404bd9634da2063e76aac709c5eb0316c010` |
| `@missionshare/pack-nonprofit-intake` | `packs/pack-nonprofit-intake.v1.0.0.json` | 46 | `f05be0d9480e65e6c5a3af2656359a14ab5e5729e3bcd600cbc4fbd1428ab2e7` |

That is 180 contracts in all, covering 176 numbered workflows (WF-001 to WF-176) plus one starter contract per pack.

## What changed from 1.2.0

The four pack files are byte-for-byte the same as in release 1.2.0, so their checksums have not changed. This release rewrites only this README and the NOTICE file in plain language and corrects how they describe the stewards: MissionShare Foundation is being formed and is not yet recognized by the IRS as tax-exempt. `manifest.json` was recomputed for the new files.

## Checking the files

From the repository root:

```bash
python tools/commons.py verify
```

Or check the files by hand from this folder:

```bash
sha256sum LICENSE NOTICE README.md packs/*.json          # Linux
shasum -a 256 LICENSE NOTICE README.md packs/*.json      # macOS
```

```powershell
Get-FileHash -Algorithm SHA256 LICENSE, NOTICE, README.md, packs/*.json   # Windows PowerShell
```

Compare the results with `manifest.json`. The manifest's own `bundleManifestSha256` is the SHA-256 of the manifest without that field, written with keys sorted at every level, a two-space indent and a final newline. `verify` recomputes it for you.

## What is not in this folder

No software runtime, no hosted service, and no customer, client or beneficiary data. The synthetic test documents used to check these workflows are not published yet. See the repository [README](../../README.md) for how to use the packs and what is planned.
