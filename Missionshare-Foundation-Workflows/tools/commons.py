#!/usr/bin/env python3
# Copyright 2026 MissionShare Foundation and MissionShare Corporation
# SPDX-License-Identifier: Apache-2.0
"""Command-line helper for the MissionShare Foundation Workflows packs.

  python tools/commons.py verify                       check every release file against manifest.json
  python tools/commons.py list [search words]          list contracts, optionally only those matching the words
  python tools/commons.py show <contractId>            fields, checks and "never" rules of one contract
  python tools/commons.py validate <contractId> <record.json>
                                                       check a JSON record against the contract's schema
                                                       (needs: pip install jsonschema) and its validation rules
  python tools/commons.py prompt <contractId>          print model instructions and the JSON Schema for one
                                                       contract, ready to use with any AI model
  python tools/commons.py check                        self-check: every rule parses and every worked example
                                                       passes its own schema and rules (needs jsonschema)
  python tools/commons.py catalog [--check]            rebuild docs/catalog/ (or only check it is up to date)

Contract ids can be shortened to a workflow number, for example `wf001` or `WF-001`.
Standard library only, except `validate` and `check`, which use the jsonschema package.
"""
from __future__ import annotations

import copy
import hashlib
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import rule_expressions  # noqa: E402  (local module next to this file)

ROOT = pathlib.Path(__file__).resolve().parent.parent
RELEASES = ROOT / "release"
CATALOG_DIR = ROOT / "docs" / "catalog"
WF_NUMBER = re.compile(r"wf-?0*(\d+)", re.IGNORECASE)

# Plain-language summaries for the catalog index (the pack files carry their own technical descriptions).
PACK_SUMMARIES = {
    "@missionshare/pack-nonprofit-intake": "Intake for food, housing, workforce, youth, health, legal aid and other "
    "programs: multilingual forms, missing-document checklists, benefit packets and finding partner services.",
    "@missionshare/pack-grant-impact-reporting": "Grant spending reconciliation, government and funder reports "
    "(HUD, WIOA, HRSA, USDA and others), audits, board and compliance calendars, including Virginia filings "
    "prepared for staff to submit.",
    "@missionshare/pack-community-outreach": "Consent-based follow-up with clients, volunteers and donors, food "
    "rescue dispatch, gift acknowledgments and referral loops.",
    "@missionshare/pack-affordable-housing": "Household income certification and affordable housing program "
    "compliance (LIHTC, HOME, Section 8, HOTMA).",
}


# ----------------------------------------------------------------------------- loading

def latest_release() -> pathlib.Path:
    versions = [p for p in RELEASES.iterdir() if p.is_dir() and re.fullmatch(r"\d+\.\d+\.\d+", p.name)]
    if not versions:
        sys.exit(f"No release folder found under {RELEASES}.")
    return max(versions, key=lambda p: tuple(int(x) for x in p.name.split(".")))


RELEASE = latest_release()


def load_manifest():
    with open(RELEASE / "manifest.json", encoding="utf-8") as f:
        return json.load(f)


def load_packs():
    packs = []
    for entry in load_manifest()["packs"]:
        with open(RELEASE / entry["fileName"], encoding="utf-8") as f:
            packs.append(json.load(f))
    return packs


def all_contracts():
    for pack in load_packs():
        for contract in pack["extractionContracts"]:
            yield pack, contract


def workflow_number(contract_id: str):
    match = WF_NUMBER.search(contract_id)
    return int(match.group(1)) if match else None


def find_contract(name: str):
    wanted = workflow_number(name) if WF_NUMBER.fullmatch(name.strip()) else None
    for pack, contract in all_contracts():
        if contract["contractId"] == name:
            return pack, contract
        if wanted is not None and workflow_number(contract["contractId"]) == wanted:
            return pack, contract
    sys.exit(f"No contract named {name!r}. Run `python tools/commons.py list` to see them all.")


