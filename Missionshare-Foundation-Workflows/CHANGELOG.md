# Changelog

All notable changes to this repository are listed here. Release numbers follow [Semantic Versioning](https://semver.org/); see [docs/releases-and-checksums.md](docs/releases-and-checksums.md).

## 1.2.1 (2026-12-15): first public release

The first release published in this repository.

### Release files

- Four packs, 180 contracts, 176 numbered workflows (WF-001 to WF-176), unchanged from the 1.2.0 export: the pack files are byte-for-byte identical and keep their SHA-256 checksums.
- `README.md` and `NOTICE` rewritten in plain language. They now describe MissionShare Foundation accurately as being formed and not yet tax-exempt, and they drop internal references to services and decision records that are not part of this repository.
- `manifest.json` recomputed for the new files. New bundle checksum: `f909b08dd3eb48414087547dd5d5343f0e5db2f19bc44c81423c7a5b16154f3b`.

### Tools and documentation

- `tools/commons.py` with `verify`, `list`, `show`, `validate`, `prompt`, `check` and `catalog` commands.
- `tools/rule_expressions.py`: a dependency-free evaluator for the validation rule syntax, so `validate` now checks the rules as well as the schema.
- Generated workflow catalog in `docs/catalog/`.
- Guides for nonprofit staff and developers, the contract format reference, validation rule syntax, safety and privacy, releases and checksums, and the roadmap.
- Contributing guide, governance, security policy, Code of Conduct, citation file, issue templates and automated checks.

## 1.2.0 (2026-12-01): internal export

Exported from MissionShare's build with 60 new workflows (WF-117 to WF-176) added to the packs. Not published on its own; its pack files are the ones in release 1.2.1.