def title_of(contract) -> str:
    title = contract["jsonSchema"].get("title", contract["contractId"])
    return re.sub(r"\s+v\d+\.\d+\.\d+$", "", title)


def never_rules(contract):
    return [line for b in contract.get("directiveBindings", []) for line in b.get("negativeConstraints", [])]


# ----------------------------------------------------------------------------- hashing

def sha256_file(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 16), b""):
            h.update(block)
    return h.hexdigest()


def canonical_json(value) -> str:
    """Keys sorted at every level, two-space indent, trailing newline (the release file format)."""
    return json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


# ----------------------------------------------------------------------------- commands

def cmd_verify(_args):
    manifest = load_manifest()
    entries = [(p["fileName"], p["sha256"]) for p in manifest["packs"]]
    entries += [(s["fileName"], s["sha256"]) for s in manifest.get("supportingFiles", [])]
    bad = 0
    for name, expected in entries:
        path = RELEASE / name
        ok = path.exists() and sha256_file(path) == expected
        bad += 0 if ok else 1
        print(f"{'ok  ' if ok else 'FAIL'} {name}")
    without_digest = {k: v for k, v in manifest.items() if k != "bundleManifestSha256"}
    digest = hashlib.sha256(canonical_json(without_digest).encode("utf-8")).hexdigest()
    digest_ok = digest == manifest.get("bundleManifestSha256")
    bad += 0 if digest_ok else 1
    print(f"{'ok  ' if digest_ok else 'FAIL'} manifest.json (bundle digest {manifest.get('bundleManifestSha256', '')[:12]}...)")
    print(f"\nRelease {manifest['releaseVersion']}, license {manifest['spdxLicense']}, "
          f"contains customer records: {manifest['containsCustomerRecords']}")
    if bad:
        sys.exit(f"{bad} item(s) do not match the manifest.")
    print("All files match the manifest.")


def cmd_list(args):
    words = [w.lower() for w in args]
    total = shown = 0
    for pack in load_packs():
        lines = []
        for c in pack["extractionContracts"]:
            total += 1
            haystack = f"{c['contractId']} {title_of(c)}".lower()
            if all(w in haystack for w in words):
                shown += 1
                lines.append(f"  {c['contractId']:<62} {title_of(c)}")
        if lines:
            print(f"\n{pack['packId']}  ({pack['displayName']})")
            print("\n".join(lines))
    print(f"\n{shown} of {total} contracts shown." if words else f"\n{total} contracts in total.")


def cmd_show(args):
    if len(args) != 1:
        sys.exit("usage: python tools/commons.py show <contractId>")
    pack, c = find_contract(args[0])
    schema = c["jsonSchema"]
    pii = {m["attributeKey"]: m.get("piiClassification", "NONE") for m in c.get("neo4jMappingSpec", [])}
    print(f"{title_of(c)}\ncontract: {c['contractId']}\npack: {pack['packId']}\n"
          f"documents it reads: {', '.join(c.get('targetDocumentKinds', []))}\n\nFields:")
    required = set(schema.get("required", []))
    for key, prop in schema.get("properties", {}).items():
        notes = []
        if key in required:
            notes.append("required")
        if pii.get(key, "NONE") != "NONE":
            notes.append(pii[key])
        allowed = f"  one of {', '.join(prop['enum'])}" if "enum" in prop else ""
        tag = f" ({', '.join(notes)})" if notes else ""
        print(f"  {key}{tag}: {prop.get('description', '')}{allowed}")
    print("\nValidation rules:")
    for rule in c.get("validationRules", []):
        print(f"  [{rule['severity']}] {rule['name']}\n      {rule['expression']}")
    print("\nLimits on the AI step (things it must never do on its own):")
    for line in never_rules(c):
        print(f"  - {line}")


def cmd_validate(args):
    if len(args) != 2:
        sys.exit("usage: python tools/commons.py validate <contractId> <record.json>")
    try:
        from jsonschema import Draft202012Validator, FormatChecker
    except ImportError:
        sys.exit("This command needs the jsonschema package: pip install jsonschema")
    _pack, c = find_contract(args[0])
    with open(args[1], encoding="utf-8") as f:
        record = json.load(f)
    problems = 0
    validator = Draft202012Validator(c["jsonSchema"], format_checker=FormatChecker())
    errors = sorted(validator.iter_errors(record), key=lambda e: list(e.path))
    print(f"Schema check against {c['contractId']}:")
    if not errors:
        print("  ok   every field has the right type and an allowed value")
    for e in errors:
        problems += 1
        where = "/".join(str(p) for p in e.path) or "(record)"
        print(f"  FAIL {where}: {e.message}")
    print("Validation rules:")
    for result in rule_expressions.evaluate_rules(c, record):
        if result["passed"]:
            print(f"  ok   {result['name']}")
        else:
            problems += result["severity"] == "ERROR"
            print(f"  {'FAIL' if result['severity'] == 'ERROR' else 'WARN'} {result['name']}: "
                  f"{result['description']}\n       What to check: {result['remediationHint']}")
    if problems:
        sys.exit(f"{problems} problem(s) found in {args[1]}.")
    print(f"Valid: {args[1]} matches {c['contractId']}.")


def build_prompt(contract) -> str:
    """Assemble plain-text instructions for an AI model from a contract's directive bindings."""
    facets = {f["facetId"]: f for f in contract.get("facetTaxonomy", [])}
    parts = [f"Task: {title_of(contract)}.",
             "Read the documents provided and return one JSON object that matches the JSON Schema given "
             "with this prompt. Use only information found in the documents. If a value is not in the "
             "documents, leave it out rather than guessing. A person will review every value before it is used."]
    for binding in contract.get("directiveBindings", []):
        facet = facets.get(binding.get("facetId"), {})
        parts.append(f"\n## {facet.get('displayName', binding.get('facetId', 'Section'))}")
        if facet.get("description"):
            parts.append(facet["description"])
        parts.append(binding.get("systemInstruction", ""))
        guidance = binding.get("attributeGuidance", {})
        if guidance:
            parts.append("\nField by field:")
            parts.extend(f"- {key}: {text}" for key, text in guidance.items())
        if binding.get("negativeConstraints"):
            parts.append("\nNever:")
            parts.extend(f"- {line}" for line in binding["negativeConstraints"])
        for example in binding.get("fewShotExamples", []):
            parts.append("\nWorked example (synthetic):")
            parts.append(f"Document excerpt: {example['sourceExcerpt']}")
            parts.append("Expected JSON: " + json.dumps(example["expectedJsonOutput"], ensure_ascii=False))
    parts.append("\nMoney fields ending in Micros are whole numbers of millionths of a dollar: $1,200.00 is 1200000000.")
    return "\n".join(parts)


def cmd_prompt(args):
    if len(args) != 1:
        sys.exit("usage: python tools/commons.py prompt <contractId>")
    _pack, c = find_contract(args[0])
    print("===== INSTRUCTIONS =====")
    print(build_prompt(c))
    print("\n===== JSON SCHEMA (use as the model's structured-output schema) =====")
    print(json.dumps(c["jsonSchema"], indent=2, ensure_ascii=False))


def cmd_check(_args):
    try:
        from jsonschema import Draft202012Validator, FormatChecker
    except ImportError:
        sys.exit("This command needs the jsonschema package: pip install jsonschema")
    failures = 0
    contracts = rules = examples = 0
    ids = set()
    for _pack, c in all_contracts():
        contracts += 1
        if c["contractId"] in ids:
            failures += 1
            print(f"FAIL duplicate contract id {c['contractId']}")
        ids.add(c["contractId"])
        Draft202012Validator.check_schema(c["jsonSchema"])
        properties = set(c["jsonSchema"].get("properties", {}))
        for rule in c.get("validationRules", []):
            rules += 1
            try:
                rule_expressions.evaluate(rule["expression"], {})
            except rule_expressions.RuleSyntaxError as e:
                failures += 1
                print(f"FAIL {c['contractId']} rule {rule['ruleId']}: {e}")
            unknown = set(rule.get("involvedAttributes", [])) - properties
            if unknown:
                failures += 1
                print(f"FAIL {c['contractId']} rule {rule['ruleId']} names unknown fields {sorted(unknown)}")
        laid_out = {k for s in c.get("workbenchSectionLayout", []) for k in s.get("attributeKeys", [])}
        if properties - laid_out:
            failures += 1
            print(f"FAIL {c['contractId']}: fields missing from the review screen {sorted(properties - laid_out)}")
        facets = {f["facetId"]: f for f in c.get("facetTaxonomy", [])}
        for binding in c.get("directiveBindings", []):
            # A worked example covers the fields of its own facet, so only those are required here.
            keys = set(facets.get(binding.get("facetId"), {}).get("targetAttributeKeys", properties))
            schema = copy.deepcopy(c["jsonSchema"])
            schema["required"] = [k for k in schema.get("required", []) if k in keys]
            validator = Draft202012Validator(schema, format_checker=FormatChecker())
            for example in binding.get("fewShotExamples", []):
                examples += 1
                record = example["expectedJsonOutput"]
                for e in validator.iter_errors(record):
                    failures += 1
                    print(f"FAIL {c['contractId']} example: {e.message}")
                for rule in c.get("validationRules", []):
                    if set(rule.get("involvedAttributes", [])) <= set(record):
                        if not rule_expressions.evaluate(rule["expression"], record):
                            failures += 1
                            print(f"FAIL {c['contractId']} example breaks rule {rule['ruleId']}")
    print(f"Checked {contracts} contracts, {rules} validation rules and {examples} worked examples.")
    if failures:
        sys.exit(f"{failures} problem(s) found.")
    print("No problems found.")


# ----------------------------------------------------------------------------- catalog

def _md(text: str) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ").strip()


def _slug(pack_id: str) -> str:
    return pack_id.split("/")[-1]


def render_catalog():
    """Return {relative file name: markdown text} for docs/catalog/."""
    manifest = load_manifest()
    packs = load_packs()
    files = {}
    total = sum(len(p["extractionContracts"]) for p in packs)
    numbered = sorted({n for _p, c in all_contracts() if (n := workflow_number(c["contractId"])) is not None})
    never_total = sum(len(never_rules(c)) for _p, c in all_contracts())
    rule_total = sum(len(c.get("validationRules", [])) for _p, c in all_contracts())
    index = [
        "<!-- Generated by `python tools/commons.py catalog`. Do not edit by hand. -->",
        "# Workflow catalog",
        "",
        f"Release **{manifest['releaseVersion']}** has **{total} contracts** in **{len(packs)} packs**. "
        f"{len(numbered)} of them are numbered workflows (WF-{numbered[0]:03d} to WF-{numbered[-1]:03d}); "
        f"the other {total - len(numbered)} are each pack's general-purpose starting contract.",
        "",
        f"Across the release there are {rule_total} validation rules and {never_total} \"never\" rules "
        "(things the AI step must not do on its own).",
        "",
        "Every workflow here is a specification. It has been checked against synthetic (made-up) documents only "
        "and has not yet been used with real clients.",
        "",
        "| Pack | Contracts | What it covers |",
        "| --- | ---: | --- |",
    ]
    for pack in packs:
        summary = PACK_SUMMARIES.get(pack["packId"], pack["description"])
        index.append(f"| [{_md(pack['displayName'])}]({_slug(pack['packId'])}.md) | "
                     f"{len(pack['extractionContracts'])} | {_md(summary)} |")
    index += ["", "## All workflows by number", "", "| Workflow | Name | Pack |", "| --- | --- | --- |"]
    rows = []
    for pack, c in all_contracts():
        n = workflow_number(c["contractId"])
        anchor = c["contractId"]
        label = f"WF-{n:03d}" if n is not None else "Starter"
        name = re.sub(r"^WF-\d+\s+", "", title_of(c))
        rows.append((n if n is not None else -1, f"| {label} | [{_md(name)}]({_slug(pack['packId'])}.md#{anchor}) | "
                     f"{_md(pack['displayName'].split(' — ')[0])} |"))
    index += [r for _n, r in sorted(rows, key=lambda r: r[0])]
    files["README.md"] = "\n".join(index) + "\n"

    for pack in packs:
        out = [
            "<!-- Generated by `python tools/commons.py catalog`. Do not edit by hand. -->",
            f"# {pack['displayName']}",
            "",
            f"`{pack['packId']}` version {pack['version']}, license {pack['spdxLicense']}. "
            f"File: [`release/{manifest['releaseVersion']}/packs/{_slug(pack['packId'])}.v{pack['version']}.json`]"
            f"(../../release/{manifest['releaseVersion']}/packs/{_slug(pack['packId'])}.v{pack['version']}.json)",
            "",
            PACK_SUMMARIES.get(pack["packId"], pack["description"]),
            "",
            f"{len(pack['extractionContracts'])} contracts. Back to the [catalog index](README.md).",
            "",
        ]
        for c in pack["extractionContracts"]:
            props = c["jsonSchema"].get("properties", {})
            pii = [m for m in c.get("neo4jMappingSpec", []) if m.get("piiClassification", "NONE") != "NONE"]
            facet_text = " ".join(f.get("description", "") for f in c.get("facetTaxonomy", []))
            out += [
                f'<a id="{c["contractId"]}"></a>',
                f"## {title_of(c)}",
                "",
                f"- **Contract id:** `{c['contractId']}`",
                f"- **Reads:** {', '.join('`' + k + '`' for k in c.get('targetDocumentKinds', []))}",
                f"- **What the AI step prepares:** {_md(facet_text)}",
                f"- **Fields:** {len(props)} ({len(c['jsonSchema'].get('required', []))} required); "
                f"{len(pii)} marked as sensitive personal, health or contact information",
                "",
            ]
            rules = c.get("validationRules", [])
            if rules:
                out.append("Checks before a person reviews it:")
                out += [f"- {_md(r['name'])}: {_md(r['description'])}" for r in rules]
                out.append("")
            nevers = never_rules(c)
            if nevers:
                out.append("Limits on the AI step:")
                out += [f"- {_md(line)}" for line in nevers]
                out.append("")
            out += [f"Details: `python tools/commons.py show {c['contractId']}`", ""]
        files[f"{_slug(pack['packId'])}.md"] = "\n".join(out)
    return files


def cmd_catalog(args):
    files = render_catalog()
    if args == ["--check"]:
        stale = [name for name, text in files.items()
                 if not (CATALOG_DIR / name).exists() or (CATALOG_DIR / name).read_text(encoding="utf-8") != text]
        if stale:
            sys.exit(f"docs/catalog is out of date ({', '.join(stale)}). Run: python tools/commons.py catalog")
        print("docs/catalog is up to date.")
        return
    CATALOG_DIR.mkdir(parents=True, exist_ok=True)
    for name, text in files.items():
        (CATALOG_DIR / name).write_text(text, encoding="utf-8", newline="\n")
    print(f"Wrote {len(files)} files to {CATALOG_DIR.relative_to(ROOT)}.")


COMMANDS = {
    "verify": cmd_verify,
    "list": cmd_list,
    "show": cmd_show,
    "validate": cmd_validate,
    "prompt": cmd_prompt,
    "check": cmd_check,
    "catalog": cmd_catalog,
}

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        sys.exit(__doc__)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    COMMANDS[sys.argv[1]](sys.argv[2:])
